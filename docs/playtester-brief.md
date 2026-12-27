# Playtester brief - Mystic Ark: Maboroshi Gekijou (PS1, English)

You play the translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line to `SESSION/report.md` with your
file-write tool, then return the whole report as your final message. If the write is refused, don't retry: keep going
and return the report.

## Loop (run from the repo root; `S=$(python -X utf8 tools/skill.py)`)

```
python -X utf8 $S/scripts/play.py SESSION --rom build/mystic-ark_en.cue --state STATE --wait 120   # start from a state
python -X utf8 $S/scripts/play.py SESSION --rom build/mystic-ark_en.cue --wait 900                 # or cold boot
python -X utf8 $S/scripts/play.py SESSION circle                             # press, wait
python -X utf8 $S/scripts/play.py SESSION "up*45"                            # walk
python -X utf8 $S/scripts/play.py SESSION circle circle circle --gap 200 --every 60   # dialogue pages, sheets
python -X utf8 $S/scripts/play.py SESSION --back 2                           # undo
```

Each call prints PNG paths. Read the PNG before deciding the next press, never in the same batch as the command.
Don't rebuild anything. Read long files in parts.

## Controls

circle = confirm / talk / examine, cross = cancel, triangle = field menu, d-pad = walk. Title: start, then circle.

## Start states

`work/playtest/states/rMM_NN.sstate`: a room entered by warp with fresh story flags, on this build (the player in
an ordinary room start). Talk to everyone, examine objects, walk through doors, open the field menu once, read
every page. Odd story order caused by fresh flags is not a bug. The warp has no story progress: note where a
chapter can't go further without it.

## Watch for

- Japanese left on screen; garbage or missing glyphs; text clipped or spilling out of its box; a line cut mid-word,
  a page ending mid-sentence, an empty box where text belongs.
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't say what the
  option does (check by choosing it), a choice whose answer doesn't match the question.
- Freezes, black screens, input that does nothing.
- `docs/bugs.md` if it exists: don't report an open bug again.

## Report

### Route
What you reached, steps used, last step number.
### Issues
Most severe first, one line each:
`- [ ] step NNNN - severity - screen - what is wrong - "quoted text as shown"`. Severity: blocker, text, wording.
Or `none`.
### Notes
Controls and screens learned.
