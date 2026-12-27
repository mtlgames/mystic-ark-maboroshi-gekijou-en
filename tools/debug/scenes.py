"""Write tools/debug/scenes.tsv (one row per room in DATA.BIN) and screens.tsv. Re-run after adding a scene.

Room id to DATA.BIN entry: 33 + 2 * (32 * major + minor) (docs/re/debug.md).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
import datbin  # noqa: E402

# name, task id the screen creates, frames
SCREENS = [("s_title", 105, 4600), ("s_continue", 127, 5200), ("s_theatre", 98, 5400),
           ("s_name", 49, 8200), ("s_intro", 100, 10800), ("c_r02_00", 109, 9500)]


# A warp into these dies with a game exception from any base state tried (theatre, new game, another room first);
# r04_30 stays black, even clicked through. Their strings show through viewer.lua.
BROKEN = {"r00_19", "r00_29", "r04_30"}
# black until its event is clicked through
CLICK = {"r03_16"}


def rooms():
    for path, _ in datbin.message_blocks():
        if len(path) > 1:
            major, minor = divmod((path[0] - 33) // 2, 32)
            assert 33 + 2 * (32 * major + minor) == path[0]
            yield path[0], f"r{major:02}_{minor:02}"


def main():
    all_rooms = list(rooms())
    assert len(all_rooms) == 119
    rows = [f"{'e_' if name in CLICK else ''}{name}\t{entry:#x}=0x1\n"
            for entry, name in all_rooms if name not in BROKEN]
    rows.append("m_r02_00\t0xa1=0x1\n")        # field menu
    rows.append("e_r04_04\t0x129=0x1\t18000\n")  # ending narration, epilogue, staff roll
    head = "# scene<TAB>room entry=1 (proof: the loaded room id, warp.lua)<TAB>frames\n"
    (HERE / "scenes.tsv").write_text(head + "".join(rows), encoding="utf-8", newline="\n")
    head = "# screen<TAB>task id=1 (proof: create_task with that id)<TAB>frames\n"
    (HERE / "screens.tsv").write_text(
        head + "".join(f"{n}\t{t:#x}=0x1\t{f}\n" for n, t, f in SCREENS), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
