"""Message blocks and font parse from the unpacked disc (skipped in a clone without it)."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import datbin


class Messages(unittest.TestCase):
    def test_offsets_are_from_byte_4_and_end_slots_are_empty(self):
        table = struct.pack("<3H", 6, 12, 12)
        block = b"\x04\x00\xff\xff" + table + struct.pack("<3H", 0x83, 0x0D, 0)
        self.assertEqual(datbin.messages(block), [[0x83, 0x0D], [], []])

    @unittest.skipUnless(datbin.DATA_BIN.exists(), "disc not unpacked")
    def test_disc(self):
        blocks = list(datbin.message_blocks())
        self.assertEqual(len(blocks), 120)
        self.assertEqual(sum(len(datbin.messages(b)) for _, b in blocks), 8812)
        self.assertEqual(len(datbin.messages(datbin.entry(datbin.SYSTEM_ENTRY))), 736)
        codes = {c for _, b in blocks for m in datbin.messages(b) for c in m if c >= 0x20}
        self.assertLess(max(codes), 3 * datbin.PAGE_STEP)
        for c in (0x41, 0x83, 0x200, 0x45F):
            self.assertTrue(any(map(any, datbin.glyph(c))), hex(c))


if __name__ == "__main__":
    unittest.main()
