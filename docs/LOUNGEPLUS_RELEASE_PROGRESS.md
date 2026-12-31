# LoungePlus Rewards — replacement Android release
Date: 2026-12-31. Google Play support case 0-3290000042011 explicitly permits a new compliant app with a new package and name; the previous record remains suspended. Owner approved the new app and creation declarations. No attempt to upload to the suspended record.

## Verified setup
- Name: LoungePlus Rewards. Package: de.aplussolution.loungeplus. Android only.
- Google Play App ID 4973185764499023623: https://play.google.com/console/u/0/developers/5407401102636608516/app/4973185764499023623/app-dashboard
- Publisher Application ID 8: https://publisher.smarbiz.sbs/apps/8/
- Publisher Release ID 102, version 1.0.0 (1), internal track initially: https://publisher.smarbiz.sbs/apps/releases/102/
- German/Free, Android application. Google Play privacy URL saved, Lifestyle category saved, public support email saved. Publisher German localization and existing corrected gold ticket icon uploaded.
- Firebase new Android client registered in existing project aplusconnect-5aa66 with the exact new package. Existing Firebase apps untouched.
- Dedicated branch release/loungeplus-android from main 6d2fa17d81a239abdbf086b81c74c5a13cc826a0; native Android identity, label, fallback screen, compiled artwork assertions, CI workflow and Google metadata updated. iOS app ID/name/assets unchanged. Main and live backend untouched.
- Publisher configured to run bash mobile/ci/build-publisher-android.sh; signed verified output evidence/app-release.aab. Shell syntax validated; no actual native build yet.

## Blocking items / continuation
1. Download the official new Android google-services.json from Firebase, verify package and project, and provide config securely to Publisher agent (LOUNGEPLUS_GOOGLE_SERVICES_JSON_BASE64 or LOUNGEPLUS_GOOGLE_SERVICES_JSON_PATH). The browser download event timed out twice. Never synthesize configuration or use an old-package client. For GitHub workflow fallback use LOUNGEPLUS_GOOGLE_SERVICES_JSON_BASE64 Actions secret. No keys or private data in Git.
2. Confirm Publisher-generated Android upload key environment matches script expectations, or use existing authorized signing workflow/artifact path; do not overwrite existing signing keys. Build and verify signed AAB manifest, artwork, package, version and certificate. Confirm real installed app for login, QR, existing wallet receipt and fresh push with synthetic account, never real customer data.
3. Align Android web presentation with new name; current production identifies Android as Lounge Rewards and retains actual venue names. Re-evaluate the existing host app.samsclublounge.de and factual merchant references for impersonation-risk; if needed use a neutral host with same backend and TLS, without affecting iOS or customer's ledger. Do not mask actual venue/regulated-content facts from review. No production change was made here.
4. Complete mandatory Play setup (review login, ads, content rating, target audience, data safety, government apps, financial features, health, listing, feature graphic/screenshots, countries), using actual app data and a dedicated review account. Public support is app@aplus-solution.de. No fabricated declarations or credentials.
5. Sync stores in Publisher and verify Google service account has access to new app. First upload/internal testing, test exact signed artifact, then production review. Never claim public release before Google approval. Google account banner requests account owner to declare trader status by Feb 2027; only owner can complete that separate task.
