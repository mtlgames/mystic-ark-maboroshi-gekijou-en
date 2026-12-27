"""The dump guard accepts the listed dump and refuses a changed or missing one."""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import check_rom


class CheckRom(unittest.TestCase):
    def listing(self, digest, name):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "rom.sha1"
        path.write_text(f"# comment\n{digest}  {name}\n", encoding="utf-8")
        return path

    def test_right_file_passes(self):
        digest = hashlib.sha1((ROOT / "LICENSE").read_bytes()).hexdigest()
        check_rom.check(self.listing(digest, "LICENSE"))

    def test_wrong_hash_and_missing_file_refused(self):
        for digest, name in (("0" * 40, "LICENSE"), ("0" * 40, "rom/no-such-file")):
            with self.assertRaises(SystemExit):
                check_rom.check(self.listing(digest, name))


if __name__ == "__main__":
    unittest.main()
