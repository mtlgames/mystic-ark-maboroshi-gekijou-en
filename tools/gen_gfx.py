"""Draw the English text images (docs/re/graphics.md): writes gfx/en/*.png, which tools/gfx.py re-imports.

    python -X utf8 tools/gen_gfx.py

Colours come from each TIM's own palette. A ROW is (y0, y1, lines): the band of the texture one sprite shows, so text
must stay inside it (checked). tools/subtitles.py holds the sprite rectangles of the pages that were vertical.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import datbin
import gfx
import latin
from subtitles import MONOLOGUE_H, TALK_H

FONTS = datbin.ROOT / 'fonts'
TEXT, TITLE = 'Caudex-Bold.ttf', 'Fondamento-Regular.ttf'

# Ink ramp from solid to faint edge, then halo rings from the letter outwards.
WHITE = ((255, 255, 255), (206, 206, 222), (165, 165, 189)), ((82, 74, 107), (8, 8, 8))
PLAIN = WHITE[0], ((8, 8, 8), (8, 8, 8))
GOLD = ((255, 247, 214), (206, 198, 156), (156, 148, 107)), ((66, 49, 0), (41, 24, 0))
CREAM = ((214, 214, 198), (181, 181, 132), (148, 148, 99)), ((16, 16, 16), (16, 16, 16))
FLYER = ((222, 222, 214), (206, 206, 173), (156, 148, 123)), ((16, 16, 16), (16, 16, 16))
BLUE = ((255, 255, 255), (173, 222, 239), (123, 173, 222)), ((49, 115, 148), (0, 41, 74))


def rows(height, *texts):
    return [(i * height, (i + 1) * height, t.split('\n') if t else []) for i, t in enumerate(texts)]


ENDING = rows(64,
              'The townspeople won back their days\nof enjoying music and fine meals,\nfilms and stories.',
              'And many of them still fretted\nthat they could find\nno pleasure in anything,',
              'or were greedy\nfor their pleasures.',
              'Years later, the children who enjoyed\nMr. Fingertips\'s show\nmust have grown up, too.')
INTRO = rows(64,
             'A quiet change came over a small\nport town nearing its hundredth year.',
             'So quiet, no one knew when it began.\nSo slight, no one could tell\nthat anything had happened.',
             'At that same time, a traveling show\ncame to town. And with it...',
             '...a mystery man who calls himself\nthe ringmaster:\nMr. Silver Fingertips.')
FLIER = rows(48,
             'The children who got the show\'s flyers\nfidgeted all day long, their minds\nmiles away from their lessons.',
             'By the time every last child in town\nhad one of those flyers, there was still\nno sign of a theatre going up.',
             'Heedless of everyone\'s worries,\nthe scarecrow-headed ringmaster\nwent on handing out his flyers...',
             'All on his own, he went about\ntelling everyone the show was coming.')
TALK = rows(TALK_H,
            '"It\'s Founding Festival season already!"',
            '"Look, look! Someone gave me\nthis flyer outside!"',
            '"I\'m home!"',
            '"Mama, I\'m home!"',
            '"Oh? What\'s this...?"',
            '"Honestly, what a mess you\'ve made!\nWhatever am I to do with you?"')
MONOLOGUE_1 = rows(MONOLOGUE_H,
                   '"You\'re worried, aren\'t you?"',
                   '"Tomorrow is the town\'s hundredth\nanniversary festival, and yet',
                   'no one shows their face.\nIt might as well be a ghost town."',
                   '"But a dull play whose cast\nhasn\'t changed in years,',
                   'and a haunted house played by\na baker with nothing but his size..."')
MONOLOGUE_2 = rows(MONOLOGUE_H,
                   '"There\'s no way\nyou children want that."',
                   '"But never fear."',
                   '"Now that I have come to this town,\nI won\'t let you spend\nanother dull holiday."',
                   '"Come! You are all invited\nto a night of magic!"')

# path: (palette, font, size, line step, rows)
PAGES = {
    '296.3': (WHITE, TEXT, 14, 16, ENDING),
    '298.3': (WHITE, TEXT, 14, 16, ENDING),
    '622.3': (GOLD, TEXT, 14, 16, ENDING),
    '366.4': (CREAM, TEXT, 14, 16, INTRO),
    '370.3': (FLYER, TEXT, 14, 15, FLIER),
    '627.3': (FLYER, TEXT, 14, 15, FLIER),
    '372.4': (PLAIN, TEXT, 14, 15, MONOLOGUE_1),
    '372.5': (WHITE, TEXT, 14, 15, MONOLOGUE_2),
    '374.5': (WHITE, TEXT, 14, 15, MONOLOGUE_2),
    '384.3': (GOLD, TEXT, 14, 16, TALK),
    '400.3': (GOLD, TEXT, 14, 16, TALK),
}
# path: (palette, [(cleared rect, centre x, baseline y, font, size, text)])
LABELS = {
    '96.3': (BLUE, [((0, 0, 256, 60), 128, 13, TITLE, 16, 'Act 1'), (None, 128, 44, TITLE, 26, 'Fairyland')]),
    '160.3': (BLUE, [((0, 0, 256, 60), 128, 13, TITLE, 16, 'Act 2'),
                     (None, 128, 44, TITLE, 16, "Dr. Monstrorum's Eerie Laboratory")]),
    '232.3': (BLUE, [((0, 0, 256, 60), 128, 13, TITLE, 16, 'Act 3'),
                     (None, 128, 44, TITLE, 17, 'The Mysterious Dancer of Cathay')]),
    '288.3': (BLUE, [((0, 0, 256, 60), 128, 13, TITLE, 16, 'Act 4'),
                     (None, 128, 44, TITLE, 26, 'The Phantom Theatre')]),
    '102.3': (BLUE, [((0, 0, 256, 24), 128, 18, TITLE, 21, 'Fairyland')]),
    '230.3': (BLUE, [((0, 0, 128, 24), 64, 18, TITLE, 21, 'Cathay')]),
    # the game centres columns 3-61 of this page on the screen: one line would be too wide
    '630.1': (WHITE, [((0, 100, 128, 140), 32, 117, TEXT, 14, '15 years'), (None, 32, 133, TEXT, 14, 'later.')]),
}


def mask(size, x, baseline, font, px, text, gap=0):
    """Coverage 0-255 of one centred line; gap widens each space (the halo closes a 3 px one)."""
    f = ImageFont.truetype(str(FONTS / font), px)
    m = Image.new('L', size, 0)
    words = text.split(' ') if gap else [text]
    space = f.getlength(' ') + gap
    at = x - (sum(map(f.getlength, words)) + space * (len(words) - 1)) / 2
    for word in words:
        ImageDraw.Draw(m).text((at, baseline), word, font=f, fill=255, anchor='ls')
        at += f.getlength(word) + space
    return m


def paint(img, m, colours, black=(0, 0, 0)):
    """Quantise the coverage to the ink ramp, then put the halo rings on the empty pixels round it."""
    ink, halo = colours
    solid = m.point(lambda v: 255 if v >= 60 else 0)
    out, src, body = img.load(), m.load(), solid.load()
    grown = [solid.filter(ImageFilter.MaxFilter(2 * k + 1)).load() for k in range(1, len(halo) + 1)]
    for y in range(img.height):
        for x in range(img.width):
            if body[x, y]:
                v = src[x, y]
                out[x, y] = ink[0 if v >= 170 else 1 if v >= 110 else 2]
            elif out[x, y] == black:
                for ring, colour in zip(grown, halo):
                    if ring[x, y]:
                        out[x, y] = colour
                        break


def fits(name, m, box):
    got = m.point(lambda v: 255 if v >= 60 else 0).getbbox()
    if got and not (box[0] <= got[0] and box[1] <= got[1] and got[2] <= box[2] and got[3] <= box[3]):
        raise SystemExit(f'{name}: ink {got} outside {box}')


def original(path):
    p = tuple(map(int, path.split('.')))
    b, _, t = gfx.tim(p, 0)
    return gfx.image(b, t)


def page(path):
    colours, font, px, step, bands = PAGES[path]
    img = Image.new('RGB', original(path).size)
    for y0, y1, lines in bands:
        first = (y0 + y1 - step * len(lines)) // 2 + round(px * 0.78)
        for i, line in enumerate(lines):
            m = mask(img.size, 127, first + i * step, font, px, line, gap=1)
            if (m.getbbox() or (1, 0, 0))[0] < 2:  # a full-width line has no room for wider spaces
                m = mask(img.size, 127, first + i * step, font, px, line)
            fits(f'{path} {line!r}', m, (1, y0 + 1, 254, y1 - 1))
            paint(img, m, colours)
    return img


def label(path):
    colours, items = LABELS[path]
    img = original(path)
    for rect, x, baseline, font, px, text in items:
        if rect:
            img.paste((0, 0, 0), rect)
            box = rect
        m = mask(img.size, x, baseline, font, px, text)
        fits(f'{path} {text!r}', m, (box[0] + 1, box[1], box[2] - 1, box[3]))
        paint(img, m, colours)
    return img


def character_select():
    img = original('94.1')
    img.paste((0, 0, 0), (64, 230, 192, 256))
    m = mask(img.size, 128, 250, TITLE, 17, 'Character Select')
    fits('94.1', m, (66, 231, 190, 256))
    paint(img, m, (((74, 41, 16), (66, 24, 8), (57, 16, 8)), ((41, 0, 0),)))
    return img


def logo():
    """The subtitle over the logo, drawn in the game with palette row 1 (red): row 0 colours name the indices.
    The small kana reading under the logo goes."""
    img = original('408.3')
    img.paste((0, 0, 0), (0, 104, 160, 115))
    img.paste((0, 0, 0), (40, 128, 160, 151))
    m = mask(img.size, 100, 144, TITLE, 15, 'Phantom Theatre')
    fits('408.3', m, (46, 130, 154, 150))
    paint(img, m, (((1, 1, 1), (2, 2, 2), (115, 107, 82)), ((0, 8, 41), (0, 8, 41))))
    fill = [(198, 173, 107)] * 5 + [(0, 132, 99)] * 3 + [(0, 107, 90)] * 3 + [(0, 99, 90)] * 9
    px = img.load()
    for y in range(130, 150):
        for x in range(46, 154):
            if px[x, y] == (1, 1, 1):
                px[x, y] = fill[y - 131]
            elif px[x, y] == (2, 2, 2):
                px[x, y] = (173, 156, 107)
    return img


# 4 x 5 capitals for signs the script font does not fit; one hex digit a row, bit 3 at left.
TINY = {'A': '69f99', 'C': '78887', 'D': 'e999e', 'E': 'f8e8f', 'I': 'e444e', 'K': '9aca9', 'L': '8888f', 'N': '9dfb9',
        'O': '69996', 'R': 'e9ea9', 'S': '7861e', 'T': 'e4444', 'U': '99996', ' ': '00000'}


def restaurant(x, y):
    return (x, y, x + 14, y + 60), 8, 15, ['RESTAURANT'], 90


def palace(x, y):
    return (x, y, x + 26, y + 58), 9, 3, ['PALACE', 'OF GLORY'], 90


VIRTUE = (196, 192, 252, 206), 4, 10, ['VIRTUE'], 0
SHOP = [((130, 66, 139, 124), 10, 15, ['WELCOME'], 90), ((162, 66, 171, 122), 10, 14, ['FAIR DEAL'], 90)]
TRADE = [((193, 135, 255, 153), 9, 2, ['PROSPERITY'], 0, 2),
         ((118, 8, 125, 27), 7, 2, ['TEA'], 90, 'tiny')]  # label of a tin, three glyphs too small to read
# Cathay's signs, in palette indices: each part of these textures is shown with its own sub-palette, so an RGB redraw
# would pick wrong ones. path: [(rect, ground, ink, lines, degrees clockwise[, height factor or 'tiny'[, indices the
# ground replaces, default all]])]
SIGNS = {
    '228.0': [restaurant(197, 1)],                                                # 中華飯店
    '230.0': SHOP, '232.0': SHOP,                                                 # 千客万来, 故乃木何乃 (no meaning)
    '230.1': TRADE, '232.1': TRADE,                                               # 商売繁盛
    '234.0': [((129, 1, 143, 63), 6, 1, ['NO CLOUDS', 'NO RAIN'], 90, 'tiny'),    # 天上無雲不下雨
              # Six glyphs, only 不 is readable. The wall shows the strip turned, its right end up, whole or cut at x 223.
              ((223, 177, 254, 189), 4, 13, ['FRESH'], 180), ((192, 177, 223, 189), 4, 13, ['GOODS'], 180)],
    '236.0': [restaurant(65, 129), ((135, 137, 154, 153), 1, 12, ['LUCK'], 0, 'tiny', (2, 12))],  # 福 in a diamond
    '238.0': [restaurant(1, 129), ((66, 129, 77, 191), 1, 4, ['HOUSE MENU'], 90)],               # faded: 天 .. 乱 ..
    '242.0': [palace(67, 195), VIRTUE],                                           # 大榮宮殿, 徳
    '244.0': [palace(67, 195), VIRTUE, ((6, 134, 58, 148), 4, 13, ['PALACE'], 0),  # three seal-script glyphs
              ((133, 129, 155, 191), 11, 15, ['HOPE FOR', 'THE WORLD'], 90)],     # 志普世天希
    '246.0': [palace(195, 131)],
}


def strokes(text, tiny):
    """(x, y) of every ink pixel of a line, and its size."""
    w, h = (4, 5) if tiny else (5, 8)
    rows = {c: [int(r, 16) for r in TINY[c]] if tiny else bytes.fromhex(latin.ROWS[c]) for c in text}
    return {(i * (w + 1) + x, y) for i, c in enumerate(text) for y, row in enumerate(rows[c]) for x in range(w)
            if row >> (w - 1 - x) & 1}, len(text) * (w + 1) - 1, h


def signs(path):
    p = tuple(map(int, path.split('.')))
    b, _, t = gfx.tim(p, 0)
    w, h, idx = gfx.indices(b, t)
    img = Image.new('P', (w, h))
    img.putpalette([v for c in gfx.palette(b, t)[:16] for v in gfx.rgb(c)])
    img.putdata(idx)
    for (x0, y0, x1, y1), ground, ink, lines, turn, *more in SIGNS[path]:
        size = more[0] if more else 1
        cleared = more[1] if len(more) > 1 else range(16)
        tall = 1 if size == 'tiny' else size
        for y in range(y0, y1):
            for x in range(x0, x1):
                if img.getpixel((x, y)) in cleared:
                    img.putpixel((x, y), ground)
        long, wide = (y1 - y0, x1 - x0) if turn == 90 else (x1 - x0, y1 - y0)
        sets = [strokes(line, size == 'tiny') for line in lines]
        total = sum(n * tall for *_, n in sets) + 3 * (len(sets) - 1)
        top = (wide - total) // 2
        for dots, length, n in sets:
            if length > long or total > wide:
                raise SystemExit(f'{path} {lines}: {length} x {total} px, room {long} x {wide}')
            left = (long - length) // 2
            for u, v in ((left + x, top + y * tall + k) for x, y in dots for k in range(tall)):
                img.putpixel({0: (x0 + u, y0 + v), 90: (x1 - 1 - v, y0 + u), 180: (x1 - 1 - u, y1 - 1 - v)}[turn], ink)
            top += n * tall + 3
    return img


def main(out=gfx.EN):
    out.mkdir(parents=True, exist_ok=True)
    images = {path: page(path) for path in PAGES} | {path: label(path) for path in LABELS}
    images['94.1'] = character_select()
    images['408.3'] = logo()
    images |= {path: signs(path) for path in SIGNS}
    for path, img in images.items():
        img.save(out / f'{path}_0.png')
    print(len(images), 'images in', out)


if __name__ == '__main__':
    main()
