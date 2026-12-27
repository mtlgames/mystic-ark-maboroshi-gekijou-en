# Mystic Ark: Maboroshi Gekijou - English translation v{VERSION}

Unofficial English fan translation of **Mystic Ark: Maboroshi Gekijou** (PlayStation, Enix, 1999, SLPM-86147).
This download holds a patch only: no game data, no pre-patched disc. You need your own dump of the Japanese game.

## What is translated

| Part | State |
|---|---|
| Story and room dialogue | English |
| Menus, items, cards, system messages | English |
| Text drawn as graphics (title, menus, act cards, signs, cutscene subtitles, credits) | English. A ring emblem over the Cathay palace doors is a design and stays |
| Name entry | English letters; the default hero name is "Akira" |

## Apply the patch

Base image (`.bin`, one MODE2/2352 track):

    {BASE}

Patched image:

    {PATCHED}

Apply the `.xdelta` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or xdelta3:

    xdelta3 -d -s "Mystic Ark - Maboroshi Gekijou (Japan).bin" MysticArkMaboroshiGekijou_EN_v{VERSION}.xdelta "Mystic Ark (English).bin"

Then make `Mystic Ark (English).cue` next to it, with these three lines:

    FILE "Mystic Ark (English).bin" BINARY
      TRACK 01 MODE2/2352
        INDEX 01 00:00:00

Start the game from a cold boot (or an in-game memory card save). Savestates made on the Japanese disc will show
garbled or Japanese text.

## Tested, and known limits

- Tested in the PCSX-Redux emulator only. Not tried on real hardware.
- A card match, two ending variants and a few rooms were not played through in testing; their text was checked in a
  text viewer.
- Some lines in the unused-looking rooms of the theatre hub can show small gaps.

## Credits

Translation and tools: Minh-Nhat Ton-That, with extensive AI assistance (Claude by Anthropic; OpenAI Codex for
reviews). Font licences: see `docs/fonts.md` in the source repository.

Source and bug reports: <https://github.com/mtlgames/mystic-ark-maboroshi-gekijou-en>

Support: <https://ko-fi.com/minhnhattonthat>

Mystic Ark: Maboroshi Gekijou is (c) Enix. This project is not affiliated with them. Do not share patched discs.
