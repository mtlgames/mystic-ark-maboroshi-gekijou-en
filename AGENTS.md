# Mystic Ark: Maboroshi Gekijou (PS1, SLPM-86147) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: SKILL.md in the folder `python tools/skill.py` prints). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Build:    `python -X utf8 tools/build.py`  -> `build/mystic-ark_en.bin` + `.cue` (checks the dump against `rom.sha1` first; no patches yet)
- Marker:   `python -X utf8 tools/marker.py check`  -> `build/mystic-ark_marker.cue`, cold-boot proofs and width gate (Pillow, `docs/re/marker.md`)
- Check:    `python -X utf8 tools/check.py`  (text lint, every test in `tests/`, `docs/polish.md` ticked; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/mystic-ark_en.cue --out work/qa/smoke --frames 2600 --smoke`  (before the first build: `"rom/Mystic Ark - Maboroshi Gekijou (Japan).cue"`)
- Debug:    `python -X utf8 tools/debug/regen.py` (every scene from a cold boot); warps, viewer: `docs/re/debug.md`
- Release:  `python -X utf8 tools/release.py --version X.Y`  (planned: phase 9; patch + verify; never publish without the user)
- Unpack:   `tools/mkpsxiso/mkpsxiso-2.30-win64/dumpsxiso.exe -x work/disc/tree -s work/disc/layout.xml "rom/Mystic Ark - Maboroshi Gekijou (Japan).cue"`
- Extract:  `python -X utf8 tools/extract.py --force`  (disc -> `script/`; regenerates `jp`, keeps `en`)
- Hook setup in a fresh clone: `git config core.hooksPath tools/hooks`

## Paths
- Original disc: `rom/Mystic Ark - Maboroshi Gekijou (Japan).bin` + `.cue` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Tools (gitignored, `python tools/skill.py fetch_emu.py <name>`): PCSX-Redux QA fork `qa-3` in `tools/pcsx/`, BIOS `tools/bios/scph5500.bin`, mkpsxiso 2.30, armips v0.11.0, xdelta3 v3.1.0. URLs in each `SOURCE.txt`.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (JSON). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts read and analyse, never `.replace()` and write back.
- Subagents: use the plugin's `translate-retro-game:<type>` (translator, reviewer, visual-qa, playtester, graphics), never general-purpose. Independent reviews: codex through `review_agent.py`.
- The machine is shared: emu.py queues for an emulator slot, don't raise `EMU_SLOTS`. Stop only processes you started, by PID.
- The user's decisions: `docs/decisions.md`. Read it before asking anything; add new rulings the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Reproduce in the emulator, fix, commit with `Fixes #N`, update `docs/status.md`.
- Never run `gh release create` or change the repo's visibility.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
