"""Write the stress saves work/saves/stress_max.mcd and stress_min.mcd (phase 8): save.lua fills the inventory in RAM and
the game writes the card. max: the 32 widest item names (weapons included), eight Arks at trust 100, 16 cards, an
eight-letter name in the widest glyph. min: one of each, trust 1, a one-letter name.

usage: python -X utf8 tools/debug/stress.py [max|min]
"""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import extract  # noqa: E402
import layout  # noqa: E402
from skill import SCRIPTS  # noqa: E402

WEAPONS = [3, 4]  # Iron Sword, Arkblade: item id = message id - 384


def widest(count):
    names = {int(r["id"][5:]) - 384: r["en"] for r in extract.load(extract.SCRIPT / "e003.json")
             if r["id"][5:].isdigit() and 416 <= int(r["id"][5:]) < 544 and r["en"]}
    return sorted(names, key=lambda i: (-layout.width(names[i]), i))[:count]


def lua(values):
    return "{" + ",".join(map(str, values)) + "}"


def cases():
    # numbers go up to 8: the game has no digit for a 9
    card = [0x10000 | k % 8 << 12 | (k * 3 % 8 + 1) << 8 | (k % 5 + 1) << 4 for k in range(16)]
    return {"max": dict(NAME="'WWWWWWWW'", ITEMS=lua(WEAPONS + widest(30)), CARDS=lua(card), ARKS=8, ARK=2, TRUST=100),
            "min": dict(NAME="'i'", ITEMS=lua(widest(1)), CARDS=lua(card[:1]), ARKS=1, ARK=1, TRUST=1)}


def write(case, values):
    out = ROOT / f"work/qa/stress_{case}"
    shutil.rmtree(out, ignore_errors=True)
    cmd = [sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", "build/mystic-ark_en.cue", "--out", str(out), "--debugger",
           "--script", "tools/debug/warp.lua", "--script", "tools/debug/save.lua", "--frames", "11000", "--var",
           "SCENE='r02_00'", "--var", "STRESS=1", *(x for k, v in values.items() for x in ("--var", f"{k}={v}"))]
    subprocess.run(cmd, cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    card = ROOT / f"work/saves/stress_{case}.mcd"
    shutil.copy(out / "memcard1.mcd", card)
    assert "ミ".encode("cp932") not in card.read_bytes()[8192:8240] and card.read_bytes()[8192:8194] == b"SC", "no save"
    return card


if __name__ == "__main__":
    todo = [(c, v) for c, v in cases().items() if c in (sys.argv[1:] or cases())]
    with ThreadPoolExecutor(2) as pool:
        for path in pool.map(lambda c: write(*c), todo):
            print(path)
