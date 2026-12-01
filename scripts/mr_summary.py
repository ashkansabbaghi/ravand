#!/usr/bin/env python3
"""Short text views of GitLab MR JSON, so the raw JSON never enters the session.

Usage:
  mr_summary.py --mr mr.json [--discussions discussions.json] [--open-only]
      one MR: state, branches, shas, people and description, then its threads.
      System notes ("added 1 commit", "changed the description") are dropped.
  mr_summary.py --list mrs.json
      a JSON array of MRs (the global search), one line per MR:
      <project>\t<iid>\t<state>\t<draft|ready>\t<source> -> <target>\t<title>\t<url>

A path of "-" reads standard input.
"""
import argparse
import json
import sys


def load(path):
    if path == "-":
        return json.load(sys.stdin)
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def project_path(mr: dict) -> str:
    url = mr.get("web_url") or ""
    if "/-/merge_requests/" in url:
        return url.split("://", 1)[-1].split("/", 1)[-1].split("/-/merge_requests/")[0]
    return str(mr.get("project_id", "?"))


def users(items) -> str:
    names = ["@" + item["username"] for item in items or [] if item and item.get("username")]
    return ", ".join(names) or "-"


def indent(text, prefix="  ") -> str:
    return "\n".join(prefix + line if line.strip() else "" for line in (text or "").strip().splitlines())


def day(note: dict) -> str:
    return (note.get("created_at") or "")[:10]


def mr_lines(mr: dict) -> list[str]:
    refs = mr.get("diff_refs") or {}
    merge_status = mr.get("detailed_merge_status") or mr.get("merge_status") or "-"
    return [
        f"MR !{mr.get('iid')} {project_path(mr)} | {mr.get('state')} | {'draft' if mr.get('draft') else 'ready'}",
        f"title: {mr.get('title', '')}",
        f"branches: {mr.get('source_branch')} -> {mr.get('target_branch')}",
        f"sha: {mr.get('sha')} | diff_refs: base {refs.get('base_sha')}, start {refs.get('start_sha')}, head {refs.get('head_sha')}",
        f"author: {users([mr.get('author')])} | assignees: {users(mr.get('assignees'))} | reviewers: {users(mr.get('reviewers'))}",
        f"labels: {', '.join(mr.get('labels') or []) or '-'} | conflicts: {'yes' if mr.get('has_conflicts') else 'no'} | merge status: {merge_status}",
        f"url: {mr.get('web_url', '')}",
        "description:",
        indent(mr.get("description")) or "  (empty)",
    ]


def location(note: dict) -> str:
    pos = note.get("position") or {}
    if pos.get("new_line"):
        return f"{pos.get('new_path')}:{pos['new_line']}"
    if pos.get("old_line"):
        return f"{pos.get('old_path')}:{pos['old_line']} (old side)"
    return pos.get("new_path") or ""


def thread_state(notes: list[dict]) -> str:
    resolvable = [n for n in notes if n.get("resolvable")]
    if not resolvable:
        return "note"
    return "resolved" if all(n.get("resolved") for n in resolvable) else "open"


def discussion_lines(discussions: list[dict], open_only: bool = False) -> list[str]:
    groups: dict[str, list[str]] = {"open": [], "resolved": [], "note": []}
    for disc in discussions:
        notes = [n for n in disc.get("notes") or [] if not n.get("system")]
        if not notes:
            continue
        state, first = thread_state(notes), notes[0]
        head = f"[{state}] discussion {disc.get('id')} | {users([first.get('author')])} | {day(first)}"
        if location(first):
            head += f" | {location(first)}"
        block = [head, indent(first.get("body"))]
        for reply in notes[1:]:
            block.append(f"  > {users([reply.get('author')])} ({day(reply)}):")
            block.append(indent(reply.get("body"), "    "))
        groups[state].append("\n".join(line for line in block if line))
    counts = (f"threads: {len(groups['open'])} open, {len(groups['resolved'])} resolved, "
              f"{len(groups['note'])} plain notes (system notes dropped)")
    order = ["open"] if open_only else ["open", "resolved", "note"]
    return [counts] + [block for key in order for block in groups[key]]


def list_lines(mrs: list[dict]) -> list[str]:
    return [
        "\t".join([
            project_path(mr), str(mr.get("iid")), str(mr.get("state")),
            "draft" if mr.get("draft") else "ready",
            f"{mr.get('source_branch')} -> {mr.get('target_branch')}",
            mr.get("title") or "", mr.get("web_url") or "",
        ])
        for mr in mrs
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--mr", help="mr.json of one MR")
    mode.add_argument("--list", help="JSON array of MRs")
    parser.add_argument("--discussions", help="discussions.json of the same MR")
    parser.add_argument("--open-only", action="store_true", help="only unresolved threads")
    args = parser.parse_args()

    if args.list:
        print("\n".join(list_lines(load(args.list))))
        return
    lines = mr_lines(load(args.mr))
    if args.discussions:
        lines += [""] + discussion_lines(load(args.discussions), args.open_only)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
