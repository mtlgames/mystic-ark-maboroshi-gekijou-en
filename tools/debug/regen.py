"""Phase 2 check: reach every scene in scenes.tsv and screens.tsv from a cold boot.

usage: python -X utf8 tools/debug/regen.py [--rom CUE] [--jobs N]
Proven scenes are skipped (--resume) while the ROM, warp.lua and the row are unchanged.
States and proof shots: work/states/.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rom", default="rom/Mystic Ark - Maboroshi Gekijou (Japan).cue")
    ap.add_argument("--jobs", default="4")
    a = ap.parse_args()
    fixture = ROOT / "work/saves/r02_00.mcd"  # game-written save for --sav-cases (not committed: has game art)
    if not fixture.exists():
        out = ROOT / "work/qa/save"
        subprocess.check_call(
            [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), a.rom, "--out", str(out),
             "--debugger", "--script", "tools/debug/warp.lua", "--script", "tools/debug/save.lua",
             "--var", "SCENE='r02_00'", "--frames", "11000", "--timeout", "1800"], cwd=ROOT)
        fixture.parent.mkdir(parents=True, exist_ok=True)
        fixture.write_bytes((out / "memcard1.mcd").read_bytes())
    failed = 0
    for tsv, extra in (("screens.tsv", ["--debugger"] + SAV), ("scenes.tsv", [])):
        failed |= subprocess.call(
            [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/scene_states.py"), "regen",
             f"tools/debug/{tsv}", "--rom", a.rom, "--warp", "tools/debug/warp.lua", "--out", "work/states",
             "--frames", "8400", "--jobs", a.jobs, "--resume"] + extra, cwd=ROOT)
    return failed

# title > CONTINUE > first slot > yes > OK; a loaded save asks for the hub room (00/22 at 0x1473CA)
SAV = ["--sav-cases", "work/saves/*.mcd", "--sav-flag", "0x1473CA=0x16",
       "--sav-route", "4000 -;6 start;200 -;6 start;200 -;6 circle;500 -;6 circle;300 -;6 circle;600 -;6 circle;1500 -"]


if __name__ == "__main__":
    sys.exit(main())
