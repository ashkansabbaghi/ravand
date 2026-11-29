# ClickUp recipes

## Rules

- Pass `workspace_id: "3721928"` on every ClickUp call. The account can also see other workspaces.
- Comments only with `clickup_create_comment` (`entity_type: "task"`). Never `clickup_create_task_comment`: it is deprecated, reports success and saves nothing.
- After every comment, read it back with `clickup_get_task_comments` and compare it with what you sent before reporting success. On a mismatch or a missing comment, post it again.
- Mentions only in the form `[@<name>](#user_mention#<id>)`, taken from the `mention` column of `references/team.md`. They work only in a new comment: editing a comment drops its mentions, so post a new one and delete the old.
- Status names differ per list. Read the exact names with `clickup_get_task` and `expand_statuses: true`, and match the wanted status case-insensitively. When the wanted status is missing, ask the user and leave the status unchanged; never pick a near name.
- Time goes on the Review subtask with `clickup_add_time_entry`, in the reviewer's name. Sprint Points cannot be set by any tool: remind the user to set it by hand.
- When the ClickUp tools are not loaded in the session, run each read or write through a nested call and show its output:

  ```bash
  claude -p "<exact read or write, with workspace_id 3721928>" --allowedTools 'mcp__claude_ai_ClickUp__*'
  ```

  The same preview-and-approval rule applies to writes sent this way.
- Task attachments on `t3721928.p.clickup-attachments.com` download with plain `curl`; look at every image.

## Tools

TBD by Task 6

## Ids

TBD by Task 6
