import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from mr_links import extract_mr_links  # noqa: E402

H = "https://git.services.iranpage.net"
MARKET = f"{H}/nipoto/front-end/market/-/merge_requests"


class ExtractMrLinks(unittest.TestCase):
    def test_markdown_and_bare_dedup(self):
        t = f"[MR !12]({MARKET}/12) و {MARKET}/12."
        self.assertEqual(extract_mr_links(t), [("nipoto/front-end/market", 12, f"{MARKET}/12")])

    def test_suffix_normalized(self):
        t = f"see {MARKET}/54/diffs#note_1 please"
        self.assertEqual(extract_mr_links(t), [("nipoto/front-end/market", 54, f"{MARKET}/54")])

    def test_other_hosts_ignored(self):
        self.assertEqual(extract_mr_links("https://gitlab.com/a/b/-/merge_requests/3"), [])

    def test_order_preserved(self):
        web = f"{H}/nipoto/front-end/website/-/merge_requests/7"
        t = f"{web} then {MARKET}/3 then {web}"
        self.assertEqual(
            [(p, i) for p, i, _ in extract_mr_links(t)],
            [("nipoto/front-end/website", 7), ("nipoto/front-end/market", 3)],
        )

    def test_cli_prints_tsv(self):
        run = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "mr_links.py")],
            input=f"x {MARKET}/9 y", capture_output=True, text=True,
        )
        self.assertEqual(run.returncode, 0)
        self.assertEqual(run.stdout, f"nipoto/front-end/market\t9\t{MARKET}/9\n")


if __name__ == "__main__":
    unittest.main()
