"""Coverage scan: Japanese outside the message blocks, in every DATA.BIN leaf and the EXE (docs/re/text.md).

usage: python -X utf8 tools/textscan.py
Lists runs of the game's u16 codes holding kana (either byte alignment) and runs of Shift-JIS.
"""
import re
import struct

import datbin
import text

EXE = datbin.ROOT / "work/disc/tree/SLPM_861.47"
MIN_RUN = 6  # shorter runs are noise: model and animation data is full of small u16 values
SJIS = re.compile(rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|[\x88-\x98][\x40-\xfc]|\x81[\x40-\x49\x5b]){4,}")


def kana(c):
    return 0x81 <= c <= 0xB7 or 0xC1 <= c <= 0xF7 or 0x101 <= c <= 0x133


def u16_runs(b):
    """(offset, codes) of maximal runs of text codes with enough kana in them."""
    for align in (0, 1):
        half = b[align:]
        words = struct.unpack("<%dH" % (len(half) // 2), half[:len(half) // 2 * 2])
        start = 0
        for i, c in enumerate(words + (0,)):
            if c in text.DEC and c >= 0x21 or c == 0x0D:
                continue
            run = words[start:i]
            if len(run) >= MIN_RUN and sum(map(kana, run)) * 2 > len(run) and len(set(run)) >= 4:
                yield align + 2 * start, run
            start = i + 1


def sources():
    yield "EXE", EXE.read_bytes()
    for n in range(datbin.count()):
        for path, b in datbin.leaves(datbin.entry(n), (n,)):
            if b[:4] != b"\x04\x00\xff\xff":
                yield ".".join(map(str, path)), b


def main():
    for name, b in sources():
        for at, run in u16_runs(b):
            print("%s\t%#x\tu16\t%s" % (name, at, text.decode(run)))
        for m in SJIS.finditer(b):
            s = m[0].decode("cp932", "ignore")
            if len(re.findall("[぀-ヿ]", s)) * 3 > len(s):
                print("%s\t%#x\tsjis\t%s" % (name, m.start(), s))


if __name__ == "__main__":
    main()
