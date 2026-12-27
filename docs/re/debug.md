# Debug tool

Code: `tools/debug/` (`warp.lua`, `viewer.lua`, `save.lua`, `scenes.py`, `regen.py`). KUSEG addresses, `$gp` = 0xBBC44.

## Game state (verified by warps and loads)

- `*(gp+0x758)` = 0x1F800004, a struct in the **scratchpad** (`PCSX.getScratchPtr()`); +0x88 world, +0x90 control.
- World: byte +0xC4 = slot; loaded room at `world + slot * 0x41F6C + 0x47108` (major), `+0x4710A` (minor).
- Control: +0x40000 = state (0 or 1: a request is accepted), +0x40014 u16 major, +0x40016 u16 minor.
- Room warp (the leftover ROOM-SELECT menu, handler 0x323E4): write the request, set world +0xC5 and +0xC6 to 1, set
  state 0. Room id -> `DATA.BIN` entry = `33 + 2 * (32 * major + minor)` (all 119 room message blocks fit).
- Story flags: int32 array at 0xC4908 (get 0x38F8C, address 0x38FA8).
- Script commands: 0x3D060 save screen, 0x3D11C load screen. A save loads into the hub room 00/22.
- Message interpreter reads its code pointer at 0x36F84 (`a2`); offset byte `$gp+0x792`; room block returned at 0x2CC10.
- Tasks: `create_task` 0x1415C (`a2` = function, `a3` = id). Card game 0x673EC (id 0x6D, mode byte +0x24 = 1).
- PCSX-Redux: a breakpoint callback can change registers but not `pc` (redirect `ra` instead).

## Use

- Every scene from a cold boot: `python -X utf8 tools/debug/regen.py` (states and shots in `work/states/`; writes
  `work/saves/r02_00.mcd` first if missing and boots it as the `--sav-cases` check). About 1 h on a busy machine.
- Scene list: `scenes.py` writes `scenes.tsv` (rooms) and `screens.tsv`. `e_r04_04` = ending narration, epilogue and
  staff roll; `c_r02_00` = card game.
- New-game base instead of the theatre: `--var NEWGAME=1 --frames 30000`; another room first: `--var "VIA='r00_00'"`.
- One scene: `python -X utf8 tools/skill.py emu.py CUE --out work/qa/warp --script tools/debug/warp.lua --var
  "SCENE='r02_00'" --frames 8400`. Names: `rMM_NN`, `m_rMM_NN` (with field menu), `s_title`, `s_continue`,
  `s_theatre`, `s_name`, `s_intro` (screens need `--debugger`).
- Strings: add `--debugger --script tools/debug/viewer.lua --var VIEW_ENTRY=3 --var VIEW_FIRST=0 --var
  VIEW_COUNT=20` to an `r01_00` run; any block (3 = system text, else a room entry); `VIEW_DATA` = another
  `DATA.BIN`; shots `view_<entry>_<id>.png`, log lines `VIEW <entry> <id>`. Verified with entry 91.
  Every page is shot (`view_<entry>_<id>_<page>.png`). `VIEW_NAME` sets the player's name, `VIEW_LIST` a file of
  messages. `VIEW_DATA` needs an absolute path.
- The whole QA tour: `python -X utf8 tools/tour.py [CASE..] [--list]` (every message, room, screen, menu; sheets in
  `work/qa/tour/`); `--jp` = the original beside it; `--resheet` = only draw the sheets again. Then `qa_gate.py init`,
  `todo`, `vqa.py codex` (skill scripts), brief `docs/visual-qa-brief.md`. Don't build while it runs.
- Act cards: `k_rMM_NN` runs the room's card command (0xBA). `r01_03` and `r03_03` hold a card picture but no command: the
  game never shows them.
- `tools/debug/zoom.lua`: a room at twice the size, panned (Cathay's signs). It scales the GTE projection.
- Game-written save: `tools/debug/save.lua` (`SAVE_AT` = frame); fixtures in `work/saves/` (gitignored). Full and
  minimal inventories: `python -X utf8 tools/debug/stress.py`, then the tour cases `menu_max`, `menu_min`.

## Not covered

- Rooms `r00_19` and `r00_29` (a coin puzzle): a warp ends in a game exception from every base tried.
  Room `r04_30`: black screen after the warp, also when clicked through.
- CONFIG (the title shows only GAME START / CONTINUE; not found), minigames no room starts by itself, the other ending
  narration variants (`DATA.BIN` 298.3, 622.3). `c_r02_00` deals the player's hand (with cards at flag 0x400) but the
  opponent has no deck, so a match can't be played from the warp.
- Rooms are entered with fresh story flags: later-story branches need flags set.
- Entry 91 messages show blank gaps mid-sentence: codes with no glyph (`text.md`, "Codes and font").
- Task ids do not reliably match the names at 0xB1700 (only used as opaque proof numbers).
