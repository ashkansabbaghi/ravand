# MR description

Used by: start-task. Goes to: MR description.

```text
| 📋 تسک | 🌿 برنچ | 🏷️ نوع |
|:--|:--|:--|
| [<اسم تسک>](<لینک ClickUp>) | از `<branch>` به `<target>` | 🐛 رفع مشکل |

## 🧾 خلاصه

- <یک خط کوتاه: چه چیزی عوض شد> (`File.vue`)
```

## Fill rules
- Task cell: the ClickUp task name linked to the task URL. Ask for the link if the task is missing; leave the cell out only when the user says there is no task.
- Branch cell: the source branch and the MR target branch, both in backticks.
- Type cell: exactly one of `🐛 رفع مشکل`, `✨ قابلیت جدید`, `♻️ بهبود`, `🧹 نگهداری`.
- خلاصه: one short `- ` line per change, then the changed file in backticks, in parentheses at the end of the line. No paragraphs, no table, no test section (what was not tested goes only in the final reply).
- Several MRs for one task (one per repo): each MR gets its own description with its own branch row.
- The 📌 and 📣 texts are not part of the description; they are separate comments (see mr-comments.md).
