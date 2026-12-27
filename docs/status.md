# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 0. Setup in progress: everything is wired; the emulator self-check and `doctor.py` still have to pass.
- **Done:** repo wired (pre-commit hook, guard hook blocks `sed -i`, `rom.sha1`), tools fetched, disc unpacked to
  `work/disc/`, `DATA.BIN` archive format verified (`docs/re/disc.md`).
- **Next:** phase 1, research and recon: earlier patches, text encoding, pointers, control codes, fonts, graphics-text
  survey. Start from the leads in `docs/re/disc.md`.
- **Open bugs:** none.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run). Dump hash not compared with Redump.
- **Waiting on the user:** nothing.
