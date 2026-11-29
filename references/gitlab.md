# GitLab recipes (glab)

Use `glab` and `glab api` only: no GitLab MCP server, no raw curl. Scripts live next to this folder: `<skill base dir>/../../scripts/`.

## Host setup

- Inside a checkout of a repo on `git.services.iranpage.net`, glab picks the host from the remote.
- Anywhere else (scratchpad, another repo) prefix every call with `GITLAB_HOST=git.services.iranpage.net`, or glab talks to gitlab.com and fails with 401/404.
- `glab api` takes a URL-encoded project path: `P=$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1],safe=""))' nipoto/front-end/market)` then `projects/$P/...`.
- Your GitLab username: `glab api user` → `.username`.

## Find a task's MRs

Repos live in more than one group (for example `nipoto/…` and `tetherland-org/…`), so search everywhere:

```bash
GITLAB_HOST=git.services.iranpage.net glab api "merge_requests?scope=all&state=opened&search=<task_id>&in=title,description&per_page=50"
```

Also run `scripts/mr_links.py` on the task description and every comment (text on stdin, one `<project>\t<iid>\t<url>` line per MR) and merge both lists. Use `state=all` when looking for an earlier round.

## MR and diffs JSON

```bash
glab api "projects/$P/merge_requests/<iid>" > mr.json                  # diff_refs, sha, source/target branch, draft
glab api --paginate "projects/$P/merge_requests/<iid>/diffs" > diffs.json
glab api --paginate "projects/$P/merge_requests/<iid>/discussions" > discussions.json
```

`--paginate` returns one JSON array. `mr.json` `.sha` is the head sha; re-read it right before posting.

## Three-dot diff

In a checkout: `git fetch origin <target> <source>` then `git diff origin/<target>...origin/<source>` (the change's net effect, not what landed on the target since).

## Post an inline comment

1. `python3 scripts/mr_position.py --mr mr.json --diffs diffs.json --path <new_path> --start <first line> --end <last line> > position.json`
2. Build `payload.json` as `{"body": "<comment text>", "position": <position.json>}` (write the file with Python `json.dump`, `ensure_ascii=False`).
3. `glab api -X POST "projects/$P/merge_requests/<iid>/discussions" --input payload.json -H "Content-Type: application/json"`

Lines are new-file line numbers. `start..end` must all be shown in one diff hunk.

## General note when the line is outside the diff

When `mr_position.py` exits 2 (the line is not in any hunk), post a plain MR note instead and put the location in the text as a link to the file at the head sha:

```bash
glab api -X POST "projects/$P/merge_requests/<iid>/notes" -F body=@note.md
```

Link form: `https://git.services.iranpage.net/<project>/-/blob/<head_sha>/<path>#L<start>-<end>`.

## Reply to and resolve a thread

```bash
glab api -X POST "projects/$P/merge_requests/<iid>/discussions/<discussion_id>/notes" -F body=@reply.md
glab api -X PUT "projects/$P/merge_requests/<iid>/discussions/<discussion_id>" -f resolved=true
```

Only the reviewer resolves. The developer replies and leaves the thread open.

## Approve

```bash
glab api -X POST "projects/$P/merge_requests/<iid>/approve"
```

A 401/403 here means the token cannot approve: report it and run `/ravand:ravand-doctor`; never fall back to another account.

## Create an MR

```bash
glab mr create --source-branch <branch> --target-branch <target> --title "<title>" \
  --description "$(cat description.md)" --assignee <your username> \
  --reviewer <lead-reviewer gitlab user from team.md> --label <label> --remove-source-branch --yes
```

Add `--draft` when part of the task waits for product answers. The target branch is always asked, never assumed. Label rule: a repo with a `front-end` segment in its path gets `front-end`; for any other repo, ask.

## Mark a Draft MR ready

```bash
glab mr update <iid> --ready
```

## Stage deploy job

1. Latest MR pipeline: `glab api "projects/$P/merge_requests/<iid>/pipelines"` → first item's `id` and `sha`.
2. Its jobs: `glab api --paginate "projects/$P/pipelines/<pipeline_id>/jobs" > jobs.json`.
3. Decide: `python3 scripts/deploy_action.py --jobs jobs.json --job-name <deploy job from stages.md> --pipeline-sha <pipeline sha> --head-sha <mr head sha>` → `<action> <job_id>`.
4. Act:
   - `play`: `glab api -X POST "projects/$P/jobs/<job_id>/play"`
   - `retry`: `glab api -X POST "projects/$P/jobs/<job_id>/retry"`
   - `leave`: nothing.
   - `wait`: re-read in a few seconds, then decide again.
   - `ask`: the job succeeded on an older commit, or the status is unknown; ask whether to run it again.
   - `missing`: no pipeline or no such job. Report it; never fake a deploy.
5. Confirm: `glab api "projects/$P/jobs/<job_id>"` until `.status` is `pending` or `running` (or `success`); `failed` means stop and report.

Run manual jobs of a new MR pipeline without waiting for their result.
