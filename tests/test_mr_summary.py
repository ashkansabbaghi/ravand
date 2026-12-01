import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from mr_summary import discussion_lines, list_lines, mr_lines  # noqa: E402

URL = "https://git.services.iranpage.net/nipoto/front-end/market/-/merge_requests/12"
MR = {
    "iid": 12, "state": "opened", "draft": True, "title": "fix(chart): load older candles",
    "source_branch": "fix/x", "target_branch": "develop", "sha": "aaa",
    "diff_refs": {"base_sha": "bbb", "start_sha": "ccc", "head_sha": "aaa"},
    "author": {"username": "dev"}, "assignees": [{"username": "dev"}], "reviewers": [{"username": "lead"}],
    "labels": ["front-end"], "has_conflicts": False, "detailed_merge_status": "draft_status",
    "web_url": URL, "description": "Task: link\n\n- one",
    "_links": {"self": "noise"},
}
DISCUSSIONS = [
    {"id": "d1", "notes": [{"system": True, "body": "added 1 commit", "author": {"username": "dev"}}]},
    {"id": "d2", "notes": [
        {"body": "old fix", "author": {"username": "lead"}, "created_at": "2026-11-29T10:00:00Z",
         "resolvable": True, "resolved": True, "position": {"new_path": "a.js", "new_line": 3}},
    ]},
    {"id": "d3", "notes": [
        {"body": "null price breaks\nthe chart", "author": {"username": "lead"}, "created_at": "2026-11-30T10:00:00Z",
         "resolvable": True, "resolved": False, "position": {"new_path": "src/Chart.vue", "new_line": 42}},
        {"body": "done", "author": {"username": "dev"}, "created_at": "2026-11-30T11:00:00Z",
         "resolvable": True, "resolved": False},
    ]},
    {"id": "d4", "notes": [{"body": "LGTM", "author": {"username": "qa"}, "created_at": "2026-11-30T12:00:00Z"}]},
    {"id": "d5", "notes": [
        {"body": "removed guard", "author": {"username": "lead"}, "created_at": "2026-11-30T13:00:00Z",
         "resolvable": True, "resolved": False, "position": {"old_path": "b.js", "old_line": 7, "new_line": None}},
    ]},
]


class MrSummary(unittest.TestCase):
    def test_mr_lines(self):
        text = "\n".join(mr_lines(MR))
        self.assertIn("MR !12 nipoto/front-end/market | opened | draft", text)
        self.assertIn("branches: fix/x -> develop", text)
        self.assertIn("head aaa", text)
        self.assertIn("reviewers: @lead", text)
        self.assertIn("  - one", text)
        self.assertNotIn("noise", text)

    def test_discussions_order_and_system_notes(self):
        lines = discussion_lines(DISCUSSIONS)
        self.assertEqual(lines[0], "threads: 2 open, 1 resolved, 1 plain notes (system notes dropped)")
        self.assertTrue(lines[1].startswith("[open] discussion d3 | @lead | 2026-11-30 | src/Chart.vue:42"))
        self.assertIn("  the chart", lines[1])
        self.assertIn("  > @dev (2026-11-30):\n    done", lines[1])
        self.assertIn("b.js:7 (old side)", lines[2])
        self.assertTrue(lines[3].startswith("[resolved] discussion d2"))
        self.assertTrue(lines[4].startswith("[note] discussion d4"))
        self.assertNotIn("added 1 commit", "\n".join(lines))

    def test_open_only(self):
        lines = discussion_lines(DISCUSSIONS, open_only=True)
        self.assertEqual([line.split(" | ")[0] for line in lines[1:]], ["[open] discussion d3", "[open] discussion d5"])

    def test_list_lines(self):
        self.assertEqual(
            list_lines([MR]),
            [f"nipoto/front-end/market\t12\topened\tdraft\tfix/x -> develop\tfix(chart): load older candles\t{URL}"],
        )

    def test_cli_reads_stdin_and_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            disc = Path(tmp) / "discussions.json"
            disc.write_text(json.dumps(DISCUSSIONS), encoding="utf-8")
            run = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "mr_summary.py"), "--mr", "-", "--discussions", str(disc), "--open-only"],
                input=json.dumps(MR), capture_output=True, text=True,
            )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("[open] discussion d3", run.stdout)
        self.assertNotIn("[resolved]", run.stdout)


if __name__ == "__main__":
    unittest.main()
