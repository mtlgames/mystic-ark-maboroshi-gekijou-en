"""The redrawn text images and the subtitle geometry reach the entries, and nothing but text rows changes."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import datbin
import gen_gfx
import gfx
import subtitles
import extract

# Every Japanese text image of docs/re/graphics.md that is redrawn.
SURVEY = set(gen_gfx.PAGES) | set(gen_gfx.LABELS) | {"94.1", "408.3", "228.0", "236.0"}


@unittest.skipUnless(datbin.DATA_BIN.exists(), "disc not unpacked")
class Graphics(unittest.TestCase):
    def test_every_survey_row_is_drawn(self):
        self.assertEqual({p.stem.rsplit("_", 1)[0] for p in gfx.EN.glob("*.png")}, SURVEY)

    def test_import_keeps_size_and_changes_pixels(self):
        for png in gfx.EN.glob("*.png"):
            with self.subTest(png=png.name):
                path, at = gfx.parse(png.stem)
                b, _, t = gfx.tim(path, at)
                old = b[t[6]:t[6] + t[3] * t[4] * 2]
                new = gfx.imported(path, at, png)
                self.assertEqual(len(new), len(old))
                self.assertNotEqual(new, old)

    def test_subtitle_geometry_applies(self):
        rooms = {}
        subtitles.rooms(lambda n: rooms.setdefault(n, bytearray(datbin.entry(n))))
        self.assertEqual(set(rooms), {385, 393, 401})
        exe = bytearray(extract.EXE.read_bytes())
        subtitles.exe(exe)
        with self.assertRaises(ValueError):  # a second pass finds patched code
            subtitles.exe(exe)


if __name__ == "__main__":
    unittest.main()
