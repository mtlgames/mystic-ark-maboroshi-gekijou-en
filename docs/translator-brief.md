# Translator brief - Mystic Ark: Maboroshi Gekijou (PS1, 1999)

You translate part of the Japanese script into English for a fan patch. It is a point-and-click adventure with a card
game: a child wakes on the stage of the Phantom Theatre and is sent into three storybook worlds. Tone: warm, eerie, funny.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents. Don't edit `tools/`, `script/` or `glossary.md`.
Read every file in parts of at most 75 lines (Read with offset AND limit): a whole read comes back cut. Shell output is
cut at about 4 KB too.

## Read first
1. `docs/style-reference.md` - voices, approved pairs, fixed phrases. Match them.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch (`glossary.md` has the full tables and style rules;
   read its "Rulings" and "Style rules" once).
3. `docs/synopsis.md`, then sections (b), (c) and (d) of your act's digest, `docs/story/act<N>.md` (named in your
   dispatch): voices, puzzle answers, wordplay, lines that must match. Its English proposals are good defaults; where it
   differs from the glossary or the style reference, those win. Don't give a reveal away early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese`. Lines are in script order, which is not always play order; the digest
explains the scenes. A speaker with `?` is a guess: trust the wording. Lines repeated elsewhere in the game are left out,
so a scene can have gaps; see them all with `python -X utf8 tools/batches.py pairs <batch> --out work/tl/<batch>.ctx`.
Limit `3x42` = three rows of 42 characters. The box:
- `dialogue`, `portrait`, `detail`, `ark`: the game text wraps by itself. Write flowing sentences; don't copy the
  Japanese line breaks. Use `[n]` only where a break is a beat (`...!?[n]The door won't open.`) or a list.
  A page that needs a 4th row: tighten it, or split at a sentence end with an extra `[page]` (a new page waits for a button).
- `choice` (also `choice/dialogue`): each `[n]` line is one option. Keep the number and order. Max 34 letters each, no
  final period.
- Two boxes (`choice/dialogue 3x34 3x42`): must fit both.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`. The button symbols
`○ × △ □` may stay as symbols (`the ○ button`). Write codes as they are (`[n]`, `[page]`), never `\n`.

## Validate
`python -X utf8 tools/batches.py check <batch>` from the repo root; fix every reported id until it prints OK.
Dry-run a long line: `python -X utf8 tools/batches.py fit "text[n]more" --box dialogue`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Keep the speaker audible. JP register markers carry voice and must turn into the English devices of the style
  reference, not vanish. A line any speaker could have said is a mistake.
- The full-width spaces in the Japanese only separate words; ignore them.
- Use names and terms exactly as in the glossary; never abbreviate to fit. If a line can't fit without losing meaning,
  keep the meaning and report it as `LONG: id`.
- Honorifics stay, hyphenated (-san, -chan, -kun, -sama), after names. Punctuation: 「」 -> "...", ・・・ -> `...`, ！？ -> `!?`.
- `[name]` is the hero, any of three children: no he/she/boy/girl for the hero unless the Japanese says so. `[name]` takes 16
  letters of the row.
- Copy every other code exactly as often as in the Japanese: `[pause:N]`, `[wait]`, `[clear]`, `[name]`, `[wide]`. Put a pause
  where the English sentence pauses. `。` rarely appears: decide sentence ends yourself.
- A page is one utterance; when a message runs over several pages, each page should end at a natural stop.
- Possessive of Fingertips: Fingertips's. The game has a hero called Alice, never "the player".
- Broken or leftover test text (`〓`, debug menus, gags): translate what can be read, keep it short.

## Mistakes from earlier batches
- A timed ellipsis has three dots: `you[pause:8].[pause:8].[pause:8].`, not a period before the first pause.
- Quirks are not fillers: no "yesh" or "pleashe" tacked on, no stretched "indeeed".
- Calques that came back in review: "please be good to me", "stood it back", "memories were called back", "the theatre's time".
- Lines that repeat a cue (diary, quiz option, item name) must repeat the exact words.
- Item names are capitalised wherever the item itself is meant (Flower Bud, Perfect Apple).

## Consistency
For a recurring name or term not in the glossary, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
