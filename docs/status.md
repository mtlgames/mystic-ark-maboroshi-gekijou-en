# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator. Phases 0-7 passed.
- **Done:** phase 7: `python -X utf8 tools/check.py` covers lint (codes, widths, 255-code messages, font tiles, block
  sizes), a fresh build (only DATA.BIN and the EXE change, writes in range, no kana left in any message), `gfx/en/` equal
  to `gen_gfx.py`, and `docs/polish.md` ticked. Name entry has a Latin grid (seen in a cold boot, `work/qa/keys/`). All
  polish notes applied (one waived); the edited chapters were re-reviewed by codex, all 12 `ok`.
  Earlier: whole script and text images in English, marker disc and boxes (`docs/re/marker.md`), debug tool
  (`docs/re/debug.md`). Seen in cold boots: title, name screen, whole intro, act 1 and 2 cards, ending narration,
  epilogue, credits.
- **Next:** phase 8. Its `check` in `status.json` still says `$SKILL`: replace with
  `python -X utf8 tools/skill.py qa_gate.py check work/qa/manifest.tsv work/qa/verdicts` when starting.
  1. Look at the act 3 and act 4 cards, the Cathay and Fairyland labels and Character Select in the game: drawn, not yet
     seen on screen (the warps to `r03_04`, `r04_00`, `r01_03`, `r03_03` don't trigger them). Of Cathay's signs WELCOME,
     FAIR DEAL (`r03_04`), LUCK (`r03_06`) and RESTAURANT (`r03_07`) were read in a cold boot; NO CLOUDS NO RAIN and FRESH
     GOODS (`r03_05`) were seen from afar, at half size and not readable there. Not yet seen: PROSPERITY, TEA, HOUSE MENU,
     PALACE OF GLORY, VIRTUE, HOPE FOR THE WORLD, PALACE (some may be unused: no quad in the room models shows them).
  2. Tours, contact sheets, codex verdicts; type a name on the new grid and see it in dialogue and on a save.
  3. A script edit drops its chapter's story verdict: run `batches.py chapters`, `qa_gate.py init`,
     `work/review/run.py story <chapter>` and `qa_gate.py verdict` again (phase 6's check).
- **Phase 7 review:** the three Important findings are fixed. Default names Alice/Remeer/Lydia are one code a letter
  (edited to "AliA", saved, reloaded and drawn by `[name]` in a cold boot, `work/qa/shots/name_*.png`). The build test
  now reads the packed disc back, checks every write (42 TIMs, subtitle records, EXE fields and hook) with
  `tools/romdiff.py`, and compares every message slot and the 24 name-grid rows with the script.
- **Phase 7 second review** (all four fixed): the build test holds font page 0 and the icons byte-identical, checks each
  changed tile row and the outer archive's header and padding; `[wide]` test messages draw as ordinary text;
  `e237:0193` has its three lines; the name confirmation shows straight quotes. `e003:0729` now says "produces sound"
  (story re-review of the two edited chapters).
- **Not covered by the debug tool:** rooms `r00_19`, `r00_29` (game exception on warp), `r04_30` (stays black);
  CONFIG, some field-menu submenus, other minigames, two ending variants. No save editor (the fixture is game-written);
  stress saves in phase 8 need one.
- **Not verified:** portrait classification across branches, actual Ark/trust/discard submenus (measured by
  placing strings in live field boxes), BIOS manager UI (card bytes verified). Warped save background is
  garbled on both discs, use Continue for clean slots. Codes 0x143-0x1FF have no glyph, so lines in `r00_21`/`28`/`29`/`30` show gaps (assumed stale
  text, not proven unused). Kanji table was not checked on screen beyond a few messages. Keyboard input in the
  PCSX-Redux window (unattended run). Dump hash not compared with Redump. Control codes 0x08 and 0x0F not seen on
  screen. `r05_03`, `r05_13`, `r05_14` give the same picture.
- **Waiting on the user** (not blocking):
  - Shortened under D4: the default hero name ゆうきあきら is "Akira", without the surname. The EXE field holds 6 one-letter
    codes (`batches.py` now enforces it) and no code that reads it was found. "Akira Yuki" would need a longer field.
  - Five of Cathay's signs can't be read or mean nothing, so their English is free: FAIR DEAL, HOUSE MENU, FRESH GOODS, TEA,
    PALACE (`docs/re/graphics.md`). The ring emblem over the palace doors stays: a design, not a character.
