# Mystic Ark: Maboroshi Gekijou English translation

Unofficial English fan translation of **Mystic Ark: Maboroshi Gekijou** (PlayStation, Enix, 1999): the source text and
tools that build the patch.

**Just want to play?** Get the patch from [Releases](../../releases); its README says how to apply it. This repository
holds no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | State |
|---|---|
| Story and room dialogue, menus, items, cards, system messages | English |
| Text drawn as graphics (title, menus, act cards, signs, cutscene subtitles, credits) | English; a ring emblem over the Cathay palace doors is a design and stays |
| Name entry | English letters; the default hero name is "Akira" |

Tested in PCSX-Redux only, not on real hardware. See `docs/status.md` for what was not played through.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | Test suite. |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched disc

Needs Python 3.12+ and your own dump of the Japanese game (SLPM-86147), as `.bin` + `.cue`.

```sh
git clone https://github.com/mtlgames/mystic-ark-maboroshi-gekijou-en
cd mystic-ark-maboroshi-gekijou-en
# copy your dump to: rom/Mystic Ark - Maboroshi Gekijou (Japan).bin (and .cue)
#   (116551008 bytes, SHA-1 50c85bc55c2049c5e1eca472d418791665823599; the build refuses any other dump)
python -X utf8 tools/build.py                          # -> build/mystic-ark_en.bin
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Enix's and is included only so
the translation can be checked against it. Mystic Ark: Maboroshi Gekijou is (c) Enix; this project is not affiliated
with them. Do not share patched discs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
