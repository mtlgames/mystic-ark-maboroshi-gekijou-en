"""Identity build: unpack and repack the disc with no edits gives the dump back, byte for byte."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import build


class Identity(unittest.TestCase):
    def test_repack_is_byte_identical(self):
        (ROOT / "work").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=ROOT / "work") as tmp:
            out = build.build(Path(tmp) / "disc", Path(tmp) / "out.bin")
            with open(out, "rb") as f:
                got = hashlib.file_digest(f, "sha1").hexdigest()
        want = [line.split()[0] for line in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines()
                if line.strip().endswith(".bin")]
        self.assertEqual([got], want)


if __name__ == "__main__":
    unittest.main()
