#!/usr/bin/env python3
"""Build the GitLab `position` object that pins a discussion to new-file lines of an MR diff.

Usage: mr_position.py --mr mr.json --diffs diffs.json --path P --start N --end M [--side old]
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


def diff_lines(diff: str) -> tuple[dict[int, tuple[int, str]], dict[int, tuple[int, str]]]:
    """Map the lines a diff shows: new line -> (old line, kind) and old line -> (new line, kind).

    kind is "added", "removed" or "context". Split on "\n" only: code may hold U+2028 or a form feed.
    """
    new_side, old_side, old, new = {}, {}, None, None
    for raw in diff.split("\n"):
        hunk = HUNK_RE.match(raw)
        if hunk:
            old, new = int(hunk.group(1)), int(hunk.group(2))
            continue
        if old is None or raw == "" or raw.startswith("\\"):
            continue
        if raw.startswith("+"):
            new_side[new] = (old, "added")
            new += 1
        elif raw.startswith("-"):
            old_side[old] = (new, "removed")
            old += 1
        else:
            new_side[new] = (old, "context")
            old_side[old] = (new, "context")
            old += 1
            new += 1
    return new_side, old_side


def build_position(mr: dict, diffs: list[dict], path: str, start: int, end: int, side: str = "new") -> dict:
    """GitLab position for lines start..end of the new file (side="new") or of the old file (side="old")."""
    start, end = min(start, end), max(start, end)
    entry = next((d for d in diffs if path in (d.get("new_path"), d.get("old_path"))), None)
    if entry is None:
        raise LineNotInDiff(f"{path} is not in the diff")
    new_side, old_side = diff_lines(entry.get("diff", ""))
    shown = new_side if side == "new" else old_side
    outside = [n for n in range(start, end + 1) if n not in shown]
    if outside:
        raise LineNotInDiff(f"{path}:{outside[0]} ({side} side) is not in the diff")
    new_path = entry.get("new_path", path)
    file_hash = hashlib.sha1(new_path.encode()).hexdigest()

    def point(n: int) -> dict:
        other, kind = shown[n]
        old_line, new_line = (other, n) if side == "new" else (n, other)
        return {
            "line_code": f"{file_hash}_{old_line}_{new_line}",
            "type": {"added": "new", "removed": "old"}.get(kind),
            "old_line": None if kind == "added" else old_line,
            "new_line": None if kind == "removed" else new_line,
        }

    refs = mr["diff_refs"]
    last = point(end)
    position = {
        "position_type": "text",
        "base_sha": refs["base_sha"],
        "start_sha": refs["start_sha"],
        "head_sha": refs["head_sha"],
        "old_path": entry.get("old_path", path),
        "new_path": new_path,
        "line_range": {"start": point(start), "end": last},
    }
    for key in ("new_line", "old_line"):
        if last[key] is not None:
            position[key] = last[key]
    return position


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mr", required=True)
    parser.add_argument("--diffs", required=True)
    parser.add_argument("--path", required=True)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    parser.add_argument("--side", choices=("new", "old"), default="new",
                        help="old: lines of the old file, for a finding on a removed line")
    args = parser.parse_args()
    with open(args.mr, encoding="utf-8") as f:
        mr = json.load(f)
    with open(args.diffs, encoding="utf-8") as f:
        diffs = json.load(f)
    try:
        position = build_position(mr, diffs, args.path, args.start, args.end, args.side)
    except LineNotInDiff as error:
        print(error, file=sys.stderr)
        sys.exit(2)
    print(json.dumps(position))


if __name__ == "__main__":
    main()
