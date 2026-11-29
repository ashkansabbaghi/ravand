import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUB = """#!/usr/bin/env bash
case "$*" in
  "api user") echo '{"username": "dev", "id": 7}' ;;
  *personal_access_tokens/self*) echo '{"scopes": ["api"]}' ;;
  *members/all/7*) echo "{\\"access_level\\": $STUB_LEVEL}" ;;
  *) echo '{}' ;;
esac
"""


class Doctor(unittest.TestCase):
    def run_doctor(self, level, *args):
        with tempfile.TemporaryDirectory() as d:
            stub = Path(d) / "glab"
            stub.write_text(STUB)
            stub.chmod(0o755)
            env = dict(os.environ, PATH=f"{d}:{os.environ['PATH']}", STUB_LEVEL=str(level))
            return subprocess.run(["bash", str(ROOT / "scripts" / "doctor.sh"), *args],
                                  capture_output=True, text=True, env=env, cwd=d)

    def test_developer_role_is_ok(self):
        run = self.run_doctor(30, "nipoto/front-end/market")
        self.assertIn("OK gitlab role 30 in nipoto/front-end/market", run.stdout)

    def test_reporter_role_warns(self):
        run = self.run_doctor(20, "nipoto/front-end/market")
        self.assertIn("WARN gitlab role 20 in nipoto/front-end/market", run.stdout)

    def test_no_project_says_how_to_check(self):
        run = self.run_doctor(30)
        self.assertIn("WARN gitlab role", run.stdout)
        self.assertEqual(run.returncode, 0)


if __name__ == "__main__":
    unittest.main()
