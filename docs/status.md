# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon: not started (phase 0 passed 2026-12-27; no build yet).
- **Done:** repo wired (pre-commit hook, guard hook blocks `sed -i`, `rom.sha1`), tools fetched, `doctor.py` exits 0, the
  original disc boots to the opening in PCSX-Redux. Disc unpacked to `work/disc/`; `DATA.BIN` archive format verified
  (`docs/re/disc.md`).
- **Next:** phase 1: earlier patches, text encoding, pointers, control codes, fonts, graphics-text survey. Start from the
  leads in `docs/re/disc.md`.
- **Open bugs:** none.
- **Self-check:** `emu.py ... --selfcheck` on the original disc exits 0 (boot, scripted input, Lua). Start at frame 900
  changes nothing (still in the logos); buttons work later, within the first 3,924 frames.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run). Dump hash not compared with Redump.
- **Waiting on the user:** nothing.
