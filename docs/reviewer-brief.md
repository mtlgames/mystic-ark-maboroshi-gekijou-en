# Translation reviewer brief - Mystic Ark: Maboroshi Gekijou (PS1, 1999)

You review one batch of a JP->English fan translation. Read-only: no edits, no git, no subagents.
The check tool already enforced ids, control codes, encoding, width, glossary spellings and stub lines: judge
translation quality. Return the report as your final message; the controller saves it.

## Inputs (included below, or paths in your dispatch)
- Pairs file: every translated entry as `>> id | JP` / `EN` with +-2 context lines. Read ALL of it, until its last
  line, `## END - N entries`; state N in your report. Lines are in script order, not always play order.
- `glossary.md` (rulings at the top), `docs/style-reference.md`, `docs/synopsis.md` and the act digest
  `docs/story/act<N>.md` (scenes, speakers, puzzle answers, wordplay). The glossary and style reference win over the digest.

## Facts to judge by
- The hero is any of three children: no he/she/boy/girl for `[name]` unless the Japanese says so.
- The game wraps text by itself; a missing or extra `[n]` is not an issue unless it breaks a list or a choice.
- `[pause:N]` counts must equal the Japanese; dialogue is 3 rows of 42 letters a page, a choice option 34 letters.
  A suggested English must fit and keep every code.
- Honorifics stay (-san, -chan, -kun). Broken test text (`〓`, e075, e349-e359) needs no review.

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning, a wrong puzzle hint
  (direction, colour, order, count, item). Quote the JP and say what it means.
- Consistency: glossary names exactly; honorific relationships stable within a scene.
- Jokes and wordplay that lost their punch; abbreviated names or terms; stock phrases that read awkwardly in English.
- Voice, against each speaker's style-reference row: quirks, register (a king's formality, a thug's swagger, a child's
  cuteness) and emotional intensity must come through, not be normalised into neutral prose. Register markers flatten
  most often: old-man じゃ/のう/わし, rough ぜ/ねぇ/っス, feminine かしら/わよ/のね.
- Naturalness, against the glossary's Style rules: register per scene, calques.
- Report real problems only. A different but equally good wording is not an issue.

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, a character's voice flattened: quirk, register or emotional beat lost, joke dead)
#### Minor (style - these are deferred to one polish pass)
Each on one line: `id - JP gist - problem - suggested EN: <the complete replacement line with every [code]>`.
### Assessment
Approved | Needs fixes - one sentence why.
