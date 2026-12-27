"""A fresh English build, read back from the packed disc: every intended write is there, nothing else changed, and
every message slot says what the script says."""
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build
import datbin
import extract
import gfx
import insert
import latin
import layout
import romdiff
import subtitles
import text

FONT = 8
HOOK = (0x2c6a0 - 0xf800, 0x2c81c - 0xf800)  # pairs.asm
# The name-entry grid, written out by hand: ten keys a row, 　 = no key, 戻 = Back. The list wraps, so it is stored twice.
GRID = ("ABCDEFGHIJ", "KLMNOPQRST", "UVWXYZ　　　　", "abcdefghij", "klmnopqrst", "uvwxyz　　　　", "0123456789",
        ",.!?'\"-:&~", "()[]{}+*/=", "#$%;<>@|　　", "♥♦♠♣★☾☀[$0141][$0142]　", "　　　←　→　戻　♪") * 2
# Slots left in Japanese on purpose: the character tests of three debug rooms, and the old keyboard arrays of e411
# that nothing reads (docs/re/marker.md).
JAPANESE = {(n, i) for n in (353, 383, 385) for i in range(29, 33)} | {
    (411, i) for a, b in ((48, 54), (64, 70), (96, 113)) for i in range(a, b)}  # the rest of those arrays has no kana
KANA = {code for char, code in text.ENC.items() if len(char) == 1 and "ぁ" <= char <= "ヶ"}

def top(blob):
    """Entries of DATA.BIN itself: too many for datbin.parts."""
    count, = struct.unpack_from("<I", blob)
    offsets = struct.unpack_from(f"<{count}I", blob, 16)
    sizes = struct.unpack_from(f"<{count}I", blob, 16 + 4 * count)
    return [blob[o:o + s] for o, s in zip(offsets, sizes)]

def plain(s):
    """What a message says, whatever the line and page breaks."""
    for token in (" ", "　", "[n]", "[page]"):
        s = s.replace(token, "")
    return s

