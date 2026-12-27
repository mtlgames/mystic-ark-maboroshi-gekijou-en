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
# pairs.asm: the sprite loop, and the four words that make a name's letters half-width
HOOKS = [(a - 0xf800, b - 0xf800) for a, b in ((0x2c6a0, 0x2c81c), (0x37210, 0x37214), (0x37218, 0x37220),
                                               (0x37224, 0x37228))]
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
    for token in (" ", "　", "[n]", "[page]", "[wide]"):  # no wide text: pairs.asm cannot draw it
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
        new = [(hook[0], (asm / "SLPM_861.47").read_bytes()[slice(*hook)], "pairs.asm") for hook in HOOKS]
        new += [(0xa2e64, name.encode("utf-16le").ljust(14, b"\0"), "hero name"),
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
                    self.check_font(a, b)
                elif n == insert.datbin.SYSTEM_ENTRY:
                    self.assertEqual(b, insert.pack(self.blocks[n]))
                elif n in self.blocks:
                    self.room(n, a, b, writes.get(n, []))
                else:
                    self.diff(a, b, writes.get(n, []))

    def check_font(self, a, b):
        """Only the tiles of the split alphabet, the half-width letters, the assigned pairs and the Back key change.
        Page 0 (the names on the entry screen, numerals and symbols) and the button icons stay."""
        tiles = [(0x400 + i, ch + " ") for i, ch in enumerate(latin.ALPHABET)]
        tiles += [(0x200 + c - 0x20, latin.NAME_TILES[0x200 + c - 0x20] + " ") for c in range(0x20, 0x80)]
        tiles += [(code, pair) for pair, code in self.codes.items() if code < 0x600] + [(0x48d, "Bk")]
        writes = []
        for code, pair in tiles:
            page, cell = divmod(code, 512)
            self.assertTrue(page in (1, 2) and cell < datbin.PAGE and code not in latin.BUTTONS, f"{pair!r} at {code:#x}")
            tim = struct.unpack_from("<I", a, 16 + 4 * page)[0]
            base = tim + 20 + struct.unpack_from("<I", a, tim + 8)[0]
            rows = [bytes.fromhex(latin.ROWS[ch]).ljust(12, b"\0") for ch in pair]
            for y in range(14):  # 12 pixels, two a byte, low nibble first; five columns and a blank per letter
                bits = [y >= 2 and x < 5 and bool(r[y - 2] & (16 >> x)) for r in rows for x in range(6)]
                new = bytes(low | high << 4 for low, high in zip(bits[::2], bits[1::2]))
                at = base + (cell // 21 * 14 + y) * 128 + cell % 21 * 6
                writes.append((at, a[at:at + 6], new, f"{pair!r} {code:#x} row {y}"))
        self.diff(a, b, writes)

    def check_archive(self, a, b):
        """The outer archive byte for byte: the original header, then each entry padded to a 2048-byte sector."""
        count, = struct.unpack_from("<I", a)
        first, = struct.unpack_from("<I", a, 16)
        self.assertEqual(first % 2048, 0)
        header, body = bytearray(a[:first]), bytearray()
        for i, entry in enumerate(top(b)):
            struct.pack_into("<I", header, 16 + 4 * i, first + len(body))
            struct.pack_into("<I", header, 16 + 4 * (count + i), len(entry))
            body += entry + bytes(-len(entry) % 2048)
        self.assertEqual(len(b), first + len(body))
        self.assertTrue(b == header + body, "DATA.BIN header or padding differs")

    def test_archive_layout(self):
        a, b = ((d / "DATA.BIN").read_bytes() for d in (self.orig, self.new))
        self.check_archive(a, a)
        self.check_archive(a, b)
        with self.assertRaises(AssertionError):  # the signature after the entry count
            self.check_archive(a, b[:4] + b"XXXX" + b[8:])
        count, = struct.unpack_from("<I", b)
        table = struct.unpack_from(f"<{2 * count}I", b, 16)
        end = next(o + s for o, s in zip(table, table[count:]) if s % 2048)
        with self.assertRaises(AssertionError):  # padding
            self.check_archive(a, b[:end] + b"X" + b[end + 1:])

    def test_font_check_rejects_a_blanked_page_0_letter(self):
        b = bytearray(self.new_data[FONT])
        tim = struct.unpack_from("<I", b, 16)[0]
        base = tim + 20 + struct.unpack_from("<I", b, tim + 8)[0]
        row, col = divmod(text.ENC["A"], 21)
        for y in range(14):
            at = base + (row * 14 + y) * 128 + col * 6
            b[at:at + 6] = bytes(6)
        self.assertNotEqual(b, self.new_data[FONT])
        with self.assertRaises(AssertionError):
            self.check_font(self.old_data[FONT], bytes(b))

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
        half = {0x380 + ord(c): c for c in map(chr, range(0x20, 0x7e)) if c not in "\\^_`"}  # pairs.asm draws these
        self.assertFalse(half.keys() & shown.keys())
        shown.update(half)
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
                    self.assertNotIn(text.ENC["[wide]"], got)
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
