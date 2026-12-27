"""Roundtrip: script/*.json encodes back to the original bytes, and covers every string of every block."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import datbin
import extract
import text


class Codec(unittest.TestCase):
    def test_every_code_roundtrips(self):
        codes = list(range(1, 0x10000))
        self.assertEqual(text.encode(text.decode(codes)), codes)

    def test_reads_japanese(self):
        self.assertEqual(text.decode([0x86, 0xC0, 0x80, 0x0D, 0x0C, 0x40]), "か[ー$00C0]ー[n][name]　")


@unittest.skipUnless(datbin.DATA_BIN.exists(), "disc not unpacked")
class Disc(unittest.TestCase):
    def test_blocks(self):
        blocks = extract.blocks()
        self.assertEqual(len(blocks), 120)
        for n, block in blocks:
            with self.subTest(entry=n):
                built = extract.build_block(extract.load(extract.SCRIPT / ("e%03d.json" % n)))
                # trailing zeros are padding; anything else unexplained is a missed string
                self.assertEqual(built.ljust(len(block), b"\0"), block.ljust(len(built), b"\0"))

    def test_exe(self):
        exe = extract.EXE.read_bytes()
        for e in extract.load(extract.SCRIPT / "exe.json"):
            with self.subTest(id=e["id"]):
                if e["kind"] == "u16":
                    codes = text.encode(e["jp"]) + [0]
                    raw = struct.pack("<%dH" % len(codes), *codes)
                else:
                    raw = e["jp"].encode("cp932") + b"\0"
                self.assertEqual(exe[e["at"]:e["at"] + len(raw)], raw)


if __name__ == "__main__":
    unittest.main()
