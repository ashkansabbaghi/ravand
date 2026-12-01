# ClickUp: review approved

Used by: review-mr. Goes to: ClickUp comment (on the main task).

```text
### ✅ ریویو تأیید شد، آماده‌ی QC

| 📁 ریپو | 🔀 مرج ریکوئست | 🧪 استیج | 🚀 جاب استیج | 🔖 بررسی شده روی |
|---|---|---|---|---|
| ریپوی `<repo>` | لینک [MR !<n>](<url>) | استیج `b5` / `p` | [اجرا شد](<لینک جاب>) | کامیت `<sha>` |

## سناریوهای تست

- <یک سناریوی کوتاه از معیارهای پذیرش>
- <حداکثر شش مورد، هر کدام یک خط>

## پیشنهادها

- 🔵 <تیتر کوتاه>

## موارد بک‌اند

- <تیتر>، مخاطب: @{backend}

با تشکر 🙏 @{qa}
```

## Fill rules
- Mentions: replace each mention placeholder (such as `@{qa}`) with the `mention` cell of that role in references/team.md (format `[@name](#user_mention#<id>)`). Mentions only work in a new comment, so never edit a posted comment to add one.
- Stage cell: the stage(s) from references/stages.md for this repo and target branch. The job cell links the deploy job that was started; write the real job name instead of `deploy_stage` when stages.md names a different one.
- Several MRs: one table row per MR, each with its own reviewed short sha in «🔖 بررسی شده روی».
- A repo whose references/stages.md job is `none`: the job cell is «بدون جاب deploy» and the stage cell names how it reaches stage, taken from that row (for example «با push به برنچ stage»).
- سناریوهای تست: at most six, one line each, taken from the task's acceptance criteria, written as what a tester does and sees, with no technical terms.
- پیشنهادها: 🔵 findings only, as short titles. Drop the section when there are none.
- موارد بک‌اند: only when something concerns the backend; drop it otherwise. @{backend} is the owner of the service: its `backend:<service>` row in references/team.md, else `backend-fallback`.
- Post only after the deploy jobs really started; then the main task moves to «ready for QC» and the Review subtask closes.
