# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release done (v1.0 built and verified). Phases 0-9 passed.
- **Release:** `python -X utf8 tools/release.py --version 1.0 --force` -> `release/MysticArkMaboroshiGekijou_EN_v1.0.zip`
  (xdelta + README from `docs/release/README.md`; patch re-applied, compared, audited: no original data). Local only, not
  published (D8). `release/`, `build/` and `work/` are gitignored.
- **Playtest:** five agent playtesters, reports in `docs/bugs.md` (all ticked). Fixed: subtitle spacing, a line break, a
  tense in the intro. Coverage was thin (warps with fresh story flags): no chapter was played through.
- **QA:** 417 sheets `ok`, 12 story chapters current, `textcover.py` 6366 of 6366, `marker.py check` green (its
  player-name proof line was stale since phase 8's half-width names; fixed).
- **After any script or graphics edit:** rebuild, `tools/tour.py`, `qa_gate.py init work/qa/manifest.tsv work/qa/tour
  --build build/mystic-ark_en.bin`, `todo`, `vqa.py codex` (without `--jp`), `check`. A script edit also drops its
  chapter's story verdict: `batches.py chapters`, `qa_gate.py init`, `work/review/run.py story <chapter>`,
  `qa_gate.py verdict`. `textcover.py` reads `work/qa/run`, not `work/qa/tour`.
- **Not seen in the game:** rooms `r00_19`, `r00_29` (game exception on warp; their messages were seen in the string
  viewer) and `r04_30` (stays black); a card match beyond the deal (the warp gives the opponent no deck); CONFIG; two
  ending variants (`DATA.BIN` 298.3, 622.3). Cathay's signs seen: WELCOME, FAIR DEAL, LUCK, RESTAURANT, NO CLOUDS NO RAIN,
  FRESH GOODS. PROSPERITY, TEA, HOUSE MENU, PALACE OF GLORY, VIRTUE, HOPE FOR THE WORLD, PALACE were in none of the eight
  Cathay rooms toured at double size (perhaps unused): checked in the texture only.
- **Not verified:** the coin puzzle's lines in the puzzle itself (seen in the viewer, width held by a test); portrait
  classification across branches; BIOS manager UI (card bytes verified); real hardware. Codes 0x143-0x1FF have no glyph, so
  lines in `r00_21`/`28`/`29`/`30` show gaps (assumed stale text). Keyboard input in the PCSX-Redux window (unattended
  run). Dump hash not compared with Redump. Control codes 0x08 and 0x0F not seen on screen. Rooms were toured with fresh
  story flags.
- **Waiting on the user** (not blocking):
  - Publishing v1.0 is yours to do (D8); the repo README still says there is no release.
  - Shortened under D4: the default hero name ゆうきあきら is "Akira", without the surname. The EXE field holds 6 one-letter
    codes (`batches.py` enforces it) and no code that reads it was found. "Akira Yuki" would need a longer field.
  - Five of Cathay's signs can't be read or mean nothing, so their English is free: FAIR DEAL, HOUSE MENU, FRESH GOODS, TEA,
    PALACE (`docs/re/graphics.md`). The ring emblem over the palace doors stays: a design, not a character.
