# Review report

Used by: review-mr. Goes to: terminal only.

```text
## ریویو <!n → target، یا چند MR>

**نتیجه:** ✅ قابل مرج | ⚠️ قابل مرج بعد از رفع ۱ و ۳ | ❌ نیاز به تغییر
**نوع:** سریع | کامل — **بررسی شده روی:** `<sha>`

### تسک چه بود
### چطور حل شده
### تطابق با تسک
### ایرادها
#### ۱. 🔴 <عنوان> ([file:line](…))
- **مشکل:** …
- **کی و کجا:** …
- **اصلاح:** …
- **چطور مطمئن شدم:** …
#### نکات کوچک
### ایرادهای بی‌ربط به این تسک (پیشنهاد تسک جدا)
- ب۱. <عنوان کوتاه> — <file:line> — <یک جمله>
### تست و بررسی
### سؤال‌ها
```

## Fill rules
- «بررسی شده روی»: the reviewed short head sha; with several MRs, one `!n: <sha>` pair per MR.
- Choose one value for the result and one for the review type; the `|` options are alternatives, not text to print. For several MRs the result covers the whole task: any 🔴 or 🟠 finding makes it «❌ نیاز به تغییر».
- Findings carry one global number (۱، ۲، ...) and a severity emoji from references/severity.md (🔴 🟠 🔵 🟣). Unrelated findings are numbered ب۱، ب۲ and questions س۱، س۲, so the three lists never mix.
- Every finding has the four bullets; «کی و کجا» is a concrete example: which user, which page, which input, what they see.
- Report length follows the size of the change. Drop every empty section.
- «تست و بررسی» lists what was run and what was not tested.
- For a second round, say which earlier findings are fixed and which remain.
- This report is shown in the terminal only; nothing here is posted.