@unittest.skipUnless(build.CUE.exists() and datbin.DATA_BIN.exists(), "no dump")
class English(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        tmp = Path(tmp.name)
        out = build.build(tmp / "work", tmp / "en.bin", patch=build.english)
        build.run("dumpsxiso.exe", "-x", tmp / "back", "-s", tmp / "back.xml", out.with_suffix(".cue"))
        cls.orig, cls.new, cls.tmp = datbin.DATA_BIN.parent, tmp / "back", tmp
        cls.old_data, cls.new_data = (top((d / "DATA.BIN").read_bytes()) for d in (cls.orig, cls.new))
        cls.codes, cls.blocks = layout.plan()

    def diff(self, a, b, writes, allowed=()):
        """The skill's range and overlap check: b is a plus these (offset, old, new, owner) writes."""
        self.assertEqual(len(a), len(b), [w[3] for w in writes])
        self.assertEqual(romdiff.check(a, b, allowed, writes)[0], [], [w[3] for w in writes])

    def test_only_two_files_change(self):
        files = {p.relative_to(self.orig) for p in self.orig.rglob("*") if p.is_file()}
        self.assertEqual(files, {p.relative_to(self.new) for p in self.new.rglob("*") if p.is_file()})
        changed = {f.as_posix() for f in files if (self.orig / f).read_bytes() != (self.new / f).read_bytes()}
        self.assertEqual(changed, {"DATA.BIN", "SLPM_861.47"})

    def test_exe_writes(self):
        a, b = ((d / "SLPM_861.47").read_bytes() for d in (self.orig, self.new))
        asm = self.tmp / "asm"
        asm.mkdir()
        shutil.copy(self.orig / "SLPM_861.47", asm)
        subprocess.run([ROOT / "tools/armips/armips.exe", ROOT / "tools/pairs.asm", "-erroronwarning"], cwd=asm,
                       check=True)
        name, title = (row["en"] for row in extract.load(extract.SCRIPT / "exe.json"))
        wide = "".join("　" if c == " " else chr(ord(c) + 0xFEE0) for c in title)
        new = [(HOOK[0], (asm / "SLPM_861.47").read_bytes()[slice(*HOOK)], "pairs.asm"),
               (0xa2e64, name.encode("utf-16le").ljust(14, b"\0"), "hero name"),
               (0xa41f4, wide.encode("cp932").ljust(34, b"\0"), "save title")]
        new += [(ram - 0x8000f800, struct.pack("<I", word), f"monologue {ram:#x}")
                for ram, (_, word) in subtitles.MONOLOGUE.items()]
        writes = [(at, a[at:at + len(data)], data, owner) for at, data, owner in new]
        for at, old, data, owner in writes:
            self.assertNotEqual(old, data, owner)
        self.diff(a, b, writes)

    def writes(self):
        """{entry: [(offset in the entry, old, new, owner)]}: the redrawn TIMs and the subtitle records."""
        new = {n: [(at, data, f"gfx {n}@{at:#x}") for at, data in parts] for n, parts in gfx.patches().items()}
        self.assertEqual(sum(map(len, new.values())), 42)  # 31 images and their twins (docs/re/graphics.md)
        for (n, at), (_, band) in subtitles.TALK.items():
            pos = struct.unpack_from("<I", datbin.entry(n), 16 + 4 * 2)[0] + at + 12
            data = struct.pack("<6h", subtitles.X, subtitles.TALK_Y, 0, band * subtitles.TALK_H, subtitles.W,
                               subtitles.TALK_H)
            new.setdefault(n, []).append((pos, data, f"talk {n}.2@{at:#x}"))
        out = {}
        for n, parts in new.items():
            out[n] = [(at, self.old_data[n][at:at + len(data)], data, owner) for at, data, owner in parts]
            for at, old, data, owner in out[n]:
                self.assertNotEqual(old, data, owner)
        return out

    def test_archive_writes(self):
        self.assertEqual(len(self.old_data), len(self.new_data))
        writes = self.writes()
        for n, (a, b) in enumerate(zip(self.old_data, self.new_data)):
            with self.subTest(entry=n):
                if n == FONT:
                    self.assertEqual(b, latin.font(a, self.codes))
                    pixels = []
                    for k in range(3):
                        tim = struct.unpack_from("<I", a, 16 + 4 * k)[0]
                        clut = struct.unpack_from("<I", a, tim + 8)[0]
                        w, h = struct.unpack_from("<HH", a, tim + 8 + clut + 8)
                        pixels.append(range(tim + 20 + clut, tim + 20 + clut + w * 2 * h))
                    self.diff(a, b, [], {i for r in pixels for i in r})
                elif n == insert.datbin.SYSTEM_ENTRY:
                    self.assertEqual(b, insert.pack(self.blocks[n]))
                elif n in self.blocks:
                    self.room(n, a, b, writes.get(n, []))
                else:
                    self.diff(a, b, writes.get(n, []))

    def room(self, n, a, b, writes):
        """Part 5 is the planned message block; the rest is the original plus the writes; later offsets move."""
        count, = struct.unpack_from("<I", a)
        old, new = (struct.unpack_from(f"<{count}I", x, 16) for x in (a, b))
        start, end, stop = old[5], old[6], new[6]
        self.assertEqual(new[:6], old[:6])
        self.assertEqual(b[start:stop], insert.pack(self.blocks[n]))
        self.assertEqual([y - x for x, y in zip(old[6:], new[6:])], [len(b) - len(a)] * (count - 6))
        rest = bytearray(b[:start] + b[stop:])
        struct.pack_into(f"<{count - 6}I", rest, 16 + 4 * 6, *old[6:])
        self.assertTrue(all(at + len(x) <= start or at >= end for at, x, *_ in writes))
        moved = [(at - (end - start) if at >= end else at, *w) for at, *w in writes]
        self.diff(a[:start] + a[end:], bytes(rest), moved)

    def test_every_slot_says_the_script(self):
        english = {row["id"]: row["en"] for _, _, row, _ in layout.slots()}
        shown = {code: pair for pair, code in self.codes.items()}
        kept = set()
        messages = {n: datbin.messages(self.new_data[n] if n == 3 else datbin.parts(self.new_data[n])[5])
                    for n in self.blocks}
        self.assertEqual({n: len(m) for n, m in messages.items()}, {n: len(m) for n, m in self.blocks.items()})
        for n, i, row, _ in layout.slots():
            got = messages[n][i]
            en = row["en"] or english.get(row.get("same"), "")
            with self.subTest(id=row["id"]):
                if n == 411 and i < len(GRID):
                    self.assertEqual(got, text.encode(GRID[i]))
                    self.assertEqual(len(got), 10)
                elif en:
                    self.assertEqual(plain("".join(shown.get(c) or text.decode([c]) for c in got)), plain(en))
                else:
                    self.assertEqual(got, text.encode(row["jp"]))
                    if KANA & set(got):
                        kept.add((n, i))
        self.assertEqual(kept, JAPANESE)
        self.assertEqual(text.ENC["戻"], 0x48d)  # the cell latin.font draws "Bk" in
        for i, name in zip((96, 97, 98), ("Alice", "Remeer", "Lydia")):  # one code a letter: the player edits them
            self.assertEqual(messages[3][i], [ord(c) for c in name])

if __name__ == "__main__":
    unittest.main()
