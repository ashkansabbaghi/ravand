# MR inline comment

Used by: review-mr. Goes to: MR inline discussion (one per confirmed finding, on the changed lines).

```text
**🟠 باگ · <دسته>**

<مشکل در یک یا دو جمله>

**کی و کجا:** <مثال مشخص>
**پیشنهاد اصلاح:** <کوچک‌ترین تغییر>
```

## Fill rules
- Header: severity emoji and level from references/severity.md (🔴 بلاک‌کننده، 🟠 باگ، 🔵 پیشنهاد، 🟣 سؤال) and one category (منطق تسک، باگ، خوانایی، کارایی، امنیت، ساختار، i18n، استایل).
- The discussion is anchored on the exact changed lines, as a range when the problem spans several lines.
- «کی و کجا» is a concrete example: which user, which page, which input, what they see.
- «پیشنهاد اصلاح» is the smallest change that fixes it.
- No mentions. Post only after the one preview approval of the phase. Only the reviewer resolves a discussion.
