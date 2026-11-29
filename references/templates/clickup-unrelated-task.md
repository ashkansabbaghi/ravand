# ClickUp: unrelated finding task

Used by: review-mr. Goes to: ClickUp task description (a new task in the main task's sprint list, status `backlog`, no assignee).

```text
## مشکل
<چه اتفاقی می‌افتد و کجا>

## راه‌حل
<پیشنهاد اصلاح>

## معیار پذیرش
- <رفتار درست، قابل مشاهده>

پیدا شده در ریویوی [MR !<n>](<url>) — `<file>:<line>`
```

## Fill rules
- Used for a finding that does not belong to the reviewed task (it was already on the target branch, or it sits in another part of the code). One new task per selected finding.
- مشکل: what happens and where, in plain language with a concrete example.
- معیار پذیرش: one or more lines, each an observable correct behaviour.
- The last line links the review MR and names the file and line where it was found.
- No mentions. Create the task in the list and status that references/clickup.md («Ids») names, without an assignee, with the «Issue Type» field set to «Task». Title: a short Persian sentence naming the problem.
