# Finding severity

Four levels, the same ones the team's repo-specific review skills use, so reports stay comparable.

| سطح | کی |
|---|---|
| 🔴 بلاک‌کننده | اگر همین‌طور merge شود، یک مسیر کاربر را خراب می‌کند، پول یا داده از دست می‌رود، یا حفره‌ی امنیتی باز می‌شود |
| 🟠 باگ | رفتار غلطی که باید درست شود، ولی merge خطرناک نیست؛ هر پسرفتی که کاربر می‌بیند |
| 🔵 پیشنهاد | خوانایی، ساختار، سرعت، کد اضافه؛ اختیاری |
| 🟣 سؤال | تصمیم محصول یا فنی لازم است و رفتار درست معلوم نیست |

Every finding also carries one category label: منطق تسک، باگ، خوانایی، کارایی، امنیت، ساختار، i18n، استایل.

Rules:

- Severity follows certainty. Anything not confirmed is 🟣 or dropped, never 🔴.
- More than two 🔴 in one review usually means some of them are 🟠. Re-check each one.
- Outcome of a task: any 🔴 or 🟠 in any of its MRs means «changes needed» for the whole task. Only 🔵 and 🟣 means «approved».
