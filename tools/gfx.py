"""Text drawn as graphics (docs/re/graphics.md): export TIMs to PNG, find their twins, put redrawn PNGs back.

    python -X utf8 tools/gfx.py export 96.3 102.3 ...   work/gfx/jp/<path>_<offset>.png (every CLUT row: _cN) and its
                                                        twins, for each TIM in those DATA.BIN paths
    python -X utf8 tools/gfx.py check                   every PNG in gfx/en/ re-imports into the original TIM

gfx/en/<path>_<offset>.png is an RGB redraw the size of the original. Import keeps the TIM's CLUT and maps each changed
pixel to the nearest palette colour; unchanged pixels keep their index. Identical TIMs elsewhere get the same pixels.
A palette-mode PNG holds the TIM's own indices and goes in as it is: for textures whose parts use other sub-palettes.
"""
import re
import struct
import sys
from functools import lru_cache

from PIL import Image

import datbin
import timsweep

JP = datbin.ROOT / 'work/gfx/jp'
EN = datbin.ROOT / 'gfx/en'


@lru_cache(None)
def leaf(path):
    """Bytes of a leaf and its byte offset inside the entry."""
    b, at = datbin.entry(path[0]), 0
    for k in path[1:]:
        child = datbin.parts(b)[k]
        at += struct.unpack_from('<I', b, 16 + 4 * k)[0]
        b = child
    return b, at


def tim(path, at):
    b, base = leaf(path)
    for t in timsweep.tims(b):
        if t[0] == at:
            return b, base, t
    raise ValueError(f'no TIM at {path} {at:#x}')


def rgb(c):
    """5-bit channels widened as the PNG shows them; the sweep's c*8 loses white."""
    return tuple((v << 3) | (v >> 2) for v in (c & 31, c >> 5 & 31, c >> 10 & 31))


def palette(b, t, row=0):
    _, mode, colours, _, _, clut, _ = t
    return struct.unpack_from(f'<{colours}H', b, clut + row * colours * 2)


def clut_rows(b, t):
    return struct.unpack_from('<H', b, t[0] + 18)[0] if t[2] else 0


def indices(b, t):
    """Pixel values, one per pixel: palette index, or the 16-bit colour."""
    _, mode, _, w, h, _, data = t
    raw = b[data:data + w * h * 2]
    if mode == 0:
        return w * 4, h, [v for byte in raw for v in (byte & 15, byte >> 4)]
    if mode == 1:
        return w * 2, h, list(raw)
    if mode == 2:
        return w, h, list(struct.unpack(f'<{w * h}H', raw))
    raise ValueError(f'mode {mode}')


def image(b, t, row=0):
    w, h, idx = indices(b, t)
    pal = palette(b, t, row) if t[2] else None
    img = Image.new('RGB', (w, h))
    img.putdata([rgb(pal[i] if pal and i < len(pal) else i if not pal else 0) for i in idx])
    return img


def name(path, at):
    return '.'.join(map(str, path)) + f'_{at:x}'


def parse(stem):
    m = re.fullmatch(r'([\d.]+)_([0-9a-f]+)', stem)
    return tuple(map(int, m[1].split('.'))), int(m[2], 16)


@lru_cache(None)
def catalogue():
    """TIM bytes -> [(path, offset)] over the whole archive."""
    out = {}
    for n in range(datbin.count()):
        for path, b in datbin.leaves(datbin.entry(n), (n,)):
            for t in timsweep.tims(b):
                out.setdefault(b[t[0]:t[6] + t[3] * t[4] * 2], []).append((path, t[0]))
    return out


def twins(path, at):
    b, _, t = tim(path, at)
    return catalogue()[b[t[0]:t[6] + t[3] * t[4] * 2]]


def imported(path, at, png):
    """New pixel bytes for the TIM."""
    b, _, t = tim(path, at)
    w, h, idx = indices(b, t)
    new = Image.open(png)
    if new.size != (w, h):
        raise ValueError(f'{png.name}: {new.size}, original {(w, h)}')
    if new.mode == 'P':
        out = list(new.getdata())
        if t[1] or max(out) > 15:
            raise ValueError(f'{png.name}: index images are for 4-bit TIMs')
        return bytes(a | c << 4 for a, c in zip(out[::2], out[1::2]))
    old, new = image(b, t), new.convert('RGB')
    pal = [rgb(c) for c in palette(b, t)] if t[2] else None
    raw = palette(b, t) if t[2] else ()
    # Colour 0x0000 is transparent on the console: only an exact match may use it.
    solid = [i for i, c in enumerate(raw) if c] if pal else ()
    near = lru_cache(None)(lambda c: min(solid, key=lambda i: sum((x - y) ** 2 for x, y in zip(pal[i], c))))
    out = []
    for i, was, now in zip(idx, old.getdata(), new.getdata()):
        if was == now:
            out.append(i)
        elif pal:
            out.append(raw.index(0) if now == (0, 0, 0) and 0 in raw else near(now))
        else:
            r, g, blue = (v >> 3 for v in now)
            out.append((r | g << 5 | blue << 10) or (0 if i & 0x8000 == 0 else 0x8000))
    if t[1] == 0:
        return bytes(a | c << 4 for a, c in zip(out[::2], out[1::2]))
    return bytes(out) if t[1] == 1 else struct.pack(f'<{len(out)}H', *out)


def patches():
    """{entry: [(byte offset in the entry, new bytes)]} for every PNG in gfx/en and its twins."""
    out = {}
    for png in sorted(EN.glob('*.png')):
        path, at = parse(png.stem)
        data = imported(path, at, png)
        for p, a in twins(path, at):
            _, base, t = tim(p, a)
            out.setdefault(p[0], []).append((base + t[6], data))
    return out


def export(names):
    JP.mkdir(parents=True, exist_ok=True)
    for n in names:
        path = tuple(map(int, n.split('.')))
        b, _ = leaf(path)
        for t in timsweep.tims(b):
            rows = clut_rows(b, t)
            for r in range(max(rows, 1)):
                image(b, t, r).save(JP / (name(path, t[0]) + (f'_c{r}' if r else '') + '.png'))
            w, h, _ = indices(b, t)
            print(name(path, t[0]), f'{w}x{h} mode {t[1]} cluts {rows}', 'twins',
                  ' '.join(name(*x) for x in twins(path, t[0]) if x != (path, t[0])) or '-')


def main(argv):
    if argv[:1] == ['export'] and argv[1:]:
        return export(argv[1:])
    if argv == ['check']:
        found = patches()
        print(sum(map(len, found.values())), 'TIMs in', len(found), 'entries')
        return
    sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
