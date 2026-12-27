"""Phase 8 tour: shoot every message, room and special screen of a disc, and make the sheets the reviewers read.

usage: python -X utf8 tools/tour.py [CASE..] [--jp] [--jobs N] [--list] [--resheet]

Cases: text_NNN (500 messages each in the string viewer, every page, text box at 2x), name_NNN (the messages with the
player's name, set to eight W), rMM_NN (a room, its events clicked
through), and the rows of SCREENS below. --jp tours the original disc instead (no text cases: the script reviews
compared those with the Japanese). Frames and logs: work/qa/run/CASE/ (run_jp/), sheets: work/qa/tour/CASE/
(tour_jp/). A case is skipped while the disc and the scripts it runs are unchanged. Also writes build/strings.tsv
(textcover.py) and build/text.tsv (qa_gate.py scope).

Rooms and text start from a theatre state made by a cold boot of the same disc (work/qa/base/), keyed by its hash.
Screens boot cold.
"""
import argparse
import hashlib
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/debug")]
import datbin  # noqa: E402
import layout  # noqa: E402
import scenes  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
from pool import run_cmd, run_pool  # noqa: E402

QA = ROOT / "work/qa"
EN = ROOT / "build/mystic-ark_en.cue"
JP = ROOT / "rom/Mystic Ark - Maboroshi Gekijou (Japan).cue"
DATA = ROOT / "work/build/tree/DATA.BIN"
CHUNK = 500  # a long run waits once for an emulator slot of the shared machine
BOX = "8,160,304,62"
THEATRE = "4000 -;6 start;200 -;6 start;200 -;6 left;40 -;6 circle"
# name: (warp.lua scene, frames, shoot every N frames, first frame of the sheet). All need the debugger hooks.
SCREENS = {
    "s_title": ("s_title", 4900, 100, 3600),
    "s_continue": ("s_continue", 5200, 60, 4400),
    "s_name": ("s_name", 8200, 100, 5600),
    "s_intro": ("s_intro", 26000, 120, 8000),
    "c_r02_00": ("c_r02_00", 12000, 120, 7600),
    "k_r03_04": ("k_r03_04", 7600, 60, 6900),
    "k_r04_00": ("k_r04_00", 7600, 60, 6900),
    "e_r04_04": ("e_r04_04", 18000, 120, 6000),
    "m_r02_00": ("m_r02_00", 9000, 120, 7600),
}

# Stress saves (tools/debug/stress.py): title > CONTINUE > the save, then the field menu's four lists (Use Card, Card
# List, Item List, Ark List), each scrolled `rows` steps and one entry opened. name: (save, rows per list)
LOAD = "4000 -;6 start;200 -;6 start;200 -;6 circle;500 -;6 circle;300 -;6 circle;600 -;6 circle;1500 -"
MENUS = {"menu_max": ("stress_max.mcd", (8, 17, 32, 9)), "menu_min": ("stress_min.mcd", (1, 1, 1, 1))}

# Cathay's rooms have lettering in the scenery: the same room at twice the size, panned past the screen's edges
ZOOMED = {f"z_r03_{n:02d}": f"r03_{n:02d}" for n in (3, 4, 5, 6, 7, 9, 10, 11)}
SPOTS = "{" + ",".join(f"{{{x},{y}}}" for y in (-20, 80, 180) for x in (-100, 40, 160, 280, 420)) + "}"


def menu_route(rows):
    steps = [LOAD]
    for k, n in enumerate(rows):
        steps += ["6 triangle;150 -", *["6 down;50 -"] * k, "6 circle;150 -", *["6 down;50 -"] * n, "6 circle;150 -",
                  *["6 cross;100 -"] * 4]
    return ";".join(steps)


def messages():
    """[(entry, slot, id, English, the first slot with the same codes, codes)] for every message the build translates."""
    codes, _ = layout.plan()
    english, first, out = {}, {}, []
    todo = list(layout.slots())
    for *_, row, _ in todo:
        english[row["id"]] = row["en"]
    for n, i, row, box in todo:
        en = row["en"] or english.get(row.get("same"), "")
        if box and en:
            key = tuple(layout.encode(en, box, codes))
            out.append((n, i, row["id"], en, first.setdefault(key, (n, i)), key))
    return out


