import json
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
    def run_doctor(self, level, *args, market=None):
        with tempfile.TemporaryDirectory() as d:
            stub = Path(d) / "glab"
            stub.write_text(STUB)
            stub.chmod(0o755)
            env = dict(os.environ, PATH=f"{d}:{os.environ['PATH']}", STUB_LEVEL=str(level),
                       RAVAND_MARKETPLACE_DIR=market or str(Path(d) / "no-marketplace"))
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

    def market_with_version(self, root, version):
        """A bare origin whose plugin.json has `version`, and a clone of it like Claude Code keeps."""
        git = lambda *a, cwd=root: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True)
        src = Path(root) / "src"
        (src / ".claude-plugin").mkdir(parents=True)
        (src / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "ravand", "version": version}))
        git("init", "-q", "-b", "main", str(src))
        git("add", ".", cwd=src)
        git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "v", cwd=src)
        git("clone", "-q", "--bare", str(src), str(Path(root) / "origin.git"))
        git("clone", "-q", str(Path(root) / "origin.git"), str(Path(root) / "market"))
        return str(Path(root) / "market")

    def installed_version(self):
        return json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]

    def test_newer_version_warns_with_update_steps(self):
        with tempfile.TemporaryDirectory() as root:
            market = self.market_with_version(root, "99.0.0")
            run = self.run_doctor(30, "nipoto/front-end/market", market=market)
        self.assertIn(f"WARN ravand {self.installed_version()}: version 99.0.0 is out", run.stdout)
        self.assertIn("/plugin update ravand@ravand", run.stdout)

    def test_same_version_is_latest(self):
        with tempfile.TemporaryDirectory() as root:
            market = self.market_with_version(root, self.installed_version())
            run = self.run_doctor(30, "nipoto/front-end/market", market=market)
        self.assertIn(f"OK ravand {self.installed_version()} (latest)", run.stdout)

    def test_no_marketplace_clone_shows_version(self):
        run = self.run_doctor(30, "nipoto/front-end/market")
        self.assertIn(f"OK ravand {self.installed_version()}\n", run.stdout)


if __name__ == "__main__":
    unittest.main()
