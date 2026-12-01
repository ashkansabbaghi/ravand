# ClickUp: MR opened

Used by: start-task. Goes to: ClickUp comment (on the task itself).

```text
### ✅ مرج ریکوئست باز شد

| | |
|---|---|
| 📁 **ریپو** | ریپوی `<repo>` |
| 🔀 **مرج ریکوئست** | لینک [MR !<n>](<url>) |
| 🌿 **برنچ** | از `<branch>` به `<target>` |
| 🚀 **پایپلاین** | اجرا شد ▶️ [`<job>`](<url>) |

## 🧾 خلاصه

- <همان خطوط خلاصه‌ی MR>

## ⏳ منتظر جواب

- <فقط برای MR پیش‌نویس: کدام بخش منتظر کدام سؤال است، با لینک کامنت سؤال>

## 📣 برای تیم محصول

- <رفتاری که کاربر می‌بیند، در یک خط>

برای ریویو: @{lead-reviewer}
```

## Fill rules
- Mentions: replace each mention placeholder (such as `@{qa}`) with the `mention` cell of that role in references/team.md (format `[@name](#user_mention#<id>)`). Mentions only work in a new comment, so never edit a posted comment to add one.
- Only @{lead-reviewer} is mentioned here. The QA mention belongs to the review-approved comment.
- Table: repo, MR number and URL, source and target branch. The pipeline row says the manual job was started and links to it by name; leave the row out when the MR has no pipeline job.
- خلاصه: copy the MR description's خلاصه lines, without the file names.
- ⏳ منتظر جواب: only for a Draft MR. One line per part that waits for an answer, linking the question comment. Drop the whole section otherwise.
- 📣: the same lines as the MR's product comment (see mr-comments.md); when nothing is visible, the single line «تغییر قابل مشاهده‌ای برای کاربر ندارد.»
- Several MRs for one task: one table row per MR in the header table.
- Fix round (start-task continue mode, no new MR): replace the header with «### 🔁 تغییرات ریویو اعمال شد», keep the table, and write a خلاصه of this round only.
- No «not tested» section; what was not tested goes only in the final reply.
