"""One-command check (the pre-commit hook runs this): the text lint, every unit test in tests/ (the builds among
them), and docs/polish.md fully ticked. Exit code gates the commit."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEPS = (["tools/batches.py", "lint"], ["-m", "unittest", "discover", "-s", "tests", "-t", "."])
if "- [ ]" in (ROOT / "docs/polish.md").read_text(encoding="utf-8").split("\n\n", 2)[-1]:
    sys.exit("docs/polish.md has unticked notes")
for step in STEPS:
    r = subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT)
    if r.returncode:
        sys.exit(r.returncode)
