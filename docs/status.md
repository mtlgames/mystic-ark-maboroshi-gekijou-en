# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build: not started (phases 0-4 passed).
- **Done:** phase 4: all text is in `script/` (`tools/extract.py`; 8,823 block slots, 4,927 distinct, plus 2 EXE
  strings), roundtrip in `tests/test_script.py`. Kanji table `tbl/jp.tbl` checked by context and a codex proofread
  (21 fixes applied). Font layout solved: code = page * 512 + cell, plain 4bpp (`docs/re/text.md`).
  Phase 3: identity build. Phase 2: debug tool in `tools/debug/` (`docs/re/debug.md`).
- **Next:** phase 5: font/VWF decision (12 px slanted fixed advance, window 24 x 13), room-buffer limit, marker
  build, box widths measured in-game.
- **For phase 6:** `script/` entries with `same` repeat an earlier entry's `jp` (translate once); `orphan` entries
  are never shown; a debug character list (long kanji runs ending in `AAAA`) stays Japanese.
- **Open bugs:** none.
- **Not covered by the debug tool:** rooms `r00_19`, `r00_29` (game exception on warp), `r04_30` (stays black);
  CONFIG, field-menu submenus, other minigames, two ending variants. No save editor (the fixture is game-written);
  stress saves in phase 8 need one.
- **Not verified:** codes 0x143-0x1FF have no glyph, so lines in `r00_21`/`28`/`29`/`30` show gaps (assumed stale
  text, not proven unused). Kanji table was not checked on screen beyond a few messages. Keyboard input in the
  PCSX-Redux window (unattended run). Dump hash not compared with Redump. Control codes 0x08 and 0x0F not seen on
  screen. Proof shots of the rooms only spot-checked. `r05_03`, `r05_13`, `r05_14` give the same picture. Graphics
  survey done from unzoomed sheets.
- **Waiting on the user:** nothing.
