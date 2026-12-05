# Browser test brief

A subagent checks the acceptance criteria in a browser and watches the pages for runtime errors, so its page snapshots (often thousands of tokens each) stay out of the main session. Used by start-task steps 7 and 7c and by review-mr full depth.

## Handing it to a subagent

The prompt holds only:

- the full path of this file, to read and follow;
- the repo path: the checkout or worktree that holds the change;
- the path of the criteria file, and the numbers of the criteria to check on screen (none when nothing a user sees changed);
- the pages the change reaches: the routes or screens whose code the diff touches, directly or through a store, action, composable or shared component they use;
- how to run the app and log in: the paths of the repo's own recipe (a project skill, a CLAUDE.md section or a memory note), the test account and OTP details the session already knows, and a free port when another server holds the default one;
- watch mode or show mode, when the caller asks for one, with the address and PID of a server an earlier run left open.

Use the general-purpose agent type, with the model the caller's skill names, and wait for its result.

## Do

- Load the browser tools with one ToolSearch.
- In a worktree without dependencies, link or install them the way the repo's docs say. Run the app the way the recipe says, log in, and check each criterion on screen.
- Run the runtime check below on every page the change reaches, including when there is no criterion to check on screen.
- Look only at the part of the page a criterion is about when the browser tools allow it (find an element, read one region) instead of a full-page snapshot. Take a screenshot only of a failure, saved in the scratch folder.
- Change no code and no file in the repo. On a production backend, take no action that changes data. On stage, do only what a criterion needs.
- At the end, close the browser and stop every server you started, except in watch mode and show mode.

## Runtime check

A page can look right while the code behind it fails. On each page the change reaches, open it, do the actions its criteria name (open the dialog, submit the form, switch the tab), then collect:

- console errors (level `error`), including Vue and framework warnings that the console prints as errors;
- uncaught exceptions and unhandled promise rejections;
- HTTP requests that failed or returned 4xx/5xx;
- WebSocket frames that carry an error, such as `REQUEST_TIMEOUT_EXCEEDED`, `UNAUTHORIZED`, `FORBIDDEN` or `INVALID_LIST_METHOD` on apps whose backend talks over a socket.

Clear the console log before each page, so an error belongs to the page it was seen on. Leave out noise every page shows that no code of the app causes (a browser extension, a blocked analytics script) and say in one line that you left it out. For each error, name the file in its stack trace or the request or command it came from; do not judge whether it existed before the change, the caller does that.

## Watch mode

The user watches the browser window while you test, and checks the screen after you.

- Test in a visible window. When the browser tools are missing, or run headless so no window opens, say so in the first line of the result and go on; never change the MCP config. A fallback route (the Playwright library, or Chrome over CDP) starts with a visible window (`headless: false`).
- A server the caller says is still running is reused, not started again; the same goes for an open browser window.
- At the end, leave the browser open on the last criterion checked and the dev server running. A fallback route's browser closes with its script; the server still stays.
- Add the app's local address and the dev server's PID to the result.

## Show mode

The caller and the user look at the finished change together, after the quick review and its fixes. Everything in watch mode applies, plus:

- The code may have changed since the last run. Reload the page first. Check again the criteria the caller names (the ones a review fix touched) and run the runtime check again on the pages those fixes reach.
- Then bring the window to the screen that shows the main change, in the state that shows it: the dialog open, the form filled up to the step that changed, the list scrolled to the new row. When the change has several screens, stop on the first and list the others in the result.
- Leave the window on that screen. A fallback route keeps its browser open: run its script in the background, have it wait instead of exiting, and add the script's PID to the result.

## Return

Only this, in Persian, with no page snapshot:

```text
<شماره‌ی معیار>. <درست | غلط | تست نشد>: <چیزی که روی صفحه دیده شد، در یک جمله>
  اسکرین‌شات: <مسیر فایل، فقط برای مورد غلط>
خطای اجرا: <هیچ خطایی دیده نشد | تعداد خطا>
  - صفحه‌ی <آدرس صفحه>، <کنسول | خطای JS | درخواست | سوکت>: <پیام کوتاه خطا> (<فایل، درخواست یا دستوری که خطا از آن آمد>)
```

A criterion that was not tested says why: no access, login failed, or the account lacks the data it needs.

In show mode, add what the user should look at:

```text
صفحه‌ی باز: <آدرس صفحه>، <وضعیتی که صفحه در آن مانده، مثلاً «دیالوگ برداشت باز است»>
  - برای دیدن: <یک چیز مشخص روی صفحه که این تسک عوضش کرده>
صفحه‌های دیگر: <آدرس صفحه و کاری که باید کرد تا تغییر دیده شود، یا «ندارد»>
```

In watch mode and show mode, end with:

```text
آدرس: <آدرس لوکال اپ>، PID سرور: <عدد>، پنجره: <باز ماند | بسته شد، چون ...>
```
