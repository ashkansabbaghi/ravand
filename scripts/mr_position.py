#!/usr/bin/env python3
"""Build the GitLab `position` object that pins a discussion to new-file lines of an MR diff.

Usage: mr_position.py --mr mr.json --diffs diffs.json --path P --start N --end M
  mr.json:    glab api projects/<p>/merge_requests/<iid>
  diffs.json: glab api --paginate projects/<p>/merge_requests/<iid>/diffs
Prints the position JSON. Exits 2 when a line is not in the diff: post a general MR note instead.
"""
import argparse
import hashlib
import json
import re
import sys

HUNK_RE = re.compile(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@")


class LineNotInDiff(Exception):
    pass


def new_lines(diff: str) -> dict[int, tuple[int, bool]]:
    """Map each new-file line shown in the diff to (old line, added?)."""
    lines, old, new = {}, None, None
    for raw in diff.splitlines():
        hunk = HUNK_RE.match(raw)
        if hunk:
            old, new = int(hunk.group(1)), int(hunk.group(2))
            continue
        if old is None or raw.startswith("\\"):
            continue
        if raw.startswith("+"):
            lines[new] = (old, True)
            new += 1
        elif raw.startswith("-"):
            old += 1
        else:
            lines[new] = (old, False)
            old += 1
            new += 1
    return lines


def build_position(mr: dict, diffs: list[dict], path: str, start: int, end: int) -> dict:
    if start > end:
        raise ValueError(f"start {start} is after end {end}")
    entry = next((d for d in diffs if d.get("new_path") == path), None)
    if entry is None:
        raise LineNotInDiff(f"{path} is not in the diff")
    shown = new_lines(entry.get("diff", ""))
    outside = [n for n in range(start, end + 1) if n not in shown]
    if outside:
        raise LineNotInDiff(f"{path}:{outside[0]} is not in the diff")
    file_hash = hashlib.sha1(path.encode()).hexdigest()

    def point(n: int) -> dict:
        old, added = shown[n]
        return {
            "line_code": f"{file_hash}_{old}_{n}",
            "type": "new" if added else "old",
            "old_line": None if added else old,
            "new_line": n,
        }

    refs = mr["diff_refs"]
    last = point(end)
    position = {
        "position_type": "text",
        "base_sha": refs["base_sha"],
        "start_sha": refs["start_sha"],
        "head_sha": refs["head_sha"],
        "old_path": entry.get("old_path", path),
        "new_path": path,
        "new_line": end,
        "line_range": {"start": point(start), "end": last},
    }
    if last["old_line"] is not None:
        position["old_line"] = last["old_line"]
    return position


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mr", required=True)
    parser.add_argument("--diffs", required=True)
    parser.add_argument("--path", required=True)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    args = parser.parse_args()
    with open(args.mr, encoding="utf-8") as f:
        mr = json.load(f)
    with open(args.diffs, encoding="utf-8") as f:
        diffs = json.load(f)
    try:
        position = build_position(mr, diffs, args.path, args.start, args.end)
    except LineNotInDiff as error:
        print(error, file=sys.stderr)
        sys.exit(2)
    print(json.dumps(position))


if __name__ == "__main__":
    main()
