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
             'Heedless of everyone\'s worries,\nthe scarecrow-headed ringmaster\ngoes on handing out his flyers...',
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
    '630.1': (WHITE, [((0, 100, 128, 140), 50, 126, TEXT, 14, '15 years later.')]),
}


def mask(size, x, baseline, font, px, text):
    """Coverage 0-255 of one centred line."""
    f = ImageFont.truetype(str(FONTS / font), px)
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).text((x - f.getlength(text) / 2, baseline), text, font=f, fill=255, anchor='ls')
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


def sign(path, clear, ink):
    """A tall shop sign, 中華飯店: the script font turned a quarter, reading downwards."""
    img = original(path)
    clear(img)
    x0, y0 = {'228.0': (199, 1), '236.0': (67, 130)}[path]
    for i, ch in enumerate('RESTAURANT'):
        for y, row in enumerate(bytes.fromhex(latin.ROWS[ch])):
            for x in range(5):
                if row & 16 >> x:
                    img.putpixel((x0 + 8 - y, y0 + i * 6 + x), ink)
    return img


def tan_board(img):
    strip = img.crop((198, 52, 210, 60))
    for y in range(4, 52, 8):
        img.paste(strip, (198, y))


def main():
    gfx.EN.mkdir(parents=True, exist_ok=True)
    images = {path: page(path) for path in PAGES} | {path: label(path) for path in LABELS}
    images['94.1'] = character_select()
    images['408.3'] = logo()
    images['228.0'] = sign('228.0', tan_board, (99, 82, 66))
    images['236.0'] = sign('236.0', lambda img: img.paste((0, 0, 0), (66, 129, 78, 190)), (132, 132, 132))
    for path, img in images.items():
        img.save(gfx.EN / f'{path}_0.png')
    print(len(images), 'images in', gfx.EN.relative_to(datbin.ROOT))


if __name__ == '__main__':
    main()
