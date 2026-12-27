"""Limits that must survive replacing the markers with real English."""
import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'tools'))
import datbin
import extract
import insert
import latin
import marker


class Pairs(unittest.TestCase):
    def test_all_printables_and_gutter(self):
        self.assertEqual(set(latin.ROWS), set(marker.ASCII))
        self.assertEqual(len(set(latin.ALPHABET)), 64)
        for c in marker.ASCII:
            with self.subTest(c=c):
                pixels = list(latin.pixels(c * 2))
                self.assertEqual(len(pixels), 14)
                self.assertEqual(any(map(any, pixels)), c != ' ')
                source = bytes.fromhex(latin.ROWS[c])
                self.assertLessEqual(len(source), 12)
                self.assertTrue(all(value < 32 for value in source))
                for row in pixels:
                    self.assertEqual(len(row), 12)
                    self.assertEqual(row[5], 0)
                    self.assertEqual(row[:6], row[6:])

    def test_both_paths(self):
        pairs = [a+b for a in latin.ALPHABET[24:] for b in latin.ALPHABET]
        stress = latin.dictionary(pairs, stress=True)
        self.assertEqual(set(stress.values()), set(range(0x600, 0x1000)))
        for pair, code in stress.items():
            self.assertEqual(pair, latin.ALPHABET[code >> 6] + latin.ALPHABET[code & 63])
        normal = latin.dictionary(pairs + ['x7', 'zz', 'zz'])
        self.assertIn(normal['zz'], latin.STATIC)
        self.assertIn(normal['x7'], latin.STATIC)
        self.assertNotIn(0x48d, normal.values())
        self.assertEqual(len(set(normal.values())), len(normal))

    def test_controls_and_offset(self):
        codes = latin.dictionary(['A ', 'BC'])
        self.assertEqual(marker.encode('A\nBC\fA', codes), [codes['A '], 13, codes['BC'], 14, codes['A ']])
        with self.assertRaises(ValueError):
            marker.encode('BC' * 256, codes)


@unittest.skipUnless(datbin.DATA_BIN.exists(), 'disc not unpacked')
class Blocks(unittest.TestCase):
    def test_layout(self):
        _, labels, _, blocks = marker.plan()
        self.assertEqual(len(blocks), 120)
        for n, jp in extract.blocks():
            with self.subTest(n=n):
                b = insert.pack(blocks[n])
                self.assertEqual(len(blocks[n]), len(datbin.messages(jp)))
                self.assertEqual(datbin.messages(b), blocks[n])
                self.assertLessEqual(len(b), insert.limit(n))
                for i, s in enumerate(labels[n]):
                    if s:
                        self.assertLessEqual(max(map(len, s.splitlines())), marker.WIDTH[marker.group(n, i)])
                if n != 3:
                    room = insert.room_entry(n, b)
                    expected = datbin.parts(datbin.entry(n))
                    expected[5] = b
                    self.assertEqual(datbin.parts(room), expected)
        self.assertTrue(all(len(s) == 10 for s in blocks[411][:24]))
        self.assertEqual(blocks[411][23][7], 0x48d)
        self.assertEqual(len(marker.TITLE), 32)
