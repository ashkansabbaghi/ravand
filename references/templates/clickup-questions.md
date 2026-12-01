# ClickUp: open questions

Used by: start-task, review-mr. Goes to: ClickUp comment (on the main task).

```text
### 🟣 سؤال‌های ریویو

مرج ریکوئست [MR !<n>](<url>)، بررسی شده روی: `<sha>`

## محصول

۱. <سؤال در یک جمله>
   - الف) <گزینه>
   - ب) <گزینه>

مخاطب: @{product}

## بک‌اند

۲. <سؤال>

مخاطب: @{backend}
```

## Fill rules
- Mentions: replace each mention placeholder (such as `@{qa}`) with the `mention` cell of that role in references/team.md (format `[@name](#user_mention#<id>)`). Mentions only work in a new comment, so never edit a posted comment to add one.
- start-task: use the header «### 🟣 سؤال‌های تسک» and drop the whole MR and sha line (there is no review yet); the rest is the same.
- review-mr: keep the header «### 🟣 سؤال‌های ریویو» and the line with the MR link and the reviewed commit, one such line per reviewed MR.
- One section per audience (محصول, بک‌اند, and design questions go under محصول). Keep only the sections that have questions.
- @{product} covers product and design questions. @{backend} is the owner of the service in question: its `backend:<service>` row in references/team.md, else `backend-fallback`.
- Numbering runs through the whole comment (۱، ۲، ...), not per section.
- Each question is one sentence. Options (الف، ب، ج) are neutral: no recommendation, no hint of a preferred one. A backend question may have no options.
- Post only after the one preview approval of the phase.
