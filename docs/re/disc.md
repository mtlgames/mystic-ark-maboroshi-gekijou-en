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

## Leads for phase 1 (not proven)

- No long Shift-JIS runs in the EXE that read as Japanese, and the hits in entries (448, 601, 28, ...) are unread: they
  may be image data. Text encoding is unknown.
- The EXE holds task names of leftover debug tools: `WINROOMSEL`, `DBDISPROOMEVENT`, `DBDISPSCRIPT`, `DBDISPPARM`,
  `OBJ-VIEW`, `WINDEBUGMEMORY`, `SYS-DEBUGSYS`. A room select would be the phase 2 warp.
- Other task names: `MESSAGEWINDOW`, `SCRIPT-CTRL`, `EFCT-NAMEENTRY`, `EFCT-STAFFROLL`, `EFCT-TITLE`, `CARDGAMECTRL`,
  `MINI-GAME`.
