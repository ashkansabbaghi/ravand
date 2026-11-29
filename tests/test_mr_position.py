import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from mr_position import LineNotInDiff, build_position  # noqa: E402

MR = {"diff_refs": {"base_sha": "b1", "start_sha": "s1", "head_sha": "h1"}}
DIFFS = [{"old_path": "src/a.vue", "new_path": "src/a.vue",
          "diff": "@@ -10,4 +10,5 @@\n   a\n-  b\n+  B\n+  C\n   d\n"}]
h = hashlib.sha1(b"src/a.vue").hexdigest()


class BuildPosition(unittest.TestCase):
    def test_added_range(self):
        p = build_position(MR, DIFFS, "src/a.vue", 11, 12)
        self.assertEqual(p["position_type"], "text")
        self.assertEqual((p["base_sha"], p["start_sha"], p["head_sha"]), ("b1", "s1", "h1"))
        self.assertEqual(p["new_path"], "src/a.vue")
        self.assertEqual(p["old_path"], "src/a.vue")
        self.assertEqual(p["new_line"], 12)
        self.assertIsNone(p.get("old_line"))
        self.assertEqual(p["line_range"]["start"], {"line_code": f"{h}_12_11", "type": "new", "old_line": None, "new_line": 11})
        self.assertEqual(p["line_range"]["end"], {"line_code": f"{h}_12_12", "type": "new", "old_line": None, "new_line": 12})

    def test_context_line(self):
        p = build_position(MR, DIFFS, "src/a.vue", 13, 13)
        self.assertEqual((p["new_line"], p["old_line"]), (13, 12))
        self.assertEqual(p["line_range"]["start"]["line_code"], f"{h}_12_13")
        self.assertIsNone(p["line_range"]["start"]["type"])  # GitLab's own UI sends null for unchanged lines

    def test_reversed_range_is_normalized(self):
        self.assertEqual(build_position(MR, DIFFS, "src/a.vue", 12, 11), build_position(MR, DIFFS, "src/a.vue", 11, 12))

    def test_unicode_line_separator_inside_code(self):
        diffs = [{"old_path": "x.js", "new_path": "x.js",
                  "diff": "@@ -1,2 +1,3 @@\n a\u2028b\n+C\n d\n"}]
        p = build_position(MR, diffs, "x.js", 2, 2)
        hx = hashlib.sha1(b"x.js").hexdigest()
        self.assertEqual(p["line_range"]["start"]["line_code"], f"{hx}_2_2")
        self.assertEqual(p["line_range"]["start"]["type"], "new")  # line 2 is the added "C"

    def test_removed_line_on_old_side(self):
        p = build_position(MR, DIFFS, "src/a.vue", 11, 11, side="old")
        self.assertEqual((p.get("new_line"), p["old_line"]), (None, 11))
        self.assertEqual(p["line_range"]["start"], {"line_code": f"{h}_11_11", "type": "old", "old_line": 11, "new_line": None})

    def test_old_side_unknown_line_raises(self):
        with self.assertRaises(LineNotInDiff):
            build_position(MR, DIFFS, "src/a.vue", 40, 40, side="old")

    def test_line_outside_hunk_raises(self):
        with self.assertRaises(LineNotInDiff):
            build_position(MR, DIFFS, "src/a.vue", 30, 30)

    def test_range_leaving_hunk_raises(self):
        with self.assertRaises(LineNotInDiff):
            build_position(MR, DIFFS, "src/a.vue", 12, 20)

    def test_unknown_path_raises(self):
        with self.assertRaises(LineNotInDiff):
            build_position(MR, DIFFS, "src/b.vue", 11, 11)

    def test_second_hunk_and_no_newline_marker(self):
        diffs = [{"old_path": "x.js", "new_path": "x.js",
                  "diff": "@@ -1,2 +1,2 @@\n-a\n+A\n b\n\\ No newline at end of file\n@@ -40,2 +40,3 @@\n c\n+D\n e\n"}]
        p = build_position(MR, diffs, "x.js", 41, 41)
        hx = hashlib.sha1(b"x.js").hexdigest()
        self.assertEqual(p["line_range"]["start"]["line_code"], f"{hx}_41_41")

    def test_cli_exit_code_2(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "mr.json").write_text(json.dumps(MR))
            (Path(d) / "diffs.json").write_text(json.dumps(DIFFS))
            run = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "mr_position.py"), "--mr", f"{d}/mr.json",
                 "--diffs", f"{d}/diffs.json", "--path", "src/a.vue", "--start", "30", "--end", "30"],
                capture_output=True, text=True,
            )
        self.assertEqual(run.returncode, 2)
        self.assertIn("not in the diff", run.stderr)

    def test_cli_prints_position(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "mr.json").write_text(json.dumps(MR))
            (Path(d) / "diffs.json").write_text(json.dumps(DIFFS))
            run = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "mr_position.py"), "--mr", f"{d}/mr.json",
                 "--diffs", f"{d}/diffs.json", "--path", "src/a.vue", "--start", "11", "--end", "12"],
                capture_output=True, text=True,
            )
        self.assertEqual(run.returncode, 0)
        self.assertEqual(json.loads(run.stdout)["new_line"], 12)


if __name__ == "__main__":
    unittest.main()
