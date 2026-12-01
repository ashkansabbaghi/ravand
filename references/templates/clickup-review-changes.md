# ClickUp: review with findings

Used by: review-mr. Goes to: ClickUp comment (on the main task).

```text
### 🔍 نتیجه‌ی ریویو: نیاز به تغییر

| 📁 ریپو | 🔀 مرج ریکوئست | 🔎 نوع ریویو | 🔖 بررسی شده روی |
|---|---|---|---|
| ریپوی `<repo>` | لینک [MR !<n>](<url>) | کامل | کامیت `<sha>` |

## موارد ریویو

- 🔴 <تیتر کوتاه> ([کامنت](<لینک discussion>))
- 🟠 <تیتر کوتاه>
- 🔵 <تیتر کوتاه>

## موارد بک‌اند

- <تیتر>، مخاطب: @{backend}

مخاطب: @{developer} @{lead-reviewer}
```

## Fill rules
- Mentions: replace each mention placeholder (such as `@{qa}`) with the `mention` cell of that role in references/team.md (format `[@name](#user_mention#<id>)`). Mentions only work in a new comment, so never edit a posted comment to add one.
- @{developer} is the assignee of the main task. @{backend} is the owner of the service: its `backend:<service>` row in references/team.md, else `backend-fallback`.
- Several MRs: one table row per MR. The review-type cell is «سریع» or «کامل».
- «🔖 بررسی شده روی» holds, per MR row, the short head sha that was reviewed, as «کامیت `<sha>`»; the second round reads each MR's own sha to see only its newer commits.
- موارد ریویو: one line per confirmed finding, with its severity emoji and a short title. Link the GitLab discussion when one was posted.
- موارد بک‌اند: only when a finding belongs to the backend; drop the section otherwise.
- The main task moves to «ready (planned)» and the Review subtask stays open.
