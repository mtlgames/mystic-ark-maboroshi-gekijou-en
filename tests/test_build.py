"""A fresh English build writes only where it may, and leaves no Japanese in any message."""
import struct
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
import layout
import subtitles
import text

# EXE file offsets the build may write: the sprite loop (pairs.asm), the hero name, the save title, the monologue.
EXE = [(0x2c6a0 - 0xf800, 0x2c81c - 0xf800), (0xa2e64, 0xa2e72), (0xa41f4, 0xa4216),
       *((ram - 0x8000f800, ram - 0x8000f800 + 4) for ram in subtitles.MONOLOGUE)]
FONT = 8


def top(blob):
    """Entries of DATA.BIN itself: too many for datbin.parts."""
    count, = struct.unpack_from("<I", blob)
    offsets = struct.unpack_from(f"<{count}I", blob, 16)
    sizes = struct.unpack_from(f"<{count}I", blob, 16 + 4 * count)
    return [blob[o:o + s] for o, s in zip(offsets, sizes)]


@unittest.skipUnless(build.CUE.exists() and datbin.DATA_BIN.exists(), "no dump")
class English(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        work = Path(tmp.name) / "work"
        build.build(work, Path(tmp.name) / "en.bin", patch=build.english)
        cls.orig, cls.new = datbin.DATA_BIN.parent, work / "tree"

    def test_only_two_files_change(self):
        files = {p.relative_to(self.orig) for p in self.orig.rglob("*") if p.is_file()}
        self.assertEqual(files, {p.relative_to(self.new) for p in self.new.rglob("*") if p.is_file()})
        changed = {f.as_posix() for f in files if (self.orig / f).read_bytes() != (self.new / f).read_bytes()}
        self.assertEqual(changed, {"DATA.BIN", "SLPM_861.47"})

    def test_exe_writes_stay_in_range(self):
        a, b = ((d / "SLPM_861.47").read_bytes() for d in (self.orig, self.new))
        self.assertEqual(len(a), len(b))
        stray = [hex(i) for i, (x, y) in enumerate(zip(a, b)) if x != y and not any(s <= i < e for s, e in EXE)]
        self.assertEqual(stray, [])

    def test_archive_writes_and_no_japanese(self):
        old, new = (top((d / "DATA.BIN").read_bytes()) for d in (self.orig, self.new))
        self.assertEqual(len(old), len(new))
        blocks = dict(extract.blocks())
        drawn = gfx.patches()
        rooms = {n for n, _ in subtitles.TALK}
        allowed = {3, FONT} | set(blocks) | set(drawn) | rooms
        self.assertEqual({i for i, (a, b) in enumerate(zip(old, new)) if a != b} - allowed, set())
        for n in set(blocks) - {3} - set(drawn) - rooms:  # a room's other parts stay
            a, b = datbin.parts(old[n]), datbin.parts(new[n])
            self.assertEqual(a[:5] + a[6:], b[:5] + b[6:], n)
        # Kanji pages now hold English pairs, so kana (font page 0) is what Japanese left behind would use.
        kana = {code for char, code in text.ENC.items() if len(char) == 1 and "ぁ" <= char <= "ヶ"}
        left = []
        for n, i, row, box in layout.slots():
            if box:
                message = datbin.messages(new[n] if n == 3 else datbin.parts(new[n])[5])[i]
                if kana & set(message):
                    left.append(row["id"])
        self.assertEqual(left, [])


if __name__ == "__main__":
    unittest.main()
