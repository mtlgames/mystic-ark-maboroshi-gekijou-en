"""Dump every string to script/*.json and rebuild blocks from it. Formats: docs/re/text.md.

usage: python -X utf8 tools/extract.py [--force]
--force regenerates jp/at from the disc and keeps every other field (en, notes) by id.

script/eNNN.json: one message block (DATA.BIN entry NNN), one entry per slot in slot order:
  id eNNN:SSSS, at (byte offset from byte 4 of the block), jp, en, same (id of the first entry with this jp)
  plus eNNN:xOOOO orphan strings that no slot points at (never shown; kept for the roundtrip).
script/exe.json: strings outside the blocks, fixed places in SLPM_861.47: id, at (file offset), kind, size, jp, en.
"""
import argparse
import json
import struct

import datbin
import text

SCRIPT = datbin.ROOT / "script"
EXE = datbin.ROOT / "work/disc/tree/SLPM_861.47"
# (file offset, kind, bytes the string may take incl. terminator): default player name, memory card save title
EXE_STRINGS = ((0xA2E64, "u16", 14), (0xA41F4, "sjis", 34))


def blocks():
    """(entry number, block bytes) of every message block."""
    return [(path[0], b) for path, b in datbin.message_blocks()]


def words(b, at):
    """u16 codes from byte `at` up to the terminator."""
    out = []
    while at + 2 <= len(b) and (c := struct.unpack_from("<H", b, at)[0]):
        out.append(c)
        at += 2
    return out


def dump_block(n, b):
    count = struct.unpack_from("<H", b, 4)[0] // 2
    covered = bytearray(len(b))
    covered[:4 + 2 * count] = b"\1" * (4 + 2 * count)
    entries = []
    for slot, at in enumerate(struct.unpack_from("<%dH" % count, b, 4)):
        codes = words(b, 4 + at)
        end = min(len(b), 4 + at + 2 * len(codes) + 2)
        covered[4 + at:end] = b"\1" * (end - 4 - at)
        entries.append({"id": "e%03d:%04d" % (n, slot), "at": at, "jp": text.decode(codes), "en": ""})
    p = 0
    while p < len(b):
        if not covered[p] and b[p:p + 2] != b"\0\0":
            codes = words(b, p)
            entries.append({"id": "e%03d:x%04x" % (n, p - 4), "at": p - 4, "jp": text.decode(codes), "en": "",
                            "orphan": True})
            p += 2 * len(codes)
        p += 2
    return entries


def build_block(entries):
    """The block bytes for a dumped entry list (jp only): header, slot offsets, strings at their offsets."""
    slots = [e for e in entries if not e.get("orphan")]
    out = bytearray(b"\x04\x00\xff\xff" + struct.pack("<%dH" % len(slots), *(e["at"] for e in slots)))
    for e in entries:
        codes = text.encode(e["jp"]) + [0]
        at = 4 + e["at"]
        out.extend(bytes(max(0, at - len(out))))
        out[at:at + 2 * len(codes)] = struct.pack("<%dH" % len(codes), *codes)
    return bytes(out)


def exe_string(exe, at, kind, size):
    if kind == "u16":
        return text.decode(words(exe[:at + size], at))
    return exe[at:at + size].split(b"\0")[0].decode("cp932")


def dump():
    """{file stem: entries} for the whole disc."""
    out = {"e%03d" % n: dump_block(n, b) for n, b in blocks()}
    first = {}
    for entries in out.values():
        for e in entries:
            if e["jp"] and not e.get("orphan") and first.setdefault(e["jp"], e["id"]) != e["id"]:
                e["same"] = first[e["jp"]]
    exe = EXE.read_bytes()
    out["exe"] = [{"id": "exe:%05x" % at, "at": at, "kind": kind, "size": size,
                   "jp": exe_string(exe, at, kind, size), "en": ""} for at, kind, size in EXE_STRINGS]
    return out


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if any(SCRIPT.glob("*.json")) and not a.force:
        raise SystemExit("script/ exists: --force to regenerate (keeps en and notes)")
    SCRIPT.mkdir(exist_ok=True)
    for stem, entries in dump().items():
        path = SCRIPT / (stem + ".json")
        if path.exists():
            old = {e["id"]: e for e in load(path)}
            for e in entries:
                e.update({k: v for k, v in old.get(e["id"], {}).items() if k not in ("at", "jp", "same", "orphan")})
        path.write_text(json.dumps(entries, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(list(SCRIPT.glob("*.json"))), "files in", SCRIPT)


if __name__ == "__main__":
    main()
