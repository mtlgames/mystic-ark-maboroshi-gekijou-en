"""Graphics-text survey: every distinct TIM in DATA.BIN on contact sheets in work/sweep/, with index.tsv."""
import hashlib
import struct

import datbin
import png

OUT = datbin.ROOT / "work/sweep"
CELL, COLS = 256, 6


def tims(b):
    """(offset, mode, clut size or 0, width in halfwords, height, clut offset, pixel offset) of each TIM in b."""
    i = 0
    while i + 20 <= len(b):
        if b[i:i + 4] == b"\x10\0\0\0" and b[i + 4] in (0, 1, 2, 3, 8, 9, 10) and b[i + 5:i + 8] == b"\0\0\0":
            flags, p, colours = b[i + 4], i + 8, 0
            if flags & 8:
                length, _, _, cw, ch = struct.unpack_from("<IHHHH", b, p)
                if length != 12 + cw * ch * 2:
                    i += 4
                    continue
                colours, p = cw, p + length
            if p + 12 <= len(b):
                length, _, _, w, h = struct.unpack_from("<IHHHH", b, p)
                if length == 12 + w * h * 2 and 0 < w <= 1024 and 0 < h <= 512:
                    yield i, flags & 7, colours, w, h, i + 20, p + 12
                    i = p + length
                    continue
        i += 4


def rgb(c):
    return bytes(((c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8))


def rows_of(b, mode, colours, w, h, clut_at, data_at):
    bpp = (4, 8, 16, 24)[mode & 3]
    pal = struct.unpack_from("<%dH" % colours, b, clut_at) if colours else ()
    use_pal = len(set(pal[:1 << min(bpp, 8)])) > 2  # fonts and masks have flat palettes: show raw indices
    out = []
    for y in range(h):
        line = b[data_at + y * w * 2:data_at + (y + 1) * w * 2]
        if bpp > 8:
            out.append(b"".join(rgb(c) for c in struct.unpack("<%dH" % w, line)) if bpp == 16 else line[:w * 2 // 3 * 3])
            continue
        idx = [v for byte in line for v in (byte & 15, byte >> 4)] if bpp == 4 else line
        if use_pal:
            out.append(b"".join(rgb(pal[i]) if i < len(pal) else b"\0\0\0" for i in idx))
        else:
            out.append(b"".join(bytes([i * (17 if bpp == 4 else 1)]) * 3 for i in idx))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    seen, cells = set(), []
    for n in range(datbin.count()):
        for path, b in datbin.leaves(datbin.entry(n), (n,)):
            for at, mode, colours, w, h, clut_at, data_at in tims(b):
                key = hashlib.sha1(b[at:data_at + w * h * 2]).digest()
                if key in seen or w * h * 2 < 512:
                    continue
                seen.add(key)
                rows = rows_of(b, mode, colours, w, h, clut_at, data_at)
                for cy in range(0, len(rows), CELL):
                    for cx in range(0, len(rows[0]) // 3, CELL):
                        name = ".".join(map(str, path))
                        cells.append((name, at, cx, cy, [r[cx * 3:(cx + CELL) * 3] for r in rows[cy:cy + CELL]]))
    step, pitch = COLS * COLS, CELL + 8
    index = ["sheet\trow\tcol\tpath\tat\tx\ty"]
    for s in range(0, len(cells), step):
        canvas = [bytearray(bytes((80, 0, 80)) * COLS * pitch) for _ in range(COLS * pitch)]
        for k, (path, at, cx, cy, rows) in enumerate(cells[s:s + step]):
            row, col = divmod(k, COLS)
            for y, r in enumerate(rows):
                canvas[row * pitch + y][col * pitch * 3:col * pitch * 3 + len(r)] = r
            index.append(f"{s // step}\t{row}\t{col}\t{path}\t{at:#x}\t{cx}\t{cy}")
        png.write(OUT / f"s{s // step:03d}.png", COLS * pitch, [bytes(r) for r in canvas])
    (OUT / "index.tsv").write_text("\n".join(index) + "\n", encoding="utf-8")
    print(len(seen), "distinct TIMs,", len(cells), "cells")


if __name__ == "__main__":
    main()
