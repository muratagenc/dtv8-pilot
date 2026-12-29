import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import sanitize_e1 as s


class Sanitize(unittest.TestCase):
    def test_paths_and_sidecar(self):
        t = s.clean_text("cd /tmp/claude-1000/s/123/scratchpad/e1work/p/x && cat /home/bob/a.txt")
        self.assertEqual(t, "cd <WORK>/p/x && cat <HOME>/a.txt")
        row = json.loads(s.clean_sidecar('{"key": "abc", "en": "x"}\n'))
        self.assertEqual(row, {"turn_hash": "abc", "en": "x"})

    def test_release_refused_on_leftovers(self):
        with tempfile.TemporaryDirectory() as d:
            raw = Path(d) / "raw"; raw.mkdir()
            (raw / "a.md").write_text("mail me: someone@example.org\n")
            sys.argv = ["x", d]
            self.assertEqual(s.main(), 1)
            self.assertFalse((Path(d) / "release" / "raw").exists())
            (raw / "a.md").write_text("ok /home/bob/x\n")
            self.assertEqual(s.main(), 0)
            self.assertIn("<HOME>/x", (Path(d) / "release/raw/a.md").read_text())


if __name__ == "__main__":
    unittest.main()
