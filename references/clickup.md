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

Every tool name is prefixed `mcp__claude_ai_ClickUp__`. Load the ones a flow needs with one ToolSearch (`select:` with the full names).

| need | tool |
|---|---|
| read a task (with `expand_statuses: true`, subtasks, custom fields) | `clickup_get_task` |
| read comments | `clickup_get_task_comments` |
| read a comment's thread | `clickup_get_threaded_comments` |
| post a comment | `clickup_create_comment` |
| delete a comment (after reposting one whose mention was lost) | `clickup_delete_comment` |
| change status or fields | `clickup_update_task` |
| create a task or subtask (`parent` for a subtask) | `clickup_create_task` |
| log time | `clickup_add_time_entry` |
| read logged time | `clickup_get_time_entries` |
| download an attachment | `clickup_download_task_attachment` |
| find a member (whole names only) | `clickup_find_member_by_name` |
| list all members (search by part of a name) | `clickup_get_workspace_members` |
| read a list (its statuses and fields) | `clickup_get_list` |
| read custom fields of a list | `clickup_get_custom_fields` |
| who am I | `clickup_get_user` |

## Ids

| what | id |
|---|---|
| workspace | `3721928` |
| list for unrelated-issue tasks | none fixed: the main task's own list (`list.id` from `clickup_get_task`, the current sprint), with status `backlog` |
| custom field «Issue Type» | `3e80629b-b808-42ef-820f-e198a0b8122c` |
| its option «Task» (set on every new task and subtask) | `bf953b29-9832-4a86-888d-89ed8629f501` |

The team's tasks sit in sprint lists of the folder «1405 New Sprints»; every sprint list has the same statuses (`references/statuses.md`).
