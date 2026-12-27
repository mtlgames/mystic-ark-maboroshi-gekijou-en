# Text engine

All addresses are KUSEG (EXE load 0x10000), dump in `rom.sha1`. Code: `tools/datbin.py` (archive, blocks, font),
`tools/text.py` + `tbl/jp.tbl` (codec), `tools/extract.py` (script/), `tools/textscan.py` (coverage),
`tools/msgsheet.py` (render messages).

## Message blocks (verified: EXE lookup at 0x2CBF0; all 120 rebuild byte-exact from script/, `tests/test_script.py`)

| Offset | Size | Field |
|---|---|---|
| 0 | u16 | offset of the table = 4 |
| 2 | u16 | 0xFFFF |
| 4 | u16 x N | message offsets from byte 4 (the game masks bit 15; never set on disc); N = first offset / 2 |
| 4 + offset | u16 codes | message, ends with 0x0000 |

- System text: `DATA.BIN` entry 3, 736 slots (menus, memory card, item names). Read through 0x2CC38 (pointer at `$gp+0x788`).
- Room text: part 5 of each room entry, 119 blocks. With entry 3: 8,823 entries, 1,755 empty, 4,927 distinct.
- Layout quirks: slots may share an offset; a slot may point into the middle of another message (suffix); 9 orphan
  strings have no slot (`eNNN:xOOOO`, `orphan`); blocks are zero-padded to 4 bytes. An insert step may rewrite
  offsets freely but must keep the slot count and order.
- Largest block 13,616 bytes. Offsets are 15-bit, so a block tops out near 32 KiB: English at 2x-2.5x the length gets
  close. Room and system limits and the English renderer are in [marker.md](marker.md).

## Codes and font (verified: draw routine 0x2C630 disassembled, VRAM dumped from a savestate, rows rebuild Japanese)

A printable code is `page * 512 + cell`: the draw routine takes cell = bits 0-8 (col = cell % 21, row = cell / 21,
12x14 px) and page = bits 9-11 (texture page). Pages 0-2 are the three TIMs of `DATA.BIN` entry 8 (VRAM x = 704, 768,
832), plain 4bpp with a 16-colour CLUT (indices 1-5 antialias, 6 body). A page holds 378 cells (18 rows).

- Page 0 (codes 0x000-0x179): ASCII, kana, dakuten kana (0x101-0x133), symbols. 0x40 and 0x60 are blank; 0x20 unused.
- Page 1 (0x200-0x379) and page 2 (0x400-0x4E9): kanji, in order of first use in the development script.
- Codes 0x143-0x1FF have no glyph (row 15 onwards of page 0 is blank, rows past 18 wrap): they draw as a gap. Used
  only in rooms `r00_21`, `r00_28`, `r00_29`, `r00_30` and, twice, entry 71, mid-sentence: looks like stale text from
  an older font. Not proven that those lines are never shown.
- `tbl/jp.tbl` was transcribed from the pixels and checked against sentence context; kanji no message uses are 〓.

| Code | Script token | Meaning | How known |
|---|---|---|---|
| 0x00 | - | end of message | code |
| 0x08 | `[clear]` | clear the text window (24 columns) | code (jump table at 0x10E8C), not seen on screen |
| 0x0B | `[wait]` | wait for a button | code |
| 0x0C | `[name]` | insert the player's name (0x3CC24(0)) | code; meaning from context |
| 0x0D | `[n]` | newline | code, matches screen |
| 0x0E | `[page]` | wait for a button, then clear | code |
| 0x0F | `[wide]` | sets `$gp+0x795`: later glyphs advance two cells and carry bit 11 (page + 4) | code, not seen |
| 0x10-0x18 | `[pause:N]` | pause N = 2^(code & 15) frames (a button can skip) | code |

Interpreter ~0x36F58; printable codes are stored by 0x2CCB4 as `code | wide << 11` into the screen buffer
`*($gp+0x78c) + 4 + 2 * (row * 26 + col)`; the draw adds the colour in bits 12-15. The window is at most 24 columns x
13 rows (`sltiu` 0x18 / 0xD before each glyph). Dialogue starts at column 3 or 7 and row 10.

In script strings, `[$XXXX]` is a code with no character and `[酒$0355]` a second code for a character.

## Text outside the blocks (`tools/textscan.py`: all other DATA.BIN leaves and the EXE; DATA.BIN hits are noise)

| EXE file offset | What | Where it goes |
|---|---|---|
| 0xA2E64 | default player name `ゆうきあきら` (u16) | `script/exe.json` |
| 0xA41F4 | memory card save title (Shift-JIS; the BIOS card manager shows it) | `script/exe.json` |
| 0xAAB4E, 0xAAC28, 0xAAD0E | kana tables (u16) | active keyboard actually reads e411:0000-0023 (marker proof) |

Shorter strings than 6 codes in code or data tables would slip past the scan.

## Not text blocks

Cutscene subtitles (intro, monologues, endings) are pre-drawn images: `docs/re/graphics.md`.
The vertical and outlined text there never goes through this engine.
