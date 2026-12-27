# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [disc.md](disc.md) | Disc files, `DATA.BIN` archive, free space, debug-menu leads | archive verified, free space and leads are guesses |
| [text.md](text.md) | Message blocks, text codes, window, font, script extraction, text outside blocks | verified except where marked |
| [marker.md](marker.md) | English pair renderer, bounds, menu and dialogue proofs | cold-boot marker tour |
| [graphics.md](graphics.md) | Every Japanese text drawn as an image | static sweep; no marker tour yet |
| [debug.md](debug.md) | Room warp, flags, save/load, string viewer | verified except where marked |
