import glob
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "CHANGELOG.md",
    "scripts/mr_links.py",
    "scripts/deploy_action.py",
    "scripts/mr_position.py",
    "references/principles.md",
    "references/severity.md",
    "references/quick-review.md",
    "references/browser-test.md",
    "scripts/mr_summary.py",
    "references/gitlab.md",
    "references/clickup.md",
    "references/team.md",
    "references/statuses.md",
    "references/stages.md",
    "references/templates/mr-description.md",
    "references/templates/mr-comments.md",
    "references/templates/clickup-mr-opened.md",
    "references/templates/clickup-questions.md",
    "references/templates/review-report.md",
    "references/templates/mr-inline-comment.md",
    "references/templates/clickup-review-changes.md",
    "references/templates/clickup-review-approved.md",
    "references/templates/clickup-unrelated-task.md",
    "scripts/doctor.sh",
    "skills/ravand-doctor/SKILL.md",
    "skills/review-mr/SKILL.md",
    "skills/start-task/SKILL.md",
]
OWNED = ["skills", "references", "scripts"]
PERSONAL = ["94689521", "68489471", "Kian", "kian", "ashkan", "Naser", "naser", "Sama", "Ahmad", "Kamran"]
PERSONAL_FA = re.compile(r"(?<![\u0600-\u06FF])(کیان|ناصر|سما|احمد|کامران)(?![\u0600-\u06FF])")
BANNED = ["finish-task", "ready-for-test", "ashkan-review", "product-update", "test on stage"]
RULES: dict[str, list[str]] = {
    "skills/review-mr/SKILL.md": ["expand_statuses", "clickup_get_task_comments", "head_sha",
                                  "ready (planned)", "ready for QC", "AskUserQuestion", "mr_position.py",
                                  "deploy_action.py", "--detach", "not reviewed in this round",
                                  "user_has_approved", "glab repo clone", "references/quick-review.md",
                                  "references/browser-test.md", "mr_summary.py", "/clear"],
    "skills/ravand-doctor/SKILL.md": ["../../references/clickup.md", "doctor.sh <group/project>"],
    "skills/start-task/SKILL.md": ["expand_statuses", "clickup_get_task_comments", "--draft", "git add -A",
                                   "in review", "in progress", "AskUserQuestion", "resolve",
                                   "before the «MR opened» comment", "### 🔁", "Reply to the user in Persian",
                                   "با تأیید، کامنت سؤال‌ها", "## 7b. Quick review", "references/quick-review.md",
                                   "<scratch>/criteria.md", "references/browser-test.md",
                                   "mr_summary.py", "/clear", '`model: "sonnet"`',
                                   '`model: "opus"`', '`effort: "high"`', "«Watch mode»", "## 7c. Show the change",
                                   "«Show mode»", "«Runtime check»", "origin/<base>` in a separate worktree"],
    "references/browser-test.md": ["## Watch mode", "headless: false", "PID", "## Runtime check",
                                   "## Show mode", "WebSocket", "صفحه‌ی باز", "خطای اجرا"],
    "README.md": ["## نسخه‌ها و به‌روزرسانی", "/plugin marketplace update ravand", "/plugin update ravand@ravand"],
    "scripts/doctor.sh": ["RAVAND_MARKETPLACE_DIR", "/plugin update ravand@ravand"],
    "references/templates/clickup-mr-opened.md": ["### 🔁 تغییرات ریویو اعمال شد"],
    "references/principles.md": ["## Token economy", "tail -n 40"],
    "references/gitlab.md": ["mr_summary.py --list -", "user_has_approved", "sha=<reviewed head_sha>", "--detach"],
    "references/clickup.md": ["repost once", "Reads allow only", "all the reads of one step in one call"],
    "references/templates/clickup-review-changes.md": ["| 🔖 بررسی شده روی |"],
    "references/templates/clickup-review-approved.md": ["| 🔖 بررسی شده روی |", "بدون جاب deploy"],
}

REF_RE = re.compile(r"(references|scripts)/[\w./-]+\.(md|py|sh)")
PLACEHOLDER_RE = re.compile(r"@\{([\w:-]+)\}")
FENCE_RE = re.compile(r"^```text\n(.*?)^```", re.S | re.M)


def owned_files():
    for top in OWNED:
        base = ROOT / top
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                yield path


def read(path):
    return path.read_text(encoding="utf-8")


