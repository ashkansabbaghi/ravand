# Stage map

Which stage an MR's image lands on, and which pipeline job builds it. `review-mr` puts both in the «review approved» comment and runs the job through `scripts/deploy_action.py` (recipe in `references/gitlab.md`, section «Stage deploy job»).

| repo | stage label | deploy job |
|---|---|---|
| nipoto/front-end/market | b5 / p | build_image |
| nipoto/front-end/website | b5 / p | deploy_stage |
| nipoto/front-end/staff | b5 when the MR targets `stage-b5`, b2 when it targets `stage-b2`, else ask | deploy_stage |
| nipoto/front-end/user-panel | ask | deploy_stage |
| nipoto/front-end/p2p | ask | deploy_stage |
| nipoto/front-end/chat-widget | ask | deploy_stage |
| nipoto/front-end/telegram-bot | ask | deploy_stage |
| nipoto/front-end/admin | ask | none: deploys on push to branches `stage0`–`stage3`, no MR job |
| tetherland-org/front-end/tl-panel | ask | none: deploys on push to branches `test`, `pre-production`, `stage`, no MR job |
| nipoto/app/web-app | m.nipoto.pro | deploy_stage |
| nipoto/app/user-panel | ask | deploy_stage |
| nipoto/front-end/nipoto-ui | none: a library published to npm | none |
| * | ask | ask |

Rules:

- `ask` in the stage column: ask the reviewer which stage, and offer to add the answer to this table (a change to this file, through its own MR).
- `none` in the job column, or a job missing from the MR's pipeline: `deploy_action.py` returns `missing`. Report it in the preview and in the comment; never fake a deploy.
- A repo not in the table takes the `*` row: ask for both, and offer to add a row.
