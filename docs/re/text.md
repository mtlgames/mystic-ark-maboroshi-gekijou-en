# Text engine

All addresses are KUSEG (EXE load 0x10000), dump in `rom.sha1`. Code: `tools/datbin.py`, viewer `tools/msgsheet.py`.

## Message blocks (verified: EXE lookup at 0x2CBF0 + 120 blocks parse and render as Japanese)

| Offset | Size | Field |
|---|---|---|
| 0 | u16 | offset of the table = 4 |
| 2 | u16 | 0xFFFF |
| 4 | u16 x N | message offsets from byte 4 (the game masks bit 15; never set on disc); N = first offset / 2 |
| 4 + offset | u16 codes | message, ends with 0x0000. Some blocks end with slots pointing at the end (empty) |

- System text: `DATA.BIN` entry 3, 736 slots (menus, memory card, item names). Read through 0x2CC38 (pointer at `$gp+0x788`).
- Room text: part 5 of each room entry. 119 blocks; with entry 3: 8,812 slots, 4,919 distinct messages, 110,322 codes
  in the distinct ones. Many slots are placeholders (`アイテム10`): find the unused ones in phase 4.
- Largest block 13,616 bytes. Offsets are 15-bit, so a block tops out near 32 KiB: English at 2x-2.5x the length gets
  close. Room-buffer limit in RAM: unknown, measure in phase 5.

## Codes (verified: glyph mapping by rendering; control codes from the jump table at 0x10E8C, interpreter ~0x36F58)

Printable code = glyph index. 0x20-0x7E ASCII (full upper and lower case), 0x7F `・`, 0x81.. hiragana, then katakana and
dakuten forms around 0x100, kanji from about 0x200; highest used 0x4E5.

| Code | Meaning | How known |
|---|---|---|
| 0x00 | end of message | code |
| 0x08 | clear the text window (24 columns) | code (jump table), not seen on screen |
| 0x0B | wait for a button | code |
| 0x0C | insert a string from 0x3CC24(0): the player's name | code; the name itself is a guess from context |
| 0x0D | newline | code, matches screen |
| 0x0E | wait for a button, then clear (page break) | code |
| 0x0F | sets the flag at `$gp+0x795`: later glyphs advance two cells and carry bit 11/10 | code, effect not seen |
| 0x10-0x18 | pause 2^(code & 15) frames (a button can skip) | code |

The window is at most 24 columns x 13 rows (`sltiu` 0x18 / 0xD before each glyph). The draw routine (0x2C630) walks a
390-cell screen buffer whose words are `cell | page << 9 | colour << 12`; the converter from 378-per-page codes to that
form is not yet located (needed for phase 5).

## Font (verified by rendering)

`DATA.BIN` entry 8: three 256x256 4bpp TIMs (VRAM x = 768, 832, 896). Cells 12x14, 21 x 18 = 378 per page. Each texel
holds two 2bpp anti-aliased layers (bits 0-1, bits 2-3). `page = code // 378`, TIM = `page % 3`, layer = `page // 3`.
Fixed width, slanted. English needs a narrower advance (VWF or half-width): phase 5.

Also in the EXE: 0x2CC64 expands an 8-bit string (`0xFF xx` = 0x1xx) to u16. No caller found; not used by the plan.

## Not text blocks

Cutscene subtitles (intro, monologues, endings) are pre-drawn images: `docs/re/graphics.md`.
The vertical and outlined text there never goes through this engine.
