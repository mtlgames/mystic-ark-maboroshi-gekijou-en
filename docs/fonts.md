# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tools/latin.py` ROWS | Original 5-pixel glyphs drawn for this project, v1 | Repository licence | Yes | English script pairs | Packed into the game's 12×14 cells, CLUT index 1 |
| `fonts/Caudex-Bold.ttf` | github.com/google/fonts `ofl/caudex` (Hjort Nidudsson) | OFL 1.1, `fonts/Caudex-Bold.ttf.OFL.txt` | Yes (pixels only) | Cutscene subtitles, 14 px | Rasterised by `tools/gen_gfx.py` |
| `fonts/Fondamento-Regular.ttf` | github.com/google/fonts `ofl/fondamento` (Astigmatic) | OFL 1.1, `fonts/Fondamento-Regular.ttf.OFL.txt` | Yes (pixels only) | Act cards, place names, logo subtitle, Character Select | Rasterised by `tools/gen_gfx.py` |
