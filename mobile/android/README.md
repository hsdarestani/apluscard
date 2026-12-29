# انتشار Lounge Rewards در Android / Google Play

## هویت ثابت

- App Name: `Lounge Rewards`
- Publisher: `A+ Solution GmbH`
- Package Name: `de.aplussolution.samscard`
- Backend: `https://app.samsclublounge.de`
- Support: `app@aplus-solution.de`
- Target SDK: Android 16 / API 36

Package Name بعد از اولین آپلود در Google Play قابل تغییر نیست.

## وضعیت فعلی

نسخه Native با Capacitor 8 ساخته شده و Push واقعی FCM روی دستگاه Android تست شده است. ساخت Release به‌صورت تکرارپذیر از Workflow زیر انجام می‌شود:

```text
Actions → Build Android Release
```

Workflow پروژه Android را از `mobile/capacitor.config.ts` تولید می‌کند، Firebase را اضافه می‌کند، AAB را با Upload Key امضا می‌کند و فایل نهایی را به‌عنوان Workflow Artifact تحویل می‌دهد.

## GitHub Secrets لازم

```text
GOOGLE_SERVICES_JSON_BASE64
ANDROID_KEYSTORE_BASE64
ANDROID_KEYSTORE_PASSWORD
ANDROID_KEY_ALIAS
ANDROID_KEY_PASSWORD
```

`GOOGLE_SERVICES_JSON_BASE64` مربوط به فایل Android App یعنی `google-services.json` است و با Service Account JSON سرور فرق دارد. فایل باید متعلق به Android App با Package زیر باشد:

```text
de.aplussolution.samscard
```

## ساخت و بررسی نسخهٔ بازیابی

در محیط آزمایشی پاک از مسیر `mobile` پس از نصب وابستگی‌های فعلی، پروژهٔ اندروید را با `npx cap add android` و `npx cap sync android` بسازید. دستور `npm run assets:android` را می‌توان چندبار اجرا کرد. آیکون فروشگاه و وب‌ویو از طریق `node ci/android-brand.cjs --store` ساخته می‌شود. فایل مبنا `assets-android/ticket.svg` است. به پوشهٔ مشترک آیکون‌های iOS دست نزنید.

خروجی گردش کار شامل AAB امضاشده، APK آزمایشی استخراج‌شده از همان بسته، مشخصات گواهی و فایل‌های بررسی صحت است. APK را فقط روی دستگاه آزمایشی پاک نصب کنید. کلید امضای گوگل ممکن است با کلید آپلود متفاوت باشد. برای آزمایش نیازی به حذف برنامه از گوشی مشتری نیست.

انتشار در گوگل‌پلی تا زمان دریافت اجازه گوگل و تأیید بالاترین کد نسخه متوقف است. فقط از همان برنامه، همان حساب و همان کلید آپلود استفاده کنید. وضعیت و شواهد در [گزارش بازیابی](../../docs/android-recovery.md) ثبت می‌شود.

## چک‌لیست تست داخلی

- نصب و Update از Google Play
- Login و Registration
- دریافت Push در پس‌زمینه و Lock Screen
- QR و Membership Card
- Wallet، پرداخت، شارژ و رسید
- Mitteilungen
- Back Button و External Links
- Privacy، Terms و Account Deletion