def tables(msgs):
    (ROOT / "build/strings.tsv").write_text(
        "".join(f"{i}\t{n * 65536 + s:x}\n" for _, _, i, _, (n, s), _ in msgs), encoding="utf-8", newline="\n")
    (ROOT / "build/text.tsv").write_text(
        "id\ten\n" + "".join(f"{i}\t{en}\n" for _, _, i, en, *_ in msgs), encoding="utf-8", newline="\n")


def sha(*paths):
    h = hashlib.sha1()
    for p in paths:
        h.update(Path(p).read_bytes())
    return h.hexdigest()


def emu(cue, out, *args):
    return [sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", str(cue), "--out", str(out), *map(str, args)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", nargs="*")
    ap.add_argument("--jp", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--resheet", action="store_true", help="only draw the sheets again, from the frames of the last run")
    a = ap.parse_args()

    cue, tag = (JP, "_jp") if a.jp else (EN, "")
    lists = {}
    if not a.jp:
        msgs = messages()
        tables(msgs)
        todo = [m for m in msgs if m[4] == (m[0], m[1])]
        lists = {f"text_{k // CHUNK:03d}": todo[k:k + CHUNK] for k in range(0, len(todo), CHUNK)}
        named = [m for m in todo if "[name]" in m[3]]  # again with the longest, widest name
        lists |= {f"name_{k // CHUNK:03d}": named[k:k + CHUNK] for k in range(0, len(named), CHUNK)}
    rooms = {name: ("e_" + name, 6500, 100, 100) for _, name in scenes.rooms() if name not in scenes.BROKEN}
    cases = {**lists, **rooms, **SCREENS, **ZOOMED, **({} if a.jp else MENUS)}
    names = a.cases or list(cases)
    if a.list:
        print(*names, sep="\n")
        return 0
    if unknown := [n for n in names if n not in cases]:
        ap.error(f"unknown case: {unknown}")

    disc = sha(cue.with_suffix(".bin"))
    debug = ROOT / "tools/debug"
    lua = sha(debug / "warp.lua", debug / "viewer.lua", debug / "textlog.lua")
    base = QA / f"base/{disc[:12]}.sstate"
    if any(n not in SCREENS for n in names) and not base.exists():
        shutil.rmtree(QA / f"base/run{tag}", ignore_errors=True)
        subprocess.run(emu(cue, QA / f"base/run{tag}", "--route-str", THEATRE, "--frames", 5900, "--state-out", base),
                       check=True)
    # what the message window draws with: the EXE and the font
    engine = ""
    if lists:
        data = DATA.read_bytes()
        at, = struct.unpack_from("<I", data, 16 + 4 * 8)
        engine = hashlib.sha1(DATA.with_name("SLPM_861.47").read_bytes() + data[at:at + len(datbin.entry(8))]).hexdigest()

    def key(name):
        """A text case shows its own messages through the engine and nothing else of the disc; the rest, all of it."""
        if name in lists:
            return f"{lua} {engine} {hashlib.sha1(repr([m[:2] + m[5:] for m in lists[name]]).encode()).hexdigest()}"
        return f"{lua} {disc} {cases[name]}"

    def run(name):
        out, sheets = QA / f"run{tag}" / name, QA / f"tour{tag}" / name
        shutil.rmtree(sheets, ignore_errors=True)
        sheets.mkdir(parents=True)
        if a.resheet:
            return sheet(name, out, sheets)
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)
        hooks = ["--debugger", "--script", debug / "warp.lua"]
        if name in lists:
            todo = out / "list.txt"
            todo.write_text("".join(f"{n} {i}\n" for n, i, *_ in lists[name]), newline="\n")
            args = [*hooks, "--script", debug / "viewer.lua", "--state-in", base, "--var", "WARP_AT=60",
                    "--var", "SCENE='r01_00'", "--var", f"VIEW_LIST='{todo.as_posix()}'",
                    "--var", f"VIEW_DATA='{DATA.as_posix()}'", "--frames", 90000]
            args += ["--var", "VIEW_NAME='WWWWWWWW'"] if name.startswith("name_") else []
        elif name in ZOOMED:
            args = [*hooks[1:], "--script", debug / "zoom.lua", "--state-in", base, "--var", "WARP_AT=60",
                    "--var", f"SCENE='{ZOOMED[name]}'", "--var", "ZOOM=2", "--var", "ZOOM_AT=900", "--var",
                    f"SPOTS={SPOTS}", "--frames", 2000]
        elif name in MENUS:
            save, rows = MENUS[name]
            args = ["--sav", ROOT / "work/saves" / save, "--route-str", menu_route(rows), "--shot-every", 40]
        else:
            scene, frames, every, _ = cases[name]
            args = [*hooks, "--script", debug / "textlog.lua", "--var", f"SCENE='{scene}'", "--frames", frames,
                    "--shot-every", every]
            args += ["--state-in", base, "--var", "WARP_AT=60", "--var", "IDLE=1200"] if name in rooms else []
            for line in (debug / "screens.tsv").read_text(encoding="utf-8").splitlines():
                if line.startswith(scene + "\t"):
                    args += ["--var", "SCENE_FLAG=" + line.split("\t")[1].split("=")[0]]
        log = out.with_suffix(".out")
        if rc := run_cmd(emu(cue, out, *args), log, 1800):
            return rc
        return sheet(name, out, sheets)

    def sheet(name, out, sheets):
        said =(out / "log.txt").read_text(encoding="utf-8", errors="replace")
        if name in ZOOMED:
            shots = [out / f"zoom_{k}.png" for k in range(1, 16)]
            opts = ["--div", 1, "--cols", 2, "--max", 8]
        elif name in lists:
            # every message must have come up, and its first page been shot, or the case fails
            if "VIEW_DONE" not in said or said.count("\nTEXT ") + said.startswith("TEXT ") != len(lists[name]):
                return 90
            if len(list(out.glob("view_*_1.png"))) != len(lists[name]):
                return 92
            shots = [out / "view_*.png"]  # sheet.py expands it: 500 paths are too long for a Windows command line
            opts = ["--crop", BOX, "--zoom", 2, "--cols", 2, "--max", 24]
        else:
            if "SCENE_OK" not in said and name not in MENUS:
                return 91
            first = 4400 if name in MENUS else cases[name][3]
            shots = [p for p in sorted(out.glob("f[0-9]*.png")) if int(p.stem[1:]) >= first]
            # rooms: a new view or window counts, a line typing out doesn't (the text cases show every line).
            # Sheets over 1300 px wide come out too small to read: four columns, or two beside the original's sheet
            # (vqa.py --jp, for the screens)
            opts = (["--div", 1, "--cols", 4, "--max", 16, "--changed", 0.15] if name in rooms else
                    ["--div", 1, "--cols", 2, "--max", 8, "--changed", 0.02])
            if name in MENUS:
                opts = ["--zoom", 2, "--cols", 3, "--max", 12, "--changed", 0.01]
        cmd = [sys.executable, "-X", "utf8", f"{SCRIPTS}/sheet.py", *map(str, shots), *map(str, opts),
               "--out", str(sheets / "sheet.png")]
        return run_cmd(cmd, out / "sheet.out", 300)

    if a.resheet:
        names = [n for n in names if (QA / f"run{tag}" / n / "done").exists()]
    results = run_pool(names, run, workers=a.jobs, key=None if a.resheet else key,
                       marker=lambda n: QA / f"run{tag}" / n / "done")
    for n, r in results.items():
        if r == "skipped" and n in lists:  # the same inputs draw the same sheets on this disc: qa_gate.py goes by the date
            for sheet in (QA / f"tour{tag}" / n).glob("*.png"):
                sheet.touch()
    bad = {n: r for n, r in results.items() if r.startswith("FAIL")}
    print(f"{len(results)} cases, {sum(r == 'skipped' for r in results.values())} unchanged, {len(bad)} failed")
    for n, r in bad.items():
        print(f"{n}\t{r}\tsee work/qa/run{tag}/{n}.out")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
