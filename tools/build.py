"""Build build/mystic-ark_en.bin + .cue from the dump in rom/: check it, unpack (dumpsxiso), repack (mkpsxiso).

With no patch callback the repack is byte-identical to the dump (tests/test_identity.py)."""
import shutil
import subprocess
from pathlib import Path

import check_rom

ROOT = Path(__file__).resolve().parents[1]
CUE = ROOT / "rom" / "Mystic Ark - Maboroshi Gekijou (Japan).cue"
MKPSXISO = ROOT / "tools" / "mkpsxiso" / "mkpsxiso-2.30-win64"
WORK = ROOT / "work" / "build"
OUT = ROOT / "build" / "mystic-ark_en.bin"


def run(exe, *args):
    r = subprocess.run([MKPSXISO / exe, *args], cwd=ROOT, capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise SystemExit(f"{exe} failed ({r.returncode}):\n{r.stdout}{r.stderr}")


def build(work=WORK, out=OUT, patch=None):
    check_rom.check()
    shutil.rmtree(work, ignore_errors=True)  # a stale or patched tree must never reach the image
    work.mkdir(parents=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    run("dumpsxiso.exe", "-x", work / "tree", "-s", work / "layout.xml", CUE)
    if patch:
        patch(work / "tree")
    run("mkpsxiso.exe", "-y", "-o", out, "-c", out.with_suffix(".cue"), work / "layout.xml")
    return out


if __name__ == "__main__":
    print(build())
