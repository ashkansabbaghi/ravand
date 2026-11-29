# Team roles

The only file in ravand that names people. Skills and templates name roles; they look the person up here. When the team changes, update this file and nothing else.

| role | person | clickup_id | gitlab | mention |
|---|---|---|---|---|
| lead-reviewer | Kian Baghi | 94689521 | Kian | [@Kian Baghi](#user_mention#94689521) |
| qa | Sama Kazemi | 84196600 | - | [@Sama Kazemi](#user_mention#84196600) |
| product | mohammad naser hamidi | 68489471 | - | [@mohammad naser hamidi](#user_mention#68489471) |
| backend-fallback | Ahmad Hadavinya, Kian Baghi | 94689514, 94689521 | - | [@Ahmad Hadavinya](#user_mention#94689514) [@Kian Baghi](#user_mention#94689521) |
| backend:accounting | kamran shalilian | 194551366 | - | [@kamran shalilian](#user_mention#194551366) |

What each role does:

- `lead-reviewer`: reviewer on every MR `start-task` opens; mentioned in the «MR opened» comment and in the «changes needed» review comment.
- `qa`: mentioned in the «review approved» comment, which hands the task to QC.
- `product`: audience of product and design questions, in both flows.
- `backend:<service>`: audience of backend questions and of the «backend items» section for that service. Add one row per service owner.
- `backend-fallback`: used for `@{backend}` when the service has no `backend:<service>` row, or the service is unclear.

Two roles come from the task, not from this file:

- `developer`: the assignee of the main ClickUp task. Mentioned in the «changes needed» review comment as `[@<username>](#user_mention#<id>)` from the task's assignee.
- The executor (whoever runs the skill): GitLab username from `glab api user`, ClickUp user from the connector. Assignee of the MR and of the Review subtask; time entries go in their name.
