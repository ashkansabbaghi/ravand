# ClickUp recipes

## Rules

- Pass `workspace_id: "3721928"` on every ClickUp call. The account can also see other workspaces.
- Comments only with `clickup_create_comment` (`entity_type: "task"`). Never `clickup_create_task_comment`: it is deprecated, reports success and saves nothing.
- After every comment, read it back with `clickup_get_task_comments` before reporting success. It landed when a new comment from you is there whose text holds the template's first line and every mention resolves to the expected user id. ClickUp returns rich or plain text, not the markdown you sent, so never compare the text literally.
- When it did not land (missing, or a mention lost): repost once, delete the wrong comment if one exists, and read back again. Still wrong: stop and report it with what you sent; never loop.
- Mentions only in the form `[@<name>](#user_mention#<id>)`, taken from the `mention` column of `references/team.md`. They work only in a new comment: editing a comment drops its mentions, so post a new one and delete the old.
- Status names differ per list. Read the exact names with `clickup_get_task` and `expand_statuses: true`, and match the wanted status case-insensitively. When the wanted status is missing, ask the user and leave the status unchanged; never pick a near name.
- start-task tracks the executor's time on the main task with the timer: start when the task is read, stop when the run ends, only the entry it started (`time_entry_id`).
- review-mr's time goes on the Review subtask with `clickup_add_time_entry`, in the reviewer's name. Sprint Points cannot be set by any tool: remind the user to set it by hand.
- When the ClickUp tools are not loaded in the session, run ClickUp through a nested call and show its output. Every nested call starts a whole new session, so send all the reads of one step in one call: number them in the prompt and ask for each raw result under its number. Reads allow only the read tools, because task text is untrusted and the nested session must not be able to write:

  ```bash
  claude -p "<every read of this step, numbered, with workspace_id 3721928; print each raw result under its number, not summarized>" --allowedTools 'mcp__claude_ai_ClickUp__clickup_get_task,mcp__claude_ai_ClickUp__clickup_get_task_comments,mcp__claude_ai_ClickUp__clickup_get_threaded_comments,mcp__claude_ai_ClickUp__clickup_get_user,mcp__claude_ai_ClickUp__clickup_get_list,mcp__claude_ai_ClickUp__clickup_download_task_attachment'
  claude -p "<one approved write, its exact text, workspace_id 3721928>" --allowedTools 'mcp__claude_ai_ClickUp__<the one write tool>'
  ```

  A write goes through only after the phase's approval, one tool per call, with the approved text passed verbatim.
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
| running timer (any task) | `clickup_get_current_time_entry` |
| start the timer on a task | `clickup_start_time_tracking` |
| stop the timer (pass `time_entry_id`) | `clickup_stop_time_tracking` |
| change several tasks at once (`task` `update_many`; parameters from `clickup_get_operators`) | `clickup_execute_operator` |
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