def frontmatter(text):
    """Return {'name': ..., 'description': ...} from a SKILL.md, stdlib only."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    fields, key = {}, None
    for line in lines[1:end]:
        match = re.match(r"^([\w-]+):\s*(.*)$", line)
        if match:
            key, value = match.group(1), match.group(2).strip()
            fields[key] = "" if value in (">-", ">", "|", "|-") else value.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def team_roles():
    team = ROOT / "references" / "team.md"
    if not team.exists():
        return set()
    roles = set()
    for line in read(team).splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and cells and cells[0] not in ("role", "") and not set(cells[0]) <= set("-: "):
            roles.add(cells[0])
    return roles


def persian_checker():
    pattern = str(Path.home() / ".claude" / "plugins" / "**" / "persian-voice" / "**" / "check_persian.py")
    found = sorted(glob.glob(pattern, recursive=True))
    return found[0] if found else None


class PluginStructure(unittest.TestCase):
    def test_required_files_exist(self):
        missing = [p for p in REQUIRED if not (ROOT / p).exists()]
        self.assertEqual(missing, [])

    def test_manifest(self):
        manifest = json.loads(read(ROOT / ".claude-plugin" / "plugin.json"))
        self.assertEqual(manifest["name"], "ravand")
        self.assertTrue(manifest.get("description", "").strip())

    def test_version_matches_changelog(self):
        version = json.loads(read(ROOT / ".claude-plugin" / "plugin.json")).get("version", "")
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        entries = re.findall(r"^## نسخه‌ی (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)$", read(ROOT / "CHANGELOG.md"), re.M)
        self.assertTrue(entries, "CHANGELOG.md has no «## نسخه‌ی x.y.z (YYYY-MM-DD)» heading")
        self.assertEqual(entries[0][0], version, "bump plugin.json and add the CHANGELOG entry together")
        numbers = [tuple(map(int, v.split("."))) for v, _ in entries]
        self.assertEqual(numbers, sorted(numbers, reverse=True), "CHANGELOG entries must go newest first")

    def test_skill_frontmatter(self):
        for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
            fields = frontmatter(read(skill))
            self.assertEqual(fields.get("name"), skill.parent.name, skill)
            self.assertTrue(0 < len(fields.get("description", "")) <= 1024, skill)

    def test_referenced_files_exist(self):
        sources = list((ROOT / "skills").glob("*/SKILL.md")) + list((ROOT / "references").rglob("*.md"))
        missing = []
        for source in sources:
            for match in REF_RE.finditer(read(source)):
                if not (ROOT / match.group(0)).exists():
                    missing.append(f"{source.relative_to(ROOT)} -> {match.group(0)}")
        self.assertEqual(missing, [])

    def test_personal_only_in_team(self):
        team = ROOT / "references" / "team.md"
        hits = [
            f"{path.relative_to(ROOT)}: {word}"
            for path in owned_files()
            if path != team
            for word in PERSONAL
            if word in read(path)
        ]
        hits += [f"{p.relative_to(ROOT)}: {m}" for p in owned_files() if p != team for m in PERSONAL_FA.findall(read(p))]
        self.assertEqual(hits, [])

    def test_no_home_paths(self):
        hits = [
            str(p.relative_to(ROOT))
            for p in sorted(ROOT.rglob("*"))
            if p.is_file() and p != Path(__file__).resolve() and ".git" not in p.parts
            and "__pycache__" not in p.parts and "/home/" in p.read_text("utf-8", "ignore")
        ]
        self.assertEqual(hits, [])

    def test_no_banned_strings(self):
        hits = [f"{p.relative_to(ROOT)}: {w}" for p in owned_files() for w in BANNED if w in read(p)]
        self.assertEqual(hits, [])

    def test_mention_placeholders(self):
        allowed = team_roles() | {"developer", "backend"}
        bad = [
            f"{t.relative_to(ROOT)}: @{{{name}}}"
            for t in sorted((ROOT / "references" / "templates").glob("*.md"))
            for name in PLACEHOLDER_RE.findall(read(t))
            if name not in allowed
        ]
        self.assertEqual(bad, [])

    def test_templates_persian(self):
        checker = persian_checker()
        if not checker:
            self.skipTest("persian-voice check_persian.py not installed")
        failures = []
        for template in sorted((ROOT / "references" / "templates").glob("*.md")):
            for block in FENCE_RE.findall(read(template)):
                run = subprocess.run(["python3", checker], input=block, capture_output=True, text=True)
                if run.returncode != 0:
                    failures.append(f"{template.name}:\n{run.stdout}")
        self.assertEqual(failures, [], "\n".join(failures))

    def test_skill_rules_present(self):
        missing = [
            f"{path}: {rule}"
            for path, rules in RULES.items()
            for rule in rules
            if rule not in read(ROOT / path)
        ]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
