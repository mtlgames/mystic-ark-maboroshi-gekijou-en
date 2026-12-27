# Phase 5 marker disc

Run `python -X utf8 tools/marker.py check` from the root after unpacking (AGENTS.md). Needs Pillow, armips,
mkpsxiso, the skill and the QA emulator. `build` in place of `check` just makes the disc and verifies readback.
Output is `build/mystic-ark_marker.cue`, separate from the identity build. The check rebuilds and verifies the
disc every time. It reuses the cold-boot proofs only when disc, debug scripts, marker driver, screenshots, logs
and written card still match. Use `check --fresh` to force new runs.

## Engine

- Original 5-pixel Latin glyphs plus a blank column, stored two per 12×14 cell. CLUT index **1** gives the game's
  dark ink. Index 6 is white. Page 0 remains intact for player input, numerals and symbols.
- `tools/latin.py` maps pairs to codes. 0x600–0xFFF encode left index 24–63 and right index 0–63 into the alphabet
  (high and low six bits). `tools/pairs.asm` replaces the EXE loop at 0x2C6A0–0x2C81B. It emits two sprites
  from page 2 cells 0–63, six pixels apart, with a transparent right half on each tile. Other codes still emit
  one full sprite. Bits 12–15 still select the CLUT. Verify hardware separately from PCSX-Redux.
- Other pairs use 691 precomposed cells across pages 1 and 2 (reserve 0x48D for the Back key). The production
  dictionary uses spare cells for frequent pairs, the marker forces the split path wherever possible.
  Count uncommon pairs across the **whole** translation before locking the alphabet. If too many, tune the
  two alphabet subsets, then extend the encoding if necessary. The marker corpus fits, English is untested.
- The original pool has 390 packets per frame. The renderer stops before crossing that bound. Check total
  sprites on busy screens in phase 8. No injected code in BSS or heap. armips runs with `-erroronwarning`.
- Pad odd runs to an even number with one space. Before a name or a pause an odd run ends in a half-width letter instead
  (code 0x380 + letter, `latin.HALF`), so no gap shows. `[name]` itself draws half-width too: `pairs.asm` hooks the
  interpreter at 0x37210 and adds 0x380 to codes below 0x80. Layout reserves the widest name (8 keys, 0x7EBD4). e003:0096–0098 supply the editable defaults. The English build
  writes them one code per letter (`layout.encode`, box `hero`): a pair code would be one key in the name field.
  `exe:a2e64` holds only 6 full cells. No direct xref found, so the measurement copies its marker EXE01 to
  0xC5A08 and exercises [name] in the interpreter. [wide] sets bit 11, the split flag, and occurs only in
  debug-room test messages: the English build drops it (`layout.pages`), so they show as ordinary text.
- e237:0194 points into e237:0193 after its third line. The English 0193 has its own three lines only
  (`layout.SHARED_SUFFIX`).

## Limits and identification

- `tools/insert.py` preserves slot order and count, shares exact duplicates, rebuilds part offsets and sector-aligns
  the outer archive. The test compares every other room part. Readback checks both files inside the raw BIN
  and follows all 8,823 slots in 120 blocks. Room e097 runs with 6,596 bytes of messages vs 3,288 originally.
- The system allocation at 0x2C480 is 0x8040 bytes. Text starts at +0x4040 and is cleared for 0x4000 bytes.
  Enforce that 16 KiB cap. The room slot at world+0x70F4 has stride 0x41F6C (0x1FF5C), with state at +0x40000.
  Cap each room at 256 KiB including its other parts. e091 (r00_29) already occupies 427,748 bytes and fails
  on warp on the original, so cap it at its existing size. All blocks also have a 15-bit offset constraint.
  The dialogue reader increments a byte at gp+0x792 until the terminator, even across pages. Limit to 255
  codes plus terminator. The longest live stress example spans three pages with 197 codes.
- 6,402 printable block slots get local numeric IDs, including duplicate slots. e411:0033/0034 use just two
  digits in one cell each. Blank, control-only and orphan data, character tests ending in AAAA and the e411
  keyboard arrays are outside the dialogue pool. The character tests retain their source codes, but kanji tiles
  are repurposed. No promise of Japanese display in the debug tables.
- The keyboard reads e411:0000–0023 modulo 24 at 0x7F0D8 and selects one code by column at 0x7EAE0.
  Keep ten cells per row and 0x40 for a skipped key. Rows 0–15 now show Latin input. Retain the special
  symbols and control keys on rows 16–23. The remaining e411 arrays beyond the prompts look like earlier
  layouts. No active reader found. The save title is an external BIOS field with a fixed 32-byte payload
  and terminator. The check reads the 16 full-width marker characters back from the game-written MCD at
  block 1 + 4. The BIOS manager itself was not toured.

## Measuring

`docs/boxes.tsv` uses 6-pixel units. Shots and the generated `text.tsv` live in `work/qa/marker/`.
`tools/debug/measure.lua` runs after warp.lua on cold boots. Each proof checks ink pixels, including a
positive and negative pixel comparison for every printable ASCII character and double spaces.

- **events** substitutes a short sequence after the first real room message. It drives all three lines, page
  waits, a player name, a portrait and the selection bar. Interpreter 0x36ED4 starts at (3,10) or (7,10)
  if flag 0x3E differs from 99. The tests at 0x370DC and 0x370F0 silently discard columns ≥24 and rows ≥13.
  Store English line and page breaks. In room part 2 the opcode runs 0x37 (message), 0x38 (selector),
  0x45 (portrait) identify variants. `variants()` is a linear scan, so branch-dependent cases need runtime QA.
  Use the smaller width for choices and any reused portrait lines. Keep the original number of options.
- `jp-over.tsv` records all 53 source rows that exceed a visible or reserved width, including debug lines,
  choices without a portrait and maximum player names. `boxes.py` gets the JP portion within the measured
  columns for those three dialogue groups and the entire English marker. There is no automatic word wrap.
  Check full English including variables, pages and concatenation in the production lint.
- **fields** seeds inventory flags 0x3D0–3D3, 0x400, 0x81. Triangle then three Downs and Circle give the item
  list and three-line description (0x59CE0, 0x59D2C). The extra list, ark and combine proofs place marker
  strings from the loaded system table in this same live window before sprite generation at the call-site
  coordinates (0x3851C, 0x5A82C, 0x5AD88, 0x38824, 0x597A8). They test the geometry. Retest those actual
  submenus and dynamic number insertions in the English build. **cards** uses two Downs and two Circles
  for the real card heading and details (0x6EFB8–0x6F0DC).
- **entry** uses Start then forces keyboard state 2 for the Back prompt. **save** uses the existing save
  command fixture. It shows stale background tiles in the upper panel even on the original disc.
  **load** uses Continue with the new card for a clean view of the slots and play time.
- Proofs sample each layout. They do not show every individual string, every room or pre-rendered graphics.
  The generated pair codes and font used by each build must stay together, including for the debug viewer.
