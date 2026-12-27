"""Render original messages with the game's font (control codes break the line).

usage: python -X utf8 tools/msgsheet.py ENTRY [--first N] [--count N] [--out work/msg.png]
ENTRY is a DATA.BIN entry: 3 = system text, else a room entry (its part 5).
"""
import argparse

import datbin
import png


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entry", type=int)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--count", type=int, default=20)
    ap.add_argument("--out", default=str(datbin.ROOT / "work/msg.png"))
    a = ap.parse_args()
    e = datbin.entry(a.entry)
    block = e if a.entry == datbin.SYSTEM_ENTRY else datbin.parts(e)[5]
    lines = []
    for codes in datbin.messages(block)[a.first:a.first + a.count]:
        lines.append([])
        for c in codes:
            if c < 0x20:
                lines.append([])
            else:
                lines[-1].append(c)
        lines.append([])
    width = 12 * max(1, max(map(len, lines)))
    rows = []
    for line in lines:
        glyphs = [datbin.glyph(c) for c in line]
        for y in range(15):
            r = b"".join(bytes([datbin.SHADES[v]]) * 3 for g in glyphs for v in (g[y] if y < 14 else [0] * 12))
            rows.append(r.ljust(width * 3, b"\0"))
    big = [bytes(b for i in range(0, len(r), 3) for b in r[i:i + 3] * 2) for r in rows for _ in range(2)]
    png.write(a.out, width * 2, big)
    print(a.out)


if __name__ == "__main__":
    main()
