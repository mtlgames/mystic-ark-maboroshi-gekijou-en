# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release. Phases 0-8 passed.
- **Done:** phase 8, on the English disc from cold boots (`tools/tour.py`, `docs/re/debug.md`): every message on every page
  (`textcover.py`: 6366 of 6366 strings), every room a warp reaches, title, name grid, intro, act cards, ending,
  credits, field menus with a full and a minimal inventory. 417 contact sheets, all `ok` from codex
  (`docs/visual-qa-brief.md`). A name typed on the grid ("Mary") was seen in the confirmation, on the save and after loading
  it; dialogue was checked with "Alice" and eight W's in the same field.
  Fixed on the way: the player's name in dialogue has no gaps; the coin puzzle's two lines fit their single row; "15 years
  later." is centred; "Heals 1 health" reads right for any number. The edited chapter's story verdict is `ok` again.
- **Next:** phase 9.
  1. `tools/release.py` from the skill's `assets/release.py`; its `check` in `status.json` still has `<X.Y>`: put the
     version in when starting. It ends at a built and verified zip (D8: no `gh release create`).
  2. Agent playtest of every chapter (`references/emulator-qa.md` §Agent playtest), brief from
     `assets/playtester-brief.md`, reports in `docs/bugs.md`. The warps never play a chapter through.
  3. After any script edit: rebuild, `tools/tour.py` on the cases that show the string, `qa_gate.py init`, `todo`,
     `vqa.py codex` (without `--jp`), `check`. A script edit also drops its chapter's story verdict: `batches.py
     chapters`, `qa_gate.py init`, `work/review/run.py story <chapter>`, `qa_gate.py verdict`.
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
  - Shortened under D4: the default hero name ゆうきあきら is "Akira", without the surname. The EXE field holds 6 one-letter
    codes (`batches.py` now enforces it) and no code that reads it was found. "Akira Yuki" would need a longer field.
  - Five of Cathay's signs can't be read or mean nothing, so their English is free: FAIR DEAL, HOUSE MENU, FRESH GOODS, TEA,
    PALACE (`docs/re/graphics.md`). The ring emblem over the palace doors stays: a design, not a character.
