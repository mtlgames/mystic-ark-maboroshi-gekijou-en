"""Survey sheets of the 4-bit texture pages that hold several 16-colour palettes (docs/re/graphics.md). timsweep.py shows
every page in its first palette, which turns lettering in the other parts into noise.

    python -X utf8 tools/subpal.py OUTDIR FIRST LAST    entries FIRST..LAST: one PNG a distinct page, sheets of nine

The palette of each 32 x 32 tile is a guess: the one that gives the smoothest picture. Wrong colours are not findings.
"""
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import datbin
import gfx
import timsweep

TILE = 32


def tile(idx, pals):
    best = None
    for pal in pals:
        c = pal[idx]
        spread = c.mean(2).std()
        if spread < 4:
            continue
        rough = (np.abs(np.diff(c, axis=0)).mean() + np.abs(np.diff(c, axis=1)).mean()) / spread
        if best is None or rough < best[0]:
            best = rough, c
    return best[1] if best else pals[0][idx]


def page(b, t):
    """The page as an RGB image, or None when it has a single palette."""
    _, _, _, _, _, clut, data = t
    pals = [np.array([gfx.rgb(c) for c in struct.unpack_from('<16H', b, clut + 32 * k)], float)
            for k in range((data - clut - 12) // 32)]
    if len(pals) < 2:
        return None
    pals = [p for p in pals if p.std() > 8] or pals[:1]
    w, h, idx = gfx.indices(b, t)
    idx = np.array(idx).reshape(h, w)
    out = np.zeros((h, w, 3), np.uint8)
    for y in range(0, h, TILE):
        for x in range(0, w, TILE):
            out[y:y + TILE, x:x + TILE] = tile(idx[y:y + TILE, x:x + TILE], pals)
    return Image.fromarray(out)


def main(out, first, last):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    seen, pages = set(), []
    for n in range(int(first), int(last) + 1):
        for path, b in datbin.leaves(datbin.entry(n), (n,)):
            for t in timsweep.tims(b):
                raw = b[t[6]:t[6] + t[3] * t[4] * 2]
                if t[1] or not t[2] or t[3] * t[4] < 2048 or raw in seen:
                    continue
                seen.add(raw)
                if img := page(b, t):
                    pages.append((gfx.name(path, t[0]), img))
                    img.save(out / f'{pages[-1][0]}.png')
    for k in range(0, len(pages), 9):
        sheet = Image.new('RGB', (1560, 1590), (255, 0, 255))
        for i, (name, img) in enumerate(pages[k:k + 9]):
            x, y = i % 3 * 520, i // 3 * 530
            sheet.paste(img.resize((img.width * 2, img.height * 2), Image.NEAREST), (x, y + 14))
            ImageDraw.Draw(sheet).text((x + 2, y + 1), name)
        sheet.save(out / f'sheet_{k // 9:02}.png')
    print(len(pages), 'pages in', out)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
