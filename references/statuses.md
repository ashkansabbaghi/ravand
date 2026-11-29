# Statuses

Exact ClickUp status names, read from the team's sprint lists (`clickup_get_task` with `expand_statuses: true`). Before every status change, read the task's own list statuses and match the name below case-insensitively. When it is missing, ask and leave the status unchanged.

| moment | target | status |
|---|---|---|
| task read in start-task (before planning) | task | `in progress`, only when the task is still in `backlog`, `to do` or `ready (planned)` |
| Draft MR opened (part waits for product answers) | task | stays `in progress` |
| full MR opened, or a fix round's thread replies posted | task | `in review` |
| the task goes to `in review` in start-task | every subtask, except `Review` and those already at `in review` or later | `in review` |
| review starts | Review subtask | `in progress`; when the task has no Review subtask, create one named `Review` assigned to the executor |
| review with findings (any 🔴 or 🟠 in any MR of the task) | main task | `ready (planned)`; the Review subtask stays open |
| review with only open 🟣 questions | main task | same as no findings: `ready for qc`; questions go in their own comment |
| review with no findings | main task | `ready for qc`; Review subtask → `released` |
| new task for an unrelated issue | new task | `backlog`, in the main task's own list (the current sprint), no assignee |

The full workflow of the sprint lists, in order: `backlog`, `to do`, `ready (planned)`, `in progress`, `blocked`, `in review`, `ready for qc`, `in qc`, `ready to release`, `release testing`, `ready to deploy`, `released` (done), `cancelled` (closed).
