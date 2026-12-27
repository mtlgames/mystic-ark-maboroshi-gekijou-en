# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate. Phases 0-5 passed.
- **Done:** phase 5 passed `python -X utf8 tools/marker.py check` (Pillow, 6 cold boots, 6,402 block markers,
  22 measured groups, boxes 0 problems). Read [marker.md](re/marker.md) and [boxes.tsv](boxes.tsv).
  Proofs in `work/qa/marker/`, including `alphabet.png` and `jp-over.tsv` (53 JP rows over the reserved width).
  `build/mystic-ark_marker.cue` is a test disc. `tools/build.py` still defaults to identity.
  Phase 4: all text is in `script/` (`tools/extract.py`; 8,823 block slots, 4,927 distinct, plus 2 EXE
  strings), roundtrip in `tests/test_script.py`. Kanji table `tbl/jp.tbl` checked by context and a codex proofread
  (21 fixes applied). Font layout solved: code = page * 512 + cell, plain 4bpp (`docs/re/text.md`).
  Phase 3: identity build. Phase 2: debug tool in `tools/debug/` (`docs/re/debug.md`).
- **Next:** phase 6. Set up batches, glossary, translation, graphics redraws and independent reviews (codex).
  Reuse `marker.group` and `printable`. Translate `same` once with the tightest limits across uses. Exclude
  orphans, control-only slots, AAAA character tests and e411 keyboard data (only 32-34, 36-38 are prose).
  Keep one code per keyboard key. Include the EXE name and BIOS title (16 full-width characters).
  Dialogue 42 letters × 3 rows, 34 with portraits or choices. Preserve option counts. Reserve 16 letters for
  [name]. Check 255 codes/message, packed block sizes (`insert.limit`) and uncommon pairs (`latin.dictionary`)
  against real English. The marker tests layout, not final dictionary capacity or runtime coverage of every ID.
- **Open bugs:** none.
- **Not covered by the debug tool:** rooms `r00_19`, `r00_29` (game exception on warp), `r04_30` (stays black);
  CONFIG, some field-menu submenus, other minigames, two ending variants. No save editor (the fixture is game-written);
  stress saves in phase 8 need one.
- **Not verified:** portrait classification across branches, actual Ark/trust/discard submenus (measured by
  placing strings in live field boxes), BIOS manager UI (card bytes verified). Warped save background is
  garbled on both discs, use Continue for clean slots. Codes 0x143-0x1FF have no glyph, so lines in `r00_21`/`28`/`29`/`30` show gaps (assumed stale
  text, not proven unused). Kanji table was not checked on screen beyond a few messages. Keyboard input in the
  PCSX-Redux window (unattended run). Dump hash not compared with Redump. Control codes 0x08 and 0x0F not seen on
  screen. Proof shots of the rooms only spot-checked. `r05_03`, `r05_13`, `r05_14` give the same picture. Graphics
  survey done from unzoomed sheets.
- **Waiting on the user:** nothing.
