#!/usr/bin/env python3
"""Find GitLab merge request links in free text (a ClickUp task, a comment).

Usage: mr_links.py < text   -> one line per MR: <project_path>\t<iid>\t<canonical_url>
"""
import re
import sys

HOST = "git.services.iranpage.net"
MR_RE = re.compile(rf"https://{re.escape(HOST)}/([\w.-]+(?:/[\w.-]+)+)/-/merge_requests/(\d+)")


def extract_mr_links(text: str) -> list[tuple[str, int, str]]:
    """Return unique (project_path, iid, canonical_url) in first-seen order."""
    seen, found = set(), []
    for match in MR_RE.finditer(text):
        project, iid = match.group(1), int(match.group(2))
        if (project, iid) in seen:
            continue
        seen.add((project, iid))
        found.append((project, iid, f"https://{HOST}/{project}/-/merge_requests/{iid}"))
    return found


def main() -> None:
    for project, iid, url in extract_mr_links(sys.stdin.read()):
        print(f"{project}\t{iid}\t{url}")


if __name__ == "__main__":
    main()
