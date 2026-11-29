import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from deploy_action import decide, pick_job  # noqa: E402


class Decide(unittest.TestCase):
    def test_manual_plays(self):
        self.assertEqual(decide("manual", "a", "a"), "play")

    def test_failed_or_canceled_retries(self):
        self.assertEqual(decide("failed", "a", "a"), "retry")
        self.assertEqual(decide("canceled", "a", "a"), "retry")

    def test_started_jobs_are_left(self):
        for s in ("created", "pending", "running", "preparing", "waiting_for_resource", "scheduled"):
            self.assertEqual(decide(s, "a", "a"), "leave", s)

    def test_canceling_waits(self):
        self.assertEqual(decide("canceling", "a", "a"), "wait")

    def test_success_on_head_is_left(self):
        self.assertEqual(decide("success", "abc", "abc"), "leave")

    def test_success_on_old_sha_asks(self):
        self.assertEqual(decide("success", "old", "new"), "ask")

    def test_no_job_is_missing(self):
        self.assertEqual(decide(None, None, "h"), "missing")

    def test_pipeline_not_on_head_asks(self):
        for status in ("manual", "failed", "canceled", "running", "pending", "canceling"):
            self.assertEqual(decide(status, "old", "new"), "ask", status)

    def test_unknown_status_asks(self):
        self.assertEqual(decide("weird", "a", "a"), "ask")


class PickJob(unittest.TestCase):
    def test_picks_by_name(self):
        jobs = [{"id": 1, "name": "lint"}, {"id": 2, "name": "build_image"}]
        self.assertEqual(pick_job(jobs, "build_image")["id"], 2)

    def test_empty_is_none(self):
        self.assertIsNone(pick_job([], "deploy_stage"))

    def test_newest_retry_wins(self):
        jobs = [{"id": 5, "name": "deploy_stage"}, {"id": 9, "name": "deploy_stage"}]
        self.assertEqual(pick_job(jobs, "deploy_stage")["id"], 9)


class Cli(unittest.TestCase):
    def run_cli(self, jobs, name, pipeline_sha="a", head_sha="a"):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(jobs, f)
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "deploy_action.py"), "--jobs", f.name,
             "--job-name", name, "--pipeline-sha", pipeline_sha, "--head-sha", head_sha],
            capture_output=True, text=True,
        )

    def test_cli_play(self):
        run = self.run_cli([{"id": 4, "name": "deploy_stage", "status": "manual"}], "deploy_stage")
        self.assertEqual((run.returncode, run.stdout), (0, "play 4\n"))

    def test_cli_missing(self):
        run = self.run_cli([{"id": 4, "name": "lint", "status": "success"}], "deploy_stage")
        self.assertEqual((run.returncode, run.stdout), (0, "missing -\n"))


if __name__ == "__main__":
    unittest.main()
