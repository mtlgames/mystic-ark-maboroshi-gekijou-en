"""The redrawn text images and the subtitle geometry reach the entries, and nothing but text rows changes."""
import re
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import datbin
import gen_gfx
import gfx
import subtitles
import extract

# Written by hand from the surveys in docs/re/graphics.md, never from gen_gfx.py: a row the generator lacks must fail.
PAGES = set("94.1 96.3 102.3 160.3 230.3 232.3 288.3 296.3 298.3 622.3 366.4 370.3 627.3 372.4 372.5 374.5 384.3 "
            "400.3 630.1 408.3".split())
# path: where each readable inscription sits, x0 y0 x1 y1
INSCRIPTIONS = {
    "228.0": [(198, 7, 208, 50)],
    "230.0": [(130, 67, 138, 118), (162, 67, 171, 122)], "232.0": [(130, 67, 138, 118), (162, 67, 171, 122)],
    "230.1": [(193, 137, 255, 152), (118, 9, 125, 26)], "232.1": [(193, 137, 255, 152), (118, 9, 125, 26)],
    "234.0": [(129, 5, 141, 60), (195, 179, 223, 188), (223, 179, 253, 188)],
    "236.0": [(66, 135, 77, 178), (135, 138, 152, 152)],
    "238.0": [(2, 135, 13, 178), (66, 129, 76, 190)],
    "242.0": [(70, 195, 88, 251), (207, 193, 238, 205)],
    "244.0": [(70, 195, 88, 251), (207, 193, 238, 205), (8, 134, 56, 148), (137, 130, 149, 190)],
    "246.0": [(198, 131, 216, 187)],
}
# Rows graphics.md keeps, each with its reason there.
KEPT = {"98.3", "290.1", "8.0", "8.1", "8.2"}


@unittest.skipUnless(datbin.DATA_BIN.exists(), "disc not unpacked")
class Graphics(unittest.TestCase):
    def test_every_survey_row_is_drawn(self):
        drawn = {p.stem.rsplit("_", 1)[0] for p in gfx.EN.glob("*.png")}
        self.assertEqual(drawn, PAGES | set(INSCRIPTIONS))
        table = (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8").split("\n## ")[0]
        rows = [line.split("|")[1] for line in table.splitlines() if line.startswith("|")]
        self.assertEqual({p for row in rows for p in re.findall(r"\d+\.\d+", row)}, drawn | KEPT)

    def test_no_inscription_is_left(self):
        """Only the flat ground and the new ink where the Japanese stood."""
        for path, rects in INSCRIPTIONS.items():
            p = tuple(map(int, path.split(".")))
            b, _, t = gfx.tim(p, 0)
            w, _, old = gfx.indices(b, t)
            new = [v for c in gfx.imported(p, 0, gfx.EN / f"{path}_0.png") for v in (c & 15, c >> 4)]
            signs = gen_gfx.SIGNS[path]
            for x0, y0, x1, y1 in rects:
                with self.subTest(path=path, rect=(x0, y0, x1, y1)):
                    ground, ink = next(s[1:3] for s in signs if s[0][0] <= (x0 + x1) // 2 < s[0][2]
                                       and s[0][1] <= (y0 + y1) // 2 < s[0][3])
                    spots = [y * w + x for y in range(y0, y1) for x in range(x0, x1)]
                    self.assertTrue(any(old[i] != new[i] for i in spots))
                    if path != "236.0" or ground != 1:  # the diamond keeps its frame
                        self.assertEqual({new[i] for i in spots}, {ground, ink})

    def test_committed_images_are_the_generators(self):
        with tempfile.TemporaryDirectory() as tmp:
            gen_gfx.main(Path(tmp))
            self.assertEqual({p.name for p in Path(tmp).glob("*.png")}, {p.name for p in gfx.EN.glob("*.png")})
            for new in Path(tmp).glob("*.png"):
                with self.subTest(png=new.name), Image.open(new) as a, Image.open(gfx.EN / new.name) as b:
                    self.assertEqual((a.size, a.convert("RGBA").tobytes()), (b.size, b.convert("RGBA").tobytes()))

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
