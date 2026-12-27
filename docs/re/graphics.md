# Text drawn as graphics

Survey: static sweep of all 519 distinct TIMs (`python -X utf8 tools/timsweep.py` → `work/sweep/`, `index.tsv`), three
read-only reviewers on the sheets, no zoom. `path` = `DATA.BIN` entry[.part]. Every image is a plain uncompressed TIM.
No FMV or STR files on the disc: cutscene subtitles are textures.

Second survey: that sweep shows a page in its first 16-colour palette only, but most room pages hold 16, one per part, so
lettering in the other parts was noise. `tools/subpal.py` renders each 32 x 32 tile in its likeliest palette. All 237
such pages were read that way (three read-only reviewers, plus entries 226-288 by the main agent, zoomed): the only
lettering the first sweep missed is in Cathay's rooms (entries 230-238).

**Redraw:** `python -X utf8 tools/gen_gfx.py` draws every row marked "yes" into `gfx/en/` (text, fonts, palettes and
bands are in that file). The build imports them with `tools/gfx.py`, which keeps the TIM's palette, maps colours to
indices, and writes the same pixels to every identical copy (42 TIMs for 31 images). Cathay's signs are index images
(`SIGNS`): a colour of the first palette would land on the wrong index. Test: `tests/test_gfx.py`, whose list of rows
and places is written by hand and must match this table.

| path | Japanese | English | Redrawn |
|---|---|---|---|
| 94.1 | キャラセレクト | Character Select | yes |
| 96.3 | 第1幕 妖精郷 | Act 1 / Fairyland | yes |
| 102.3 | 妖精郷 | Fairyland | yes |
| 160.3 | 第2幕 モンストロルム博士の怪奇実験室 | Act 2 / Dr. Monstrorum's Eerie Laboratory | yes |
| 230.3 | 中国の国 | Cathay | yes |
| 232.3 | 第3幕 キャセイの不思議な踊り子 | Act 3 / The Mysterious Dancer of Cathay | yes |
| 288.3 | 第4幕 まぼろし劇場 | Act 4 / The Phantom Theatre | yes |
| 296.3, 298.3, 622.3 | ending narration (three variants) | `ENDING` | yes |
| 366.4 | intro narration | `INTRO` | yes |
| 370.3, 627.3 | intro: the flyer | `FLIER` | yes |
| 372.4, 372.5, 374.5 | magician's monologue, vertical | `MONOLOGUE_1`, `_2`, horizontal | yes |
| 384.3, 400.3 | epilogue talk, vertical (際 / 祭 variants) | `TALK`, horizontal | yes |
| 630.1 | 15年後。 | 15 years later. | yes |
| 408.3 | title logo: まぼろし劇場; ミスティック アーク under the English logo | Phantom Theatre; the kana reading is removed | yes |
| 228.0, 236.0, 238.0 | 中華飯店 on the restaurant's signs | RESTAURANT, turned a quarter | yes |
| 236.0 | 福 in a diamond (kitchen) | LUCK | yes |
| 238.0 | faded slip, 天 and 乱 readable | HOUSE MENU (free) | yes |
| 230.0, 232.0 | shop pillars: 千客万来; 故乃木何乃, which means nothing | WELCOME; FAIR DEAL (free) | yes |
| 230.1, 232.1 | banner 商売繁盛; label of a tin, three glyphs too small to read | PROSPERITY; TEA (free) | yes |
| 234.0 | red slip 天上無雲不下雨; board of six glyphs, only 不 readable | NO CLOUDS NO RAIN; FRESH GOODS (free; the wall also shows its halves alone) | yes |
| 242.0, 244.0, 246.0 | plaque 大榮宮殿 | PALACE OF GLORY | yes |
| 242.0, 244.0 | 徳 on a hanging | VIRTUE | yes |
| 244.0 | pillar 志普世天希; plaque of three seal-script glyphs | HOPE FOR THE WORLD; PALACE (free) | yes |
| 98.3, 290.1 | scribble on a paper scroll; a list in Latin letters | - | no: illegible by design |
| 8.0, 8.1, 8.2 | font (`docs/re/text.md`) | | |

"(free)": the original can't be read or means nothing, so the English only suits the place.

Kept as pattern on those pages: the ring emblem over the palace doors (242.0, 244.0, 246.0; a design, not a character),
the round seals on the shop pillars (230.0, 232.0), brush scribble on paper slips and the framed scroll (234.1, 236.0,
238.0), marks burnt into a board (238.1) and on wooden tubs (230.1). None of these holds a readable character.

Already English (keep): GAME START / CONTINUE / CONFIG menu, MAGIC NIGHT flyer, credits, GAME OVER, WIN/LOSE/DRAW.
Unchecked at full size: entry 1's window atlas, gravestones on sheet 10 (row 2, cols 4-5).

## How a subtitle page reaches the screen

A sprite shows one rectangle of the page at a time. Text must stay inside its band.

- **Event scripts:** command 0x90 in part 2 of a room entry, 32 bytes: `.. slot, blend, x, y, u, v, w, h, fade in, hold,
  fade out`. Bands: 366 and 296/298 4 × 64 rows, 370 4 × 48 rows.
- **Vertical pages** showed columns at the right screen edge. `tools/subtitles.py` changes them to full-width bands at the
  bottom: the epilogue's six script records (entries 385, 393, 401: x, y, u, v, w, h) and six instructions of the monologue
  routine in the EXE (0x8004CC68 sets the sprite up, 0x8004D100 stored line n's column as u, now as v). Line times
  (0x800B3424) are unchanged.
- The monologue scene is letterboxed: nothing shows below line 209.

The name-entry grid is drawn with the font: `layout.KEYBOARD` replaces e411:0000-0023 with a Latin set (repeated, as
the list wraps) and `latin.font` draws `Bk` over the 戻 key (seen in a cold boot, `work/qa/keys/`).

Phase 8 still tours the game: a sweep misses lettering split into sprites.
