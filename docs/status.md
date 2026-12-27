# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check. Phases 0-6 passed.
- **Done:** phase 6: the whole script is in English (`python -X utf8 tools/batches.py lint`: 8,823 entries, 0 problems),
  reviewed per batch and per chapter by codex: every Critical and Important finding fixed or settled, all 12 chapters
  `ok` (reports in `work/review/`, `work/qa/story/`; runner `work/review/run.py`). 13 Minors wait in `docs/polish.md`. The phase review's four Important
  findings are fixed: diary clock clue, "health" for "HP", Cleaver, Cathay's signs (a second survey in the right palettes
  found more of them: 230, 232, 238). Text images redrawn (`docs/re/graphics.md`, `tools/gen_gfx.py`), vertical cutscene
  subtitles moved to the bottom of the screen (`tools/subtitles.py`). `python -X utf8 tools/build.py` already builds the
  English disc with script, font, graphics and the EXE name and title. Seen in cold boots: title, name screen, whole intro,
  act 1 and 2 cards, ending narration, epilogue, credits.
  Earlier: marker disc and boxes (`docs/re/marker.md`), extraction, identity build, debug tool (`docs/re/debug.md`).
- **Next:** phase 7. Set its `check` in `status.json` when it starts. Then:
  1. Name entry: the kana grid needs Latin letters (`e411` keyboard data; keep one code per key). The hero's default
     names already show in English. The EXE default name field holds 6 letters.
  2. One command that builds and checks everything: pack limits (`insert.limit`), 255 codes a message, dictionary
     capacity (`latin.dictionary`), leftover Japanese (`jp_left.py`), `gen_gfx.py` output equal to `gfx/en/`.
  3. Look at the act 3 and act 4 cards, the Cathay and Fairyland labels and Character Select in the game: drawn, not yet
     seen on screen (the warps to `r03_04`, `r04_00`, `r01_03`, `r03_03` don't trigger them). Of Cathay's signs WELCOME,
     FAIR DEAL (`r03_04`), LUCK (`r03_06`) and RESTAURANT (`r03_07`) were read in a cold boot; NO CLOUDS NO RAIN and FRESH
     GOODS (`r03_05`) were seen from afar, at half size and not readable there. Not yet seen: PROSPERITY, TEA, HOUSE MENU,
     PALACE OF GLORY, VIRTUE, HOPE FOR THE WORLD, PALACE (some may be unused: no quad in the room models shows them).
  4. Polish pass over `docs/polish.md` before phase 8's first sheet review. Any script edit drops its chapter's story
     verdict: run `batches.py chapters`, `qa_gate.py init`, `run.py story <chapter>` (skips a report only if chapter and
     brief are unchanged) and `qa_gate.py verdict` again.
- **Open bugs:** none.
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
