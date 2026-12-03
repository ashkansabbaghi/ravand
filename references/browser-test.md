# Browser test brief

A subagent checks the acceptance criteria in a browser, so its page snapshots (often thousands of tokens each) stay out of the main session. Used by start-task step 7 and review-mr full depth.

## Handing it to a subagent

The prompt holds only:

- the full path of this file, to read and follow;
- the repo path: the checkout or worktree that holds the change;
- the path of the criteria file, and the numbers of the criteria to check on screen;
- how to run the app and log in: the paths of the repo's own recipe (a project skill, a CLAUDE.md section or a memory note), the test account and OTP details the session already knows, and a free port when another server holds the default one;
- watch mode, when the caller asks for it, with the address and PID of a server an earlier run left open.

Use the general-purpose agent type, with the model the caller's skill names, and wait for its result.

## Do

- Load the browser tools with one ToolSearch.
- In a worktree without dependencies, link or install them the way the repo's docs say. Run the app the way the recipe says, log in, and check each criterion on screen.
- Look only at the part of the page a criterion is about when the browser tools allow it (find an element, read one region) instead of a full-page snapshot. Take a screenshot only of a failure, saved in the scratch folder.
- Change no code and no file in the repo. On a production backend, take no action that changes data. On stage, do only what a criterion needs.
- At the end, close the browser and stop every server you started, except in watch mode.

## Watch mode

The user watches the browser window while you test, and checks the screen after you.

- Test in a visible window. When the browser tools are missing, or run headless so no window opens, say so in the first line of the result and go on; never change the MCP config. A fallback route (the Playwright library, or Chrome over CDP) starts with a visible window (`headless: false`).
- A server the caller says is still running is reused, not started again; the same goes for an open browser window.
- At the end, leave the browser open on the last criterion checked and the dev server running. A fallback route's browser closes with its script; the server still stays.
- Add the app's local address and the dev server's PID to the result.

## Return

Only this, in Persian, with no page snapshot:

```text
<شماره‌ی معیار>. <درست | غلط | تست نشد>: <چیزی که روی صفحه دیده شد، در یک جمله>
  اسکرین‌شات: <مسیر فایل، فقط برای مورد غلط>
```

A criterion that was not tested says why: no access, login failed, or the account lacks the data it needs.

In watch mode, end with:

```text
آدرس: <آدرس لوکال اپ>، PID سرور: <عدد>، پنجره: <باز ماند | بسته شد، چون ...>
```
