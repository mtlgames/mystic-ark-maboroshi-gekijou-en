# Playtest reports

Agent playtest of 2026-12-28 (one playtester each: theatre hub, Fairyland, laboratory, Cathay, finale; sessions in
`work/playtest/`). Fairyland, laboratory and finale reported no issues. Coverage was thin: playtesters start from
warps with fresh story flags, so most chapters were not played through; every string is covered by the tour instead.

- [x] hub step 0021 - wording - intro subtitle - "well be" reads "wellbe" (fixed: wider subtitle spaces, `tools/gen_gfx.py`)
- [x] hub step 0023 - wording - ringmaster - line ends on a stranded "A" (fixed: line break in `script/e053.json`)
- [x] hub step 0021 - wording - intro narration - "goes on handing out" amid past tense (fixed: "went on")
- [x] cathay2 step 0001 - wording - r03_06 wall sign - "LUCK" reads "LJCK" at one camera spot (waived: PS1 texture warping at that angle, reads correctly after one step)

Checked and not bugs: dim "Brm" lettering on a laboratory wall (lab3 step 0003) is identical on the Japanese disc;
a black screen after the credits (finale) came from a savestate of an older build, a fresh run of both discs goes on
to the epilogue.
