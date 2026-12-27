"""English layout: script `en` strings -> wrapped lines -> font codes, against the measured boxes (docs/boxes.tsv).

`en` holds logical text: [page] ends a page, [n] is a hard break (or separates options), other lines wrap here.
Widths are 6-pixel half cells. Text goes out in pairs, so each run between inline codes rounds up to a full cell.
"""
import re

import extract
import insert
import latin
import marker
import text

WIDTH = marker.WIDTH
ROWS = dict(dialogue=3, portrait=3, choice=3, detail=3, ark=3, save=3, question=2)  # others: one row
WRAP = {'dialogue', 'portrait', 'detail', 'ark', 'save'}  # elsewhere each [n] line is its own record
NAME = 16  # eight keys, one full cell each
CONTROL = re.compile(r'(\[(?:clear|wait|name|page|wide|pause:\d+)\])')
TOKEN = re.compile(r'\[(?:clear|wait|n|name|page|wide|pause:\d+)\]')
MAX_CODES = 255  # 8-bit read position (docs/re/marker.md)
TAIL = 12  # a shorter last line looks orphaned: narrow the page until it fills up


_KEYS = ('ABCDEFGHIJ', 'KLMNOPQRST', 'UVWXYZ　　　　', 'abcdefghij', 'klmnopqrst', 'uvwxyz　　　　',
         '0123456789', ',.!?\'"-:&~', '()[]{}+*/=', '#$%;<>@|　　', '♥♦♠♣★☾☀[$0141][$0142]　', '　　　←　→　戻　♪')
# e411:0000-0023 are the name-entry rows (one code per key, 戻 = back). The list wraps, so the set repeats.
KEYBOARD = _KEYS * 2
# A later slot points into the middle of this message on the disc. The box draws only the lines before that suffix,
# so the English drops it (the later slot keeps its own copy).
SHARED_SUFFIX = {'e237:0193': '[n]夢のカード[n]思い出のカード[n]1つ戻る'}


def symbol(c):
    """A character outside ASCII whose glyph the English font leaves alone: font page 0 and the button icons."""
    return c > '~' and ((code := text.ENC.get(c, 0x1000)) < 0x143 or code in latin.BUTTONS)


def cells(line):
    """One row as a list of pairs, symbols and inline codes."""
    out, parts = [], CONTROL.split(line)
    for k, part in enumerate(parts):
        if k % 2:
            out.append(part)
            continue
        runs = [r for r in re.split(r'([^\x00-\x7e])', part) if r]
        for j, r in enumerate(runs):
            odd = j == len(runs) - 1 and len(r) % 2 and k + 1 < len(parts)
            # An odd run before a pause takes the space that follows it. With none, or before a name, it ends in a
            # half-width letter (latin.HALF) instead of a pad blank.
            if odd and 'pause' in parts[k + 1] and parts[k + 2][:1] == ' ':
                r, parts[k + 2] = r + ' ', parts[k + 2][1:]
                odd = False
            if odd and r[-1] in latin.HALF:
                out.extend([*latin.cells(r[:-1]), r[-1]])
            else:
                out.extend([r] if r > '~' and len(r) == 1 else latin.cells(r))
    return out


def width(line, box=None):
    if box == 'hero':  # the editable default names: one page-0 code, a full cell, per letter (the player edits them)
        return 2 * len(line)
    return sum(NAME if c == '[name]' else 0 if CONTROL.fullmatch(c) else 2 for c in cells(line))


def fill(paragraph, limit):
    lines = []
    for word in paragraph.split(' '):
        if lines and width(lines[-1] + ' ' + word) <= limit:
            lines[-1] += ' ' + word
        else:
            lines.append(word)
    return lines


def wrap(paragraph, limit):
    lines = fill(paragraph, limit)
    if len(lines) > 1 and width(lines[-1]) < TAIL:
        for narrow in range(limit - 2, limit // 2, -2):
            tried = fill(paragraph, narrow)
            if len(tried) > len(lines):
                break
            if width(tried[-1]) >= TAIL:
                return tried
    return lines


def pages(en, box):
    """[[line, ...], ...] as drawn. The page code stays outside the lines."""
    limit = WIDTH[box]
    en = en.replace('[wide]', '')  # wide mode sets bit 11, which pairs.asm reads as a split pair (debug tests only)
    return [[line for part in page.split('[n]') for line in (wrap(part, limit) if box in WRAP else [part])]
            for page in en.split('[page]')]


def rows(box):
    return ROWS.get(box, 1)


def problems(en, box):
    out = []
    laid = pages(en, box)
    for n, page in enumerate(laid, 1):
        if n == len(laid) and len(page) > 1 and page[-1] == '':  # a final newline draws nothing
            page = page[:-1]
        if len(page) > rows(box):
            out.append(f'page {n} has {len(page)} lines, box {box} holds {rows(box)}'
                       + (' (shorten, or add a [page])' if box in ('dialogue', 'portrait') else ''))
        out += [f'over {WIDTH[box]}: {width(line, box)} for {line!r}' for line in page if width(line, box) > WIDTH[box]]
    if (size := sum(len(cells(line)) + 1 for page in laid for line in page)) > MAX_CODES:
        out.append(f'{size} codes in one message, the engine reads {MAX_CODES}')
    return out


def encode(en, box, codes):
    if box == 'hero':
        return text.encode(en)
    out = []
    for p, page in enumerate(pages(en, box)):
        out += [text.ENC['[page]']] if p else []
        for r, line in enumerate(page):
            out += [text.ENC['[n]']] if r else []
            out += [text.ENC[c] if c in text.ENC and (c > '~' or CONTROL.fullmatch(c))
                    else latin.HALF[c] if len(c) == 1 else codes[c] for c in cells(line)]
    return out


def slots():
    """(entry number, slot, row, box) for every slot of every block; box is None for text outside the dialogue pool."""
    for n, _ in extract.blocks():
        rows_ = (x for x in extract.load(extract.SCRIPT / f'e{n:03d}.json') if not x.get('orphan'))
        for i, row in enumerate(rows_):
            yield n, i, row, marker.group(n, i) if marker.printable(row) else None


def plan():
    """(codes, blocks) for insert.patch. A slot without English keeps its original codes."""
    todo = list(slots())
    english = {row['id']: row['en'] for _, _, row, _ in todo}
    shown = [(n, i, row, box, row['en'] or english.get(row.get('same'), '')) for n, i, row, box in todo]
    lines = [''.join(c for c in cells(line) if len(c) == 2) for *_, box, en in shown if box and en
             if box != 'hero' for page in pages(en, box) for line in page]
    codes = latin.dictionary(lines)
    blocks = {}
    for n, i, row, box, en in shown:
        jp = KEYBOARD[i] if n == 411 and i < len(KEYBOARD) else row['jp']
        blocks.setdefault(n, []).append(encode(en, box, codes) if box and en else text.encode(jp))
    return codes, blocks


def capacity():
    """Problems only the whole translation shows: font tiles and block sizes."""
    try:
        codes, blocks = plan()
    except ValueError as e:
        return [str(e)]
    return [f'e{n:03d}: {len(b)} bytes, limit {insert.limit(n)}' for n, m in blocks.items()
            if len(b := insert.pack(m)) > insert.limit(n)]
