---
name: ravand-doctor
description: "Checks that this machine can run ravand: glab logged in to git.services.iranpage.net with a token that can approve and comment on MRs, the ClickUp connector, Python 3, the optional persian-voice checker and whether a newer ravand version is out, and says how to fix what is missing. Use when someone runs /ravand:ravand-doctor, has just installed ravand, or a ravand step failed with 401, 403 or missing ClickUp tools."
---

# ravand doctor

Read-only. Nothing here writes to GitLab or ClickUp.

## 1. Machine checks

Run the script from the repo the user works in (it checks their role in that GitLab project), or pass the project as `doctor.sh <group/project>`:

```bash
bash "<this skill's base dir>/../../scripts/doctor.sh" [group/project]
```

Shared files are this plugin's, never the user's repo: `references/…` below means `<this skill's base dir>/../../references/clickup.md` and its siblings.

Each line is `OK <check>`, `WARN <check>: <fix>` or `FAIL <check>: <fix>`; exit code 1 means at least one FAIL.

## 2. ClickUp check

1. Look for the ClickUp tools in this session (names in `<this skill's base dir>/../../references/clickup.md`, section «Tools»); load `clickup_get_task` with ToolSearch if it is deferred.
2. Ask the user for any task link or id they can open (AskUserQuestion only if they did not give one), then call `clickup_get_task` with `workspace_id: "3721928"`.
   - Works: OK.
   - Tools missing: try the nested fallback from `references/clickup.md` «Rules» with the same read. If it works, report WARN with the fix «connect or enable the ClickUp connector for this project; ravand will use the slower fallback meanwhile». If it fails too, FAIL with «connect the ClickUp connector in claude.ai settings, then restart the session».
   - Workspace error: FAIL with «this ClickUp account cannot see workspace 3721928; ask a workspace admin for access».

## 3. Report

Answer in Persian, one line per check, with the fix for each WARN and FAIL. Example shape:

```text
- گیت‌لب: وصل است (کاربر <username>).
- توکن گیت‌لب: دسترسی approve و کامنت قابل تأیید نیست. اگر ریویو خطای ۴۰۳ داد، توکن تازه با دسترسی api بسازید.
- کلیک‌آپ: ابزارها در جلسه هستند و فضای کاری در دسترس است.
- پایتون: نسخه‌ی ۳.۱۲، کافی است.
- بررسی‌کننده‌ی فارسی: نصب است.
- نسخه‌ی ravand: نسخه‌ی 0.4.0 نصب است و 0.5.0 آمده. دستور `/plugin marketplace update ravand` و بعد `/plugin update ravand@ravand` را بزنید و Claude Code را دوباره باز کنید.
```

End with one line: ready to use, or the first thing to fix.
