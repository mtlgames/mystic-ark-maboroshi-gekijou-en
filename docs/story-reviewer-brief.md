# Story reviewer brief - Mystic Ark: Maboroshi Gekijou (PS1, 1999)

You read one chapter of a JP->English fan translation straight through, in story order, the way a player
meets it, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs (included below, or paths in your dispatch)
- Chapter file: every line of the chapter, `>> id | speaker | JP` / `EN`. Read ALL of it before judging, until you
  reach its last line, `## END - N entries`. Rooms come in script order: a room holds the lines of every visit, and
  several rooms are copies for a later story state (e113/e131, e189/e217, e193/e215, e243/e265), so don't read
  neighbouring lines as one conversation unless they fit. A speaker with `?` is a guess.
- Settled, don't report: e051:0016 is the clock puzzle's answer (from 3:00, six presses give 1:00). e217:0171
  ともども: Pikke thanks her together with [name]. e205:0055 追う is "going after". "Got 1 X Card!" and "HP" are house style.
- `docs/synopsis.md` (plot, who is who, late reveals) and the act digest `docs/story/act<N>.md`,
  `docs/style-reference.md` (voice per character), `glossary.md` (rulings at the top; it wins).

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early; puzzle hints agree with the puzzle.
- Voice: each character sounds like the same person all chapter and matches their style-reference row: speech quirks,
  register, how they address others. Name the line where a voice drifts or goes neutral.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.
- The hero `[name]` is any of three children: no he/she/boy/girl unless the Japanese says so. Honorifics stay.
- Report real problems only. A different but equally good wording is not an issue. A suggested line must fit (dialogue 3 rows of 42 letters a
  page, choice options 34) and keep every `[code]` as often as the Japanese.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each on one line: `id - JP gist - problem - suggested EN: <the complete replacement line with every [code]>`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
