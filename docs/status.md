# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract: not started (phases 0-3 passed).
- **Done:** phase 3: `tools/build.py` unpacks and repacks the disc byte-identical (`tests/test_identity.py`);
  the built image passes the smoke boot. Phase 2: debug tool in `tools/debug/` (`docs/re/debug.md`): 116 of 119 rooms plus field menu, ending/staff
  roll, card game, title/load/theatre/name/intro screens and one game-written save, each from a cold boot
  (`python -X utf8 tools/debug/regen.py`, about 1 h; resumes). String viewer shows any block in the game's box.
- **Next:** phase 4: extract all text to `script/`, with a roundtrip test (`docs/re/text.md`).
- **Open bugs:** none.
- **Not covered by the debug tool:** rooms `r00_19`, `r00_29` (game exception on warp), `r04_30` (stays black);
  CONFIG, field-menu submenus, other minigames, two ending variants. No save editor (the fixture is game-written);
  stress saves in phase 8 need one.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run). Dump hash not compared with Redump.
  Control codes 0x08 and 0x0F not seen on screen. Proof shots of the rooms only spot-checked. `r05_03`, `r05_13`,
  `r05_14` give the same picture. Graphics survey done from unzoomed sheets.
- **Waiting on the user:** nothing.
