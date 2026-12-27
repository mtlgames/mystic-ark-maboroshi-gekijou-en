"""Original 5-pixel Latin glyphs, two per 12x14 cell. Each hex byte is one row, bit 4 at left."""
import struct
from collections import Counter

import datbin

ROWS = {
    ' ': '', '!': '0404040404040004', '"': '0a0a0a', '#': '000a1f0a0a1f0a',
    '$': '040f14140e05051e04', '%': '0915150a040a151512', '&': '0c1212140815120d',
    "'": '040408', '(': '020408080808080402', ')': '080402020202020408',
    '*': '0004150e1504', '+': '000004041f0404', ',': '000000000000040408',
    '-': '000000001f', '.': '0000000000000004', '/': '010102020408081010',
    '0': '0e1111131911110e', '1': '040c14040404040e', '2': '0e1101010204081f',
    '3': '1f0102060111110e', '4': '02060a12121f0202', '5': '1f10101e0101110e',
    '6': '0608101e1111110e', '7': '1f01020204040808', '8': '0e11110e1111110e',
    '9': '0e1111110f01020c', ':': '00000400000004', ';': '000004000000040408',
    '<': '0001020408040201', '=': '0000001f001f', '>': '0010080402040810',
    '?': '0e11010204040004', '@': '0e1115171710100f',
    'A': '040a1111111f1111', 'B': '1e11111e1111111e', 'C': '0e1110101010110e',
    'D': '1c1211111111121c', 'E': '1f10101e1010101f', 'F': '1f10101e10101010',
    'G': '0e1110101711110f', 'H': '1111111f11111111', 'I': '0e0404040404040e',
    'J': '070202020202120c', 'K': '1112141814121111', 'L': '101010101010101f',
    'M': '111b151511111111', 'N': '1119191515131311', 'O': '0e1111111111110e',
    'P': '1e1111111e101010', 'Q': '0e1111111115120d01', 'R': '1e1111111e141211',
    'S': '0e1110080601110e', 'T': '1f04040404040404', 'U': '111111111111110e',
    'V': '11111111110a0a04', 'W': '111111111515150a', 'X': '11110a04040a1111',
    'Y': '11110a0404040404', 'Z': '1f0102040408101f',
    '[': '0e080808080808080e', '\\': '101008080402020101', ']': '0e020202020202020e',
    '^': '040a11', '_': '00000000000000001f', '`': '080402',
    'a': '00000e010f11130d', 'b': '1010161911111916', 'c': '00000e111010110e',
    'd': '01010d131111130d', 'e': '00000e111f10100f', 'f': '0609081e08080808',
    'g': '00000d1311110f01110e', 'h': '1010161911111111', 'i': '04000c040404040e',
    'j': '0200060202020202120c', 'k': '1010121418141211', 'l': '0c0404040404040e',
    'm': '00001a1515151515', 'n': '0000161911111111', 'o': '00000e111111110e',
    'p': '00001619111119161010', 'q': '00000d131111130d0101', 'r': '0000161910101010',
    's': '00000f100c02011e', 't': '0008081e08080806', 'u': '000011111111130d',
    'v': '00001111110a0a04', 'w': '000011111515150a', 'x': '0000110a04040a11',
    'y': '00001111110a0a040408', 'z': '00001f010204081f',
    '{': '020404040804040402', '|': '040404040404040404', '}': '080404040204040408',
    '~': '000000000d12',
}

# The low six bits pick the right letter. Left indices start at 24 (code 0x600).
ALPHABET = "BCDEFGJKLMNPQRUVXYZ:;\"-)" + "abcdefghijklmnopqrstuvwxyz .,?!'AITHOSW("
BUTTONS = range(0x4ce, 0x4d2)  # controller buttons: cross, circle, square, triangle
# The player's name in dialogue: pairs.asm turns page-0 code c (0x20-0x7F) into 0x380 + c, which draws the half-width
# letter in cell 0x200 + c - 0x20 and pulls the rest of the row six pixels left.
NAME_TILES = {0x200 + c - 0x20: {0x40: ' ', 0x5c: '\\', 0x5e: '~', 0x5f: '@', 0x60: ' ', 0x7e: ' ', 0x7f: '-'}.get(c, chr(c))
              for c in range(0x20, 0x80)}
HALF = {ch: cell + 0x1a0 for cell, ch in reversed(NAME_TILES.items())}  # letter -> its code
STATIC = [p * 512 + i for p in (1, 2) for i in range(64 if p == 2 else len(NAME_TILES), datbin.PAGE)
          if p * 512 + i != 0x48d and p * 512 + i not in BUTTONS]  # 0x48d: name-entry Back key


def cells(line):
    for i in range(0, len(line), 2):
        yield line[i:i + 2].ljust(2)


def dictionary(lines, *, stress=False):
    """Assign uncommon pairs first. Spend remaining tiles on the most frequent pairs to save GPU packets."""
    counts = Counter(pair for line in lines for pair in cells(line))
    codes = {}
    for pair in counts:
        a, b = map(ALPHABET.find, pair)
        if a >= 24 and b >= 0:
            codes[pair] = a * 64 + b
    rare = sorted(counts.keys() - codes.keys())
    if len(rare) > len(STATIC):
        raise ValueError(f"{len(rare)} uncommon pairs exceed {len(STATIC)} tiles")
    extra = [] if stress else sorted(codes, key=lambda p: (-counts[p], p))
    codes.update(zip(rare + extra, STATIC))
    return codes


def pixels(pair):
    rows = [bytes.fromhex(ROWS[ch]).ljust(12, b'\0') for ch in pair]
    for y in range(14):
        yield [1 if y >= 2 and row[y - 2] & (16 >> x) else 0 for row in rows for x in range(6)]


def font(original, codes):
    out = bytearray(original)
    tiles = {0x400 + i: ch + ' ' for i, ch in enumerate(ALPHABET)}
    tiles.update({code: ch + ' ' for code, ch in NAME_TILES.items()})
    tiles.update({code: pair for pair, code in codes.items() if code < 0x600})
    tiles[0x48d] = 'Bk'  # the name-entry Back key, 戻 on the original
    for code, pair in tiles.items():
        page, cell = divmod(code, 512)
        row, col = divmod(cell, 21)
        tim = struct.unpack_from('<I', out, 16 + page * 4)[0]
        base = tim + 20 + struct.unpack_from('<I', out, tim + 8)[0]
        for y, line in enumerate(pixels(pair)):
            pos = base + (row * 14 + y) * 128 + col * 6
            out[pos:pos + 6] = bytes(a | b << 4 for a, b in zip(line[::2], line[1::2]))
    return out
