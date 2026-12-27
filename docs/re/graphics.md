# Text drawn as graphics

Survey: static sweep of all 519 distinct TIMs (`python -X utf8 tools/timsweep.py` → `work/sweep/`, `index.tsv`), three
read-only reviewers on the sheets, no zoom. `path` = `DATA.BIN` entry[.part]. Every image is a plain uncompressed TIM.
No FMV or STR files on the disc: cutscene subtitles are textures (verified: intro narration and monologue found in VRAM).
The sweep lists one copy of identical images: before redrawing one, hash-search all entries for its twins (e.g. 376.x
repeats 374.x). D5 puts every row in scope, shop signs included.

| path | Japanese | Kind |
|---|---|---|
| 94.1 | キャラセレクト | label |
| 96.3 | 第1幕 妖精郷 | chapter card |
| 102.3 | 妖精郷 | card |
| 160.3 | 第2幕 モンストロルム博士の怪奇実験室 | chapter card |
| 230.3 | 中国の国 | label |
| 232.3 | 第3幕 キャセイの不思議な踊り子 | chapter card |
| 288.3 | 第4幕 まぼろし劇場 | chapter card |
| 296.3, 298.3, 622.3 | ending narration (three variants) | subtitle page |
| 366.4 | intro narration | subtitle page |
| 370.3, 627.3 | intro: the flyer | subtitle page |
| 372.4, 372.5, 374.5 | magician's monologue, vertical | subtitle page |
| 384.3, 400.3 | opening town talk, vertical (際 / 祭 variants) | subtitle page |
| 630.1 | 15年後。 | subtitle page |
| 408.3 | title logo: まぼろし劇場, ミスティック アーク under the English logo | logo |
| 228.0, 234.0, 236.0, 242.0, 244.0, 246.0 | Chinese-style shop signs and plaques (中華飯店 ...) | scenery signs |
| 98.3, 290.1 | tiny lettering, illegible at this size: view full size before phase 6 | unconfirmed |
| 8.0, 8.1, 8.2 | font (`docs/re/text.md`) | font |

Also unchecked at full size: lettering in entry 1's window atlas, gravestones on sheet 10 (row 2, cols 4-5).
Already English (keep): GAME START / CONTINUE / CONFIG menu, MAGIC NIGHT flyer, credits, GAME OVER, WIN/LOSE/DRAW.

The name-entry kana grid (seen after choosing a character) is drawn with the font: it needs a Latin grid (phase 7).

Phase 8 still tours the game: a sweep misses lettering split into sprites.
