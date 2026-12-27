# Visual-QA reviewer brief - Mystic Ark: Maboroshi Gekijou

You review contact sheets from a translated PS1 build's QA tour (320x240 game) and give each one a verdict. Read-only:
no edits to the repo, no git, no subagents.

## Judge
Sheet ids start with a case name. `text_*` and `name_*` = the game's message window, one page of text per tile, at 2x,
fed line after line by a debug tool: the lines come from any room and any speaker. Every other case = full screens from
a cold boot; an `EN | JP` pair shows the original disc's sheet on the right (its frames may be at another moment).

Read every tile letter by letter. An `issue` is any of:
- Japanese still visible as text (kana or kanji), in a window or drawn in the picture;
- text overflowing the window, cut by its frame or by the screen edge, or running into other text or numbers;
- text off-centre where the original centres it;
- garbage tiles, wrong or missing letters, stray pixels across letters;
- broken line breaks: a word split mid-line, a page whose first row is blank, a last line of under six letters;
- an empty window where text belongs; text left over from the previous page;
- a misspelling, a missing word, or a sentence that is plainly broken English;
- a name that differs from the glossary.
State the tile (row, column) and the text. A defect that repeats is an `issue` on every sheet it shows on; "looks
systematic" or "minor" is never a reason for `ok`.

Standing non-bugs, `ok`:
- text still typing out, a window opening or closing, a fade, a black frame, a scene still loading;
- anything the original's sheet shows too: purple-red bars above and below the picture, polygon seams, dark rooms, the
  scribbles on the wooden sign in Fairyland and on papers (made-up letters), Chinese seals and round emblems;
- text cases: a short line with an empty rest of the window; menu labels, item names, card names, numbers and lists of
  choices shown in the dialogue window; a label that starts with a colon or a blank ("  health", ": summon"): the game
  puts a name or number there; lines that end in "...";
- a last line that is a whole short cry, sentence or signature ("Hi-yah!", "*Hic!*", "-- Jack"): only a leftover piece
  of the sentence above it is a bad break;
- `e_r04_04`: the drawn card "15 years / later." on two centred lines (the texture is 64 pixels wide); the last-line
  rule is for message windows;
- `z_*`: tiny sideways lettering on Cathay's narrow signs (NO CLOUDS NO RAIN on a red strip 14 pixels wide, FRESH GOODS):
  small in the original too. An issue only if a letter is Japanese or cut off by the sign's own edge;
- `r05_29`: the warp opens the name screen without its background, on the original disc too (same pink noise there). The
  screen itself is `s_name`;
- `menu_*`: Fairy's Memory has no description (`e003:0706` is empty in the Japanese too);
- the player's name alone on a last line: the break leaves room for a name of eight wide letters;
- text cases: a choice drawn on the second or third row under blank rows ("No thanks": the game prints the choices one by
  one), and a lone "?" or "!" that starts a line (the character notices something, then a pause);
- a quotation that opens on one tile and closes on a later one (one speech or note over several messages);
- `name_*`: the player's name is set to WWWWWWWW on purpose;
- Pikke's lisp ("sh" for "s": pleashe, thish, jusht, -shan) and other marked voices; honorifics (-san, -chan, -kun);
- debug-room messages ("Test", "Item 10", placeholder names).
