"""DATA.BIN archive, message blocks and the game font. Formats: docs/re/disc.md, docs/re/text.md.

Reads work/disc/tree/DATA.BIN (AGENTS.md "Unpack").
"""
import struct
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_BIN = ROOT / "work/disc/tree/DATA.BIN"
SYSTEM_ENTRY = 3  # the one message block that is a whole entry
PAGE = 378  # glyphs per font page: 21 columns x 18 rows of 12x14
PAGE_STEP = 512  # codes per page: the draw routine (0x2C630) takes cell = bits 0-8, page = bits 9-11
# brightness of font palette indices 0..9 (8.0's CLUT row 0)
SHADES = (0, 60, 90, 112, 145, 180, 255, 190, 110, 60)


@lru_cache(None)
def _data():
    d = DATA_BIN.read_bytes()
    n = struct.unpack_from("<I", d)[0]
    return d, struct.unpack_from("<%dI" % n, d, 0x10), struct.unpack_from("<%dI" % n, d, 0x10 + 4 * n)


def count():
    return len(_data()[1])


def entry(i):
    d, off, size = _data()
    return d[off[i]:off[i] + size[i]]


def parts(b):
    """Children of a sub-archive (`flkA` or zero-padded header form), or None."""
    if len(b) < 16:
        return None
    n = struct.unpack_from("<I", b)[0]
    flka = b[4:8] == b"flkA"
    if not 0 < n < 128 or (not flka and b[4:16] != bytes(12)):
        return None
    off = struct.unpack_from("<%dI" % n, b, 16)
    if flka:
        size = struct.unpack_from("<%dI" % n, b, 16 + 4 * n)
    else:
        size = [y - x for x, y in zip(off, off[1:] + (len(b),))]
    return [b[o:o + s] for o, s in zip(off, size)]


def leaves(b, path, depth=0):
    """(path tuple, bytes) of every leaf file under b."""
    p = parts(b) if depth < 3 else None
    if p:
        for k, child in enumerate(p):
            yield from leaves(child, path + (k,), depth + 1)
    else:
        yield path, b


def messages(block):
    """[[u16 codes]] per id of a message block (header u16 4, 0xFFFF, then u16 offsets from byte 4)."""
    out = []
    for off in struct.unpack_from("<%dH" % (struct.unpack_from("<H", block, 4)[0] // 2), block, 4):
        p, codes = 4 + (off & 0x7FFF), []
        while p + 2 <= len(block):  # some blocks end with slots that point at the end: empty messages
            c = struct.unpack_from("<H", block, p)[0]
            p += 2
            if not c:
                break
            codes.append(c)
        out.append(codes)
    return out


def message_blocks():
    """(path, block) for every message block that has a table."""
    for i in range(count()):
        for path, b in leaves(entry(i), (i,)):
            if b[:4] == b"\x04\x00\xff\xff" and len(b) > 8:
                yield path, b


@lru_cache(None)
def _font():
    """Pixel data of the three 256x256 4bpp font TIMs (DATA.BIN entry 8)."""
    out = []
    for tim in parts(entry(8)):
        clut_len = struct.unpack_from("<I", tim, 8)[0]
        w, h = struct.unpack_from("<HH", tim, 8 + clut_len + 8)
        out.append(tim[20 + clut_len:20 + clut_len + w * 2 * h])
    return out


def glyph(code):
    """14 rows of 12 palette indices (4bpp) for a printable code: page = code >> 9 (font TIM), cell = code & 0x1FF.
    Cells past the 18 rows of a page draw as blank (the viewer shows a gap)."""
    page, cell = divmod(code, PAGE_STEP)
    if page >= len(_font()):
        raise ValueError("no glyph for code %#x" % code)
    if cell >= PAGE:
        return [[0] * 12 for _ in range(14)]
    row, col = divmod(cell, 21)
    px = _font()[page]
    return [[px[(row * 14 + y) * 128 + (col * 12 + x) // 2] >> (x % 2 * 4) & 15 for x in range(12)]
            for y in range(14)]
