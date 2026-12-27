"""Phase 5. Build and cold-boot a disc with a local slot ID in every printable message."""
import argparse
import hashlib
import re
import struct
import subprocess
import sys
from functools import lru_cache

import build
import datbin
import extract
import insert
import latin
import text

QA = datbin.ROOT / 'work/qa/marker'
WORK = datbin.ROOT / 'work/marker'
OUT = build.OUT.with_name('mystic-ark_marker.bin')
NAME = 'EXE01'
TITLE = '［０２］Ｍｙｓｔｉｃ　Ａｒｋ！！'.encode('cp932')
FOX = ' The quick brown fox jumps over a lazy dog.'
ASCII = ''.join(map(chr, range(32, 127)))
TORTURE = '[001]  ' + ASCII[:35] + '\n' + ASCII[35:77] + '\n' + ASCII[77:] + '  End of alphabet.'
WIDTH = dict(dialogue=42, choice=34, portrait=34, menu=16, trust=6, detail=42, ark=34,
             card=14, cardtext=30, cardhead=14, suffix=24, save=42, slot=20,
             confirm=12, hero=12, use=32, question=20, quote=2, answer=14, prompt=16,
             player=12, item=16)
GRID = ['ABCDEFGHIJ', 'KLMNOPQRST', 'UVWXYZ    ', 'abcdefghij', 'klmnopqrst',
        'uvwxyz    ', '0123456789', ".,!?'()-+:"] * 2


@lru_cache(None)
def variants(n):
    words = [v for v, in struct.iter_unpack('<I', datbin.parts(datbin.entry(n))[2])]
    groups = {}
    portrait = False
    for j, word in enumerate(words[:-1]):
        if word in (0x35000000, 0x36000000, 0x46000000):
            portrait = False
        if 0x45000000 <= word <= 0x45000007:
            portrait = True
        if word >> 24 == 0x37:
            if words[j + 1] >> 24 == 0x38:
                groups[word & 4095] = 'choice'
            elif portrait:
                groups.setdefault(word & 4095, 'portrait')
    return groups


def group(n, i):
    if n == 411:
        return {32: 'question', 33: 'quote', 34: 'quote', 36: 'prompt',
                37: 'answer', 38: 'answer'}.get(i)
    if n != 3:
        return variants(n).get(i, 'dialogue')
    if i in (7, 552):
        return 'trust'
    if i in (8, 9, 10, 15, 553):
        return 'use'
    if i in (25, 26, 119, 120):
        return 'confirm'
    if i == 16:
        return 'slot'
    if 16 < i < 48:
        return 'save'
    if 80 <= i < 88:
        return 'card'
    if 96 <= i < 99:
        return 'hero'
    if i in (114, 115, 116, 117, 118, 121):
        return 'suffix'
    if 112 <= i < 192:
        return 'dialogue'
    if 192 <= i < 224:
        return 'cardhead'
    if 224 <= i < 272:
        return 'cardtext'
    if i >= 720:
        return 'ark'
    if i >= 563:
        return 'detail'
    if 384 <= i <= 543 or i in (561, 562):
        return 'item'
    return 'menu'


def printable(row):
    return bool(re.sub(r'\[(?:page|n|clear|wait|wide|pause:\d+)\]', '', row['jp']).strip()
                and 'AAAA' not in row['jp'])


