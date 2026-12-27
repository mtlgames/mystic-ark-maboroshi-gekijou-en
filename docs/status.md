# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool: not started (phases 0-1 passed 2026-12-27; no build yet).
- **Done:** phase 1. Text encoding, message blocks, control codes, font (`docs/re/text.md`), graphics-text survey
  (`docs/re/graphics.md`), free space and boot route (`docs/re/disc.md`). Parsers in `tools/datbin.py`,
  `tools/msgsheet.py`, `tools/timsweep.py`.
- **Next:** phase 2: warp to any scene from a cold boot. Start from the EXE's leftover debug tasks (`WINROOMSEL`,
  `DBDISPSCRIPT`; `docs/re/disc.md`) and the boot route there. A string viewer can feed the message window from a room's
  block (`docs/re/text.md`).
- **Open bugs:** none.
- **Self-check:** `emu.py ... --selfcheck` on the original disc exits 0 (boot, scripted input, Lua). Start at frame 900
  changes nothing (still in the logos); buttons work later, within the first 3,924 frames.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run). Dump hash not compared with Redump.
  Control codes 0x08 and 0x0F not seen on screen. Survey done from unzoomed sheets (unconfirmed rows in
  `docs/re/graphics.md`).
- **Waiting on the user:** nothing.
