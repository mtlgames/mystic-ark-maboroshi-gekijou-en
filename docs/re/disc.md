# Disc and DATA.BIN

Disc: one Mode 2 track. Files: `SYSTEM.CNF`, `SLPM_861.47` (PS-X EXE; header: entry 0x000889BC, load address 0x00010000, text
size 0xAC800, so addresses are KUSEG, without the usual 0x80000000), `DATA.BIN` (56,434,688 bytes), `DUMMY.DAT` (padding by its name: guess).

## DATA.BIN archive (verified: every rule below checked over all 635 entries)

| Offset | Size | Field |
|---|---|---|
| 0x00 | u32 | entry count, 635 |
| 0x04 | 4 | `flkA` |
| 0x08 | 8 | zero |
| 0x10 | u32 x 635 | byte offset of each entry from the archive start, ascending, 0x800-aligned |
| 0x9FC | u32 x 635 | exact byte size of each entry |

Entries are padded with zeros to the next 0x800; no other gaps. 39 entries are nested `flkA` archives (count, then
`flkA` at +4; first one seen at 602). Nested layout: guess, same tables.

A second sub-archive form (room entries and more): u32 count, 12 zero bytes, u32 offsets from the sub-archive start;
a part ends where the next begins (verified: `tools/datbin.py` reads all 119 room message parts through it). The `flkA`
nested form is u32 count, `flkA`, 8 zero, offsets, then sizes (verified on the font and room files).

Text is not Shift-JIS: `text.md`. Entry 0 is 256 KiB of zeros. No compression met so far (images, font and text are
raw); model and animation parts were not examined.

## Identity build (verified: `tests/test_identity.py`)

`tools/build.py`: dumpsxiso into `work/build/`, then mkpsxiso 2.30 from the unchanged layout XML gives a `.bin`
byte-identical to the dump (116,551,008 bytes). No hand-fixing of the XML needed. Patches go between the two steps.

## Free space

- Disc: `DATA.BIN` can grow, since it has its own offset and size tables and the disc is rebuilt by mkpsxiso (guess
  until phase 3: whether the game finds files by name, and any fixed LBA, is untested). `DUMMY.DAT` (43,986,944 bytes)
  follows it and can give up room (guess: it is padding by name; its bytes are not all zero).
- EXE (0x10000-0xBC800): zero runs at 0xB4C01 (4,203 bytes), 0xBC385 (1,147), 0xBB150 (1,061), 0xB5EAC (656).
  Candidates only: not trap-filled or toured. A PS-X EXE can also be extended, if RAM above 0xBC800 is free (unknown).
- Room and system buffers: [marker.md](marker.md). DATA.BIN repacking verified on the marker disc.

## Prior work

No earlier English (or other) patch of the PS1 game turned up in a web search on 2026-12-27. Search results were for the
SNES Mystic Ark, a different game.

## Getting into the game (cold boot, `emu.py` route)

`4000 -;6 start;200 -;6 start;200 -;6 left;40 -;6 circle` = GAME START, a theatre scene (frame ~12000 is safe to
savestate). From there `30 up;10 -;6 circle;200 -;6 circle;200 -;30 left;10 -;6 circle` reaches name entry; `start`,
then `circle` twice, starts the intro. Mashing circle from there reaches the magician's tutorial room with typed
dialogue by roughly 10,000 frames later.

## Debug leads (not proven)

- The EXE holds task names of leftover debug tools: `WINROOMSEL`, `DBDISPROOMEVENT`, `DBDISPSCRIPT`, `DBDISPPARM`,
  `OBJ-VIEW`, `WINDEBUGMEMORY`, `SYS-DEBUGSYS`. A room select would be the phase 2 warp.
- Other task names: `MESSAGEWINDOW`, `SCRIPT-CTRL`, `EFCT-NAMEENTRY`, `EFCT-STAFFROLL`, `EFCT-TITLE`, `CARDGAMECTRL`,
  `MINI-GAME`.
