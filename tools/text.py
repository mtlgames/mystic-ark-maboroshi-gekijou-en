"""Text codec: u16 message codes <-> script strings (tbl/jp.tbl). Codes: docs/re/text.md.

encode(decode(codes)) == codes for any codes: a code without a character (no glyph, an unknown control) is written
[$XXXX]; a second code for a character (the katakana-row ー, a second 酒) is written [酒$XXXX], so it still reads.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTROLS = {0x08: "[clear]", 0x0B: "[wait]", 0x0C: "[name]", 0x0D: "[n]", 0x0E: "[page]", 0x0F: "[wide]",
            **{0x10 + k: "[pause:%d]" % (1 << k) for k in range(9)}}
TOKEN = re.compile(r"\[[^\]\$]?\$([0-9A-F]{4})\]|\[(?:clear|wait|name|n|page|wide|pause:\d+)\]|.", re.S)


def load(path=ROOT / "tbl/jp.tbl"):
    """(code -> token, token -> code)."""
    dec = {0x20: " "}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            start, chars = line.split("=", 1)
            dec.update(enumerate(chars, int(start, 16)))
    enc = {}
    dec = {c: ch for c, ch in dec.items() if ch != "〓"}  # an unread glyph has no character
    for code, ch in sorted(dec.items()):
        if enc.setdefault(ch, code) != code:
            dec[code] = "[%s$%04X]" % (ch, code)
    dec.update(CONTROLS)
    enc.update({t: c for c, t in CONTROLS.items()})
    return dec, enc


DEC, ENC = load()


def decode(codes):
    return "".join(DEC.get(c, "[$%04X]" % c) for c in codes)


def encode(s):
    out = []
    for m in TOKEN.finditer(s):
        if m[1]:
            out.append(int(m[1], 16))
        elif m[0] in ENC:
            out.append(ENC[m[0]])
        else:
            raise ValueError("no code for %r in %r" % (m[0], s))
    return out