def markers(n, entries):
    active = [i for i, row in enumerate(entries) if printable(row) and group(n, i)]
    # One terminator per marker plus a shared empty. Leave room for alignment.
    max_cells = (insert.limit(n) // 2 - len(entries) - 4) // max(1, len(active)) - 1
    out = {}
    for i in active:
        width = WIDTH[group(n, i)]
        if n != 3:
            width = min(width, 2 * max_cells)
        elif i >= 563 and i not in (563, 720):
            width = min(width, 22)
        line = (f'[{i:03d}]' + FOX)[:width-1] + 'M' if width > 5 else str(i)
        if n == 411 and i == 32:
            line += '\n' + line
        if n == 97:
            if i == 1:
                line = TORTURE
            if i == 2:
                line = '\n'.join([line] * 3)
            if i == 3:
                line = '\f'.join(['\n'.join([line] * 3)] * 3)
            if i in (4, 9):
                line = '\n'.join([line[:33] + 'M'] * 3)
            if i == 5:
                line = '[005] ' + NAME + ' has entered the theatre!'
            if 10 <= i <= 69:
                line += '\n' + line   # stress the live room at >2x its original block
        if n == 3 and i == 9:
            line = line[:8] + '  ' + line[10:]
        if n == 3 and i in (563, 720):
            line = '\n'.join([line] * 3)
        out[i] = line
    return [out.get(i, '') for i in range(len(entries))]


def encode(message, codes):
    result = []
    for p, page in enumerate(message.split('\f')):
        if p:
            result.append(14)
        for r, line in enumerate(page.split('\n')):
            if r:
                result.append(13)
            result.extend(codes[pair] for pair in latin.cells(line))
    if len(result) > 255:
        raise ValueError('8-bit message offset exhausted')
    return result


def plan():
    rows = {n: [x for x in extract.load(extract.SCRIPT / f'e{n:03d}.json') if not x.get('orphan')]
            for n, _ in extract.blocks()}
    labels = {n: markers(n, entries) for n, entries in rows.items()}
    lines = [line for block in labels.values() for label in block for line in label.splitlines()]
    codes = latin.dictionary(lines + [' has entered the theatre!'], stress=True)
    blocks = {n: [encode(label, codes) for label in block] for n, block in labels.items()}
    blocks[97][5] = encode('[005] ', codes) + [12] + encode(' has entered the theatre!', codes)
    for n, block in blocks.items():
        for i, label in enumerate(labels[n]):
            if not label:
                if n == 411 and i < 16:
                    block[i] = [ord(c) if c != ' ' else 64 for c in GRID[i]]
                else:
                    block[i] = text.encode(rows[n][i]['jp'])
    return rows, labels, codes, blocks


def make():
    rows, labels, codes, blocks = plan()
    for n, messages in blocks.items():
        size = len(insert.pack(messages))
        if size > insert.limit(n):
            raise ValueError(f'{n}: {size} > {insert.limit(n)}')
    print(len(codes), 'pairs,', sum(bool(m) for b in labels.values() for m in b),
          'markers, system bytes', len(insert.pack(blocks[3])), flush=True)
    build.build(WORK, OUT, lambda tree: insert.patch(tree, blocks, codes, NAME, TITLE))
    verify_disc(blocks)
    return rows, labels


def verify_disc(blocks):
    """Read back the raw Mode 2 Form 1 sectors, then follow every table from the disc."""
    raw = OUT.read_bytes()
    for name in ('SLPM_861.47', 'DATA.BIN'):
        want = (WORK / 'tree' / name).read_bytes()
        start = raw.index(want[:2048])
        if start % 2352 != 24:
            raise ValueError(f'{name} not at a sector payload')
        data = b''.join(raw[start+i*2352:start+i*2352+2048] for i in range(len(want)//2048))
        if data != want:
            raise ValueError(f'{name} readback mismatch')
    count, = struct.unpack_from('<I', data)
    for n, expected in blocks.items():
        at, = struct.unpack_from('<I', data, 16 + n*4)
        size, = struct.unpack_from('<I', data, 16 + (count+n)*4)
        entry = data[at:at+size]
        block = entry if n == 3 else datbin.parts(entry)[5]
        if datbin.messages(block) != expected:
            raise ValueError(f'e{n:03d} slot mismatch')
        if n == 97 and len(block) < 2 * len(datbin.parts(datbin.entry(n))[5]):
            raise ValueError('room stress below 2x')
    print('Disc readback OK:', len(blocks), 'blocks', flush=True)


def skill(*args):
    subprocess.run([sys.executable, '-X', 'utf8', 'tools/skill.py', *args], check=True)


def tour():
    def run(name, scene, frames, *args):
        out = QA / name
        if out.is_dir():
            for shot in out.glob('*.png'):
                shot.unlink()
        measure = ['--script', 'tools/debug/measure.lua', '--var', f"TEST='{name}'"]
        skill('emu.py', OUT.with_suffix('.cue'), '--out', out, '--frames', str(frames), '--smoke',
              '--debugger', '--script', 'tools/debug/warp.lua', '--var', f"SCENE='{scene}'", *measure, *args)

    run('events', 'r01_00', 10000)
    run('entry', 's_intro', 7480, '--shots', '7200,7370,7420')
    run('fields', 'm_r02_00', 9700, '--shots', '8200,9000')
    run('cards', 'm_r02_00', 9400, '--shots', '9200')
    run('save', 'r02_00', 10100, '--script', 'tools/debug/save.lua', '--shots', '8900')
    card = QA / 'save/memcard1.mcd'
    if card.read_bytes()[8196:8230] != TITLE + bytes(2):
        raise ValueError('Missing 16-character BIOS title in game-written card')
    run('load', 's_continue', 6500, '--sav', card)
    skill('sheet.py', QA / 'events/slot1.png', '--crop', '10,160,300,64',
          '--zoom', '3', '--out', QA / 'alphabet.png')


def proof_digest():
    """A repeated phase check can reuse a complete tour of this exact disc and these debug scripts."""
    digest = hashlib.sha256()
    files = [OUT, OUT.with_suffix('.cue'), datbin.ROOT / 'tools/marker.py']
    files.extend(sorted((datbin.ROOT / 'tools/debug').glob('*.lua')))
    files.extend([QA / 'save/memcard1.mcd', QA / 'alphabet.png'])
    for scene in ('events', 'entry', 'fields', 'cards', 'save', 'load'):
        files.append(QA / scene / 'log.txt')
        files.extend(sorted((QA / scene).glob('*.png')))
    for path in files:
        if not path.is_file():
            return None
        digest.update(path.relative_to(datbin.ROOT).as_posix().encode())
        with path.open('rb') as f:
            digest.update(hashlib.file_digest(f, 'sha256').digest())
    return digest.hexdigest()


def gate(rows, labels):
    """boxes.py takes the visible strings. Keep the raw JP overruns alongside them for review."""
    sheet = datbin.ROOT / 'docs/boxes.tsv'
    width = {fields[0]: int(fields[2]) for line in sheet.read_text(encoding='utf-8').splitlines()
             if line and not line.startswith('#') for fields in [line.split('\t')]}
    if width != WIDTH:
        raise ValueError('marker and docs/boxes.tsv differ')
    report = []
    used = set()
    with (QA / 'text.tsv').open('w', encoding='utf-8', newline='\n') as f:
        def add(key, box, jp, en):
            used.add(box)
            if box in ('dialogue', 'portrait', 'choice'):
                # 36FDC discards characters beyond column 23, with no wrap. Keep the
                # narrow case for choices used with and without a portrait.
                cols = WIDTH[box] // 2
                if any(len(line) > cols for line in jp.splitlines()):
                    report.append(key + '\t' + box + '\t' + jp.replace('\n', r'\n'))
                    jp = '\n'.join(line[:cols] for line in jp.split('\n'))
            print(key, box, jp.replace('\n', r'\n'), en.replace('\f', '\n').replace('\n', r'\n'),
                  sep='\t', file=f)

        for n, entries in rows.items():
            for i, row in enumerate(entries):
                box = group(n, i)
                if not box or not printable(row):
                    continue
                label = labels[n][i]
                if not label.startswith(str(i) if box == 'quote' else f'[{i:03d}]'):
                    raise ValueError('unmarked: ' + row['id'])
                jp = re.sub(r'\[[^\]]*\$[0-9A-Fa-f]{4}\]', '？', row['jp'])
                jp = re.sub(r'\[(?:page|n|clear)\]', '\n', jp).replace('[name]', 'Ｗ' * 8)
                jp = re.sub(r'\[(?:wait|pause:\d+|wide)\]', '', jp)
                add(row['id'], box, jp, label)
        player, _ = extract.load(extract.SCRIPT / 'exe.json')
        add(player['id'], 'player', player['jp'], ''.join(chr(ord(c) + 0xfee0) for c in NAME))
    if used != set(WIDTH):
        raise ValueError(f'box coverage mismatch: {used ^ set(WIDTH)}')
    (QA / 'jp-over.tsv').write_text('\n'.join(report) + '\n', encoding='utf-8')
    print(len(report), 'JP rows exceed the visible or reserved columns (see jp-over.tsv)', flush=True)
    skill('boxes.py', QA / 'text.tsv', sheet)


def check_pixels(labels):
    """Every ink pixel in the proof lines must occur in the expected position on the game frame."""
    from PIL import Image

    def match(path, x, y, line, exact=False):
        with Image.open(QA / (path + '.png')) as im:
            px = im.convert('RGB').load()
            for i, pair in enumerate(latin.cells(line)):
                for dy, row in enumerate(latin.pixels(pair)):
                    for dx, ink in enumerate(row):
                        if ink or exact:
                            pos = (int(12*(x+i))+dx, 10+16*y+dy)
                            if (px[pos] == (57, 57, 32)) != bool(ink):
                                raise ValueError(f'{path} {pos}: expected {pair!r}, got {px[pos]}')

    for shot, i, x in [('slot1', 1, 3), ('slot2', 2, 3), ('page1', 3, 3), ('page2', 3, 3),
                       ('slot3', 3, 3), ('slot4', 4, 7), ('slot9', 9, 7)]:
        for row, line in enumerate(labels[97][i].splitlines()[:3]):
            match('events/' + shot, x, row+10, line, exact=i == 1)
    match('events/slot5', 3, 10, '[005] ')
    match('events/slot5', 6 + len(NAME) / 2, 10,' has entered the theatre!')  # name letters are half a cell
    for path, n, i, x, y in [
        ('entry/f007370', 411, 33, 3, 6), ('entry/f007370', 411, 34, 10, 6),
        ('entry/f007370', 411, 36, 5, 7), ('entry/f007370', 411, 37, 6, 9),
        ('entry/f007420', 411, 32, 3, 6), ('entry/f007200', 3, 96, 4, 2),
        ('fields/f008200', 3, 544, 18, 1), ('fields/f009000', 3, 387, 18, 1),
        ('fields/f009000', 3, 563, 3, 10), ('fields/list', 3, 80, 18, 3),
        ('fields/list', 3, 7, 19, 4), ('fields/ark', 3, 720, 7, 10),
        ('fields/combine', 3, 115, 11, 10), ('fields/combine', 3, 9, 3, 11),
        ('cards/f009200', 3, 210, 16, 1), ('cards/f009200', 3, 233, 9, 5),
        ('save/f008900', 3, 25, 8, 11), ('load/final', 3, 16, 7, 3),
        ('load/final', 3, 34, 3, 10),
    ]:
        for row, line in enumerate(labels[n][i].splitlines()):
            match(path, x, y+row, line)
    print('Marker ink OK including printable ASCII, pages, name, portrait, choices, menus and saves.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['build', 'check'])
    ap.add_argument('--fresh', action='store_true', help='repeat even a matching cold-boot tour')
    args = ap.parse_args()
    rows, labels = make()
    if args.action == 'check':
        stamp = QA / 'passed.sha256'
        previous = stamp.read_text(encoding='ascii').strip() if stamp.is_file() else ''
        if args.fresh or not previous or previous != proof_digest():
            tour()
        else:
            print('Rechecking matching cold-boot proofs.')
        check_pixels(labels)
        gate(rows, labels)
        stamp.write_text(proof_digest() + '\n', encoding='ascii')
