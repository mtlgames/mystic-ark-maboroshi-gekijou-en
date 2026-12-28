# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D7 come from the owner's standing answers in the harness prompt.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-27 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-12-27 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-27 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-27 | Abbreviations | engine work first (default), abbreviate | Skill default: engine work first; abbreviate only as a flagged last resort. |
| D5 | 2026-12-27 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards). The Japanese logo stays only if it has no official English version. |
| D6 | 2026-12-27 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking. |
| D7 | 2026-12-27 | Review agent | claude, codex, opencode, antigravity | codex. |
| D8 | 2026-12-27 | Publishing | - | Never run `gh release create` or change visibility: the run ends at a built and verified release zip. Commits go straight to main and are pushed. |
| D9 | 2026-12-28 | Publishing v1.0 | - | The user asked: "publish then clean up". Covers v1.0 (repo public, GitHub release) only; D8 stands for later versions. |
