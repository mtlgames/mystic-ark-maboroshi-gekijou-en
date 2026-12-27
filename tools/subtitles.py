"""Turn the vertical cutscene subtitles into horizontal ones (docs/re/graphics.md): each sprite shows a full-width band
of the redrawn texture (gen_gfx.py) at the bottom of the screen instead of a tall column at the right edge."""
import struct

X, W = 32, 255
MONOLOGUE_H, MONOLOGUE_Y = 48, 158  # that scene is letterboxed: nothing shows below line 209
TALK_H, TALK_Y = 42, 180

# Event-script command 0x90 of the town talk: (entry, offset in leaf 2) -> old x y u v w h, band of the new texture.
TALK = {
    (401, 0x3b4): ((272, 16, 200, 0, 32, 240), 0),
    (393, 0x474): ((272, 16, 160, 0, 48, 240), 1),
    (393, 0x454): ((272, 16, 128, 0, 32, 240), 2),
    (385, 0x3c8): ((272, 16, 80, 0, 48, 240), 3),
    (385, 0x3a8): ((272, 16, 48, 0, 32, 240), 4),
    (385, 0x388): ((272, 16, 0, 0, 48, 240), 5),
}
# The magician's monologue is drawn by the EXE: RAM address -> (old instruction, new one). Line n shows column
# (n mod 5) * 48; the last patch stores that number as v instead of u.
MONOLOGUE = {
    0x8004CCF4: (0x240200FA, 0x24020000 | X),
    0x8004CCFC: (0x2402001E, 0x24020000 | MONOLOGUE_Y),
    0x8004CD04: (0x24020010, 0x24020000),
    0x8004CD0C: (0x24020030, 0x24020000 | W),
    0x8004CD14: (0x240200EF, 0x24020000 | MONOLOGUE_H),
    0x8004D100: (0xA0A2000C, 0xA0A2000D),
}


def rooms(payload):
    """Patch the room entries in place; payload(n) returns the entry's bytearray."""
    for (n, at), (old, band) in TALK.items():
        room = payload(n)
        pos = struct.unpack_from('<I', room, 16 + 4 * 2)[0] + at + 12
        if struct.unpack_from('<6h', room, pos) != old:
            raise ValueError(f'{n}.2 {at:#x}: not the subtitle record')
        struct.pack_into('<6h', room, pos, X, TALK_Y, 0, band * TALK_H, W, TALK_H)


def exe(raw):
    for ram, (old, new) in MONOLOGUE.items():
        pos = ram - 0x8000F800
        if struct.unpack_from('<I', raw, pos)[0] != old:
            raise ValueError(f'{ram:#x}: not the monologue code')
        struct.pack_into('<I', raw, pos, new)
