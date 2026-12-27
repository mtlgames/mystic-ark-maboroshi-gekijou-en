"""English layout and the batch checks built on it."""
import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'tools'))
import batches
import datbin
import extract
import insert
import latin
import layout
import text


class Lines(unittest.TestCase):
    def test_width_counts_full_cells(self):
        self.assertEqual(layout.width('Hello'), 6)
        self.assertEqual(layout.width('Hi, [name]!'), 4 + 16 + 2)
        self.assertEqual(layout.width('a.[pause:16].'), 4)
        self.assertEqual(layout.cells('Well...[pause:32] I see'), ['We', 'll', '..', '. ', '[pause:32]', 'I ', 'se', 'e '])
        # before a name: a half-width letter, no gap
        self.assertEqual(layout.cells('Now, [name]!'), ['No', 'w,', ' ', '[name]', '! '])
        self.assertEqual(layout.encode('a.b[pause:16]c', 'dialogue', {'a.': 0x600, 'c ': 0x601}), [0x600, 0x3e2, 0x14, 0x601])

    def test_wrap(self):
        line = 'one two three four five six seven eight nine ten eleven twelve'
        [page] = layout.pages(line, 'dialogue')
        self.assertEqual(' '.join(page), line)
        self.assertTrue(all(layout.width(x) <= 42 for x in page))
        [page] = layout.pages('x' * 20 + ' ' + 'y' * 20 + ' so.', 'dialogue')
        self.assertGreaterEqual(layout.width(page[-1]), layout.TAIL)  # no orphan
        self.assertEqual(layout.pages('Yes[n]No[page]', 'choice'), [['Yes', 'No'], ['']])

    def test_problems(self):
        self.assertFalse(layout.problems('Yes[n]No', 'choice'))
        self.assertTrue(layout.problems('a[n]b[n]c[n]d', 'choice'))  # the box has three rows
        self.assertEqual(layout.encode('[wide]No', 'dialogue', {'No': 0x600}), [0x600])
        self.assertTrue(layout.problems('word ' * 40, 'dialogue'))
        self.assertFalse(layout.problems('word ' * 20 + '[page]' + 'word ' * 20, 'dialogue'))
        self.assertTrue(layout.problems('A menu entry too long', 'menu'))
        self.assertTrue(layout.problems('[page]'.join(['word ' * 20] * 7), 'dialogue'))  # 8-bit position

    def test_encode(self):
        codes = latin.dictionary(['Yes ', 'No'])
        self.assertEqual(layout.encode('Yes[n]No♪', 'choice', codes),
                         [codes['Ye'], codes['s '], 13, codes['No'], text.ENC['♪']])

    def test_default_names_are_one_code_a_letter(self):
        self.assertEqual(layout.encode('Alice', 'hero', {}), text.encode('Alice'))
        self.assertEqual(layout.width('Alice', 'hero'), 10)
        self.assertFalse(layout.problems('Remeer', 'hero'))
        self.assertTrue(layout.problems('Remeers', 'hero'))

    def test_entry_rules(self):
        entry = dict(jp='[奴$0352]だ！[page]', boxes=['dialogue'], id='x')
        self.assertEqual(batches.clean(entry['jp']), '奴だ！[page]')
        self.assertFalse(batches.problems(entry, "It's him![page]", []))
        self.assertTrue(batches.problems(entry, "It's him!", []))  # the event waits on the page
        self.assertTrue(batches.problems(dict(entry, jp='だ[pause:16]'), 'Hm', []))
        name = dict(jp='ゆうきあきら', boxes=['player'], id='exe:a2e64')
        self.assertFalse(batches.problems(name, 'Akira', []))
        self.assertTrue(batches.problems(name, 'Akira Yuki', []))


@unittest.skipUnless(datbin.DATA_BIN.exists(), 'disc not unpacked')
class Script(unittest.TestCase):
    def test_shipped_english(self):
        entries, terms = batches.index(), batches.glossary()
        self.assertEqual([(i, p) for i, e in entries.items() if e['en'] for p in batches.problems(e, e['en'], terms)], [])
        self.assertEqual(layout.capacity(), [])

    def test_lines_printed_raw(self):
        """The game copies these system messages to one row (0x2CD94): a line break would be drawn as a letter."""
        _, blocks = layout.plan()
        dialogue = [113, 114, 115, 116, 117, 118, 121, 136, 137, 138, 152, 153, 164, 165]
        for i in dialogue + [i for i in range(11) if blocks[3][i]] + list(range(384, 544)):
            with self.subTest(id=i):
                self.assertFalse({13, 14} & set(blocks[3][i]))
        for i in dialogue:
            self.assertLessEqual(len(blocks[3][i]), 21 if i in (136, 137, 138, 152, 153, 164, 165) else 17)
        for i in (164, 165):  # the coin puzzle writes the number of moves over the second cell (0x62788)
            self.assertEqual(blocks[3][i][1], text.ENC['　'])

    def test_untranslated_slots_keep_their_codes(self):
        _, blocks = layout.plan()
        shown = {e['id']: e['shown'] for e in batches.index().values()}
        for n, block in extract.blocks():
            messages = datbin.messages(block)
            self.assertEqual(len(messages), len(blocks[n]))
            for i, (jp, new) in enumerate(zip(messages, blocks[n])):
                if not shown[f'e{n:03d}:{i:04d}'] and not (n == 411 and i < len(layout.KEYBOARD)):
                    self.assertEqual(jp, new)
            self.assertEqual(datbin.messages(insert.pack(blocks[n])), blocks[n])


if __name__ == '__main__':
    unittest.main()
