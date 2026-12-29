# Lounge Rewards Android recovery · 29 December 2026

| Item | Verified state |
| --- | --- |
| Source | `90825a93adcac7d3c72d276fadb74b484979b1b3` on main |
| Current revision | [Latest recovery commit](https://github.com/hsdarestani/apluscard/commits/recovery/lounge-rewards-android-20261229) · [PR #104](https://github.com/hsdarestani/apluscard/pull/104) |
| Application | `de.aplussolution.samscard` · existing Play record only |
| Last known release | [Build 31202457235](https://github.com/hsdarestani/apluscard/actions/runs/31202457235) and [publish 31202855423](https://github.com/hsdarestani/apluscard/actions/runs/31202855423) succeeded. The production trigger specifies 1.0.3 (6). 1.0.4 (7) is provisional pending App Bundle Explorer confirmation. |
| Corrections / CI | Android ticket artwork, adaptive and themed icons, splash, fallback, FCM icon and labels regenerated locally. iOS configuration matches the base. WebView, legal app labels, MFA, FCM and account email presentation changed only on Android. 184 existing tests and 5 new checks pass locally. |
| Appeal | Previous response followed by suspension per owner. Previous ticket `4-7241000042124` per owner. Suspension reported under Impersonation. No new submission or decision. |
| Access | [Publisher inventory 52501974622](https://github.com/hsdarestani/apluscard/actions/runs/52501974622) returned HTTP 403 “The app is suspended.” No edit was opened. Gmail and Console still needed. |

## Signed recovery candidate

- Source `a682cf050bf69194722fdeff73536279e4fdca0b`. [Build 52502788052](https://github.com/hsdarestani/apluscard/actions/runs/52502788052) succeeded. [Artifact 18137212459](https://github.com/hsdarestani/apluscard/actions/runs/52502788052/artifacts/18137212459) includes the signed AAB, universal APK, checksums and extracted artwork. Expires 28 January 2027.
- Android 1.0.4 (7), target SDK 36. Package, both labels, release manifest, Firebase client, 26 compiled images and both adaptive layouts checked. Bundle and APK match the existing upload key. Google Play signs distributed builds separately.
- AAB SHA-256 `3d40a41d16fd1e890422678b4658a7ba9b5b291d4e4062c8c173a8a9c3d23e82`
- Universal APK SHA-256 `9d84d81011f214a8eebb578e94a66b9645a48a73ac60a6a237b025738e70fe9a`
- Upload certificate SHA-256 `470a8847cd64b8637dee12aba293e58304117ddfdf9cf21897a1a5b2788f3f60`
- PR Django and PostgreSQL passed on the signing revision. [Dependency audit](https://github.com/hsdarestani/apluscard/actions/runs/52502796750) reported 48 findings across two pre-existing backend dependencies. No iOS jobs ran. An existing iOS workflow validation failure has zero jobs.

## Next steps

1. Google blocks Publisher edits. Confirm highest uploaded code, all tracks and listing assets. Do not retry the historical publishing trigger.
2. Validate backend CI, release the Android presentation and check it on an emulator. Venue names and legally required provider details remain factual. No account or ledger changes.
3. Use the existing verified APK for installed testing. Rebuild only for a native change or different Play code.
4. Review the enforcement and previous case. Submit an evidence-based request for the existing application. Upload only if Google allows an update. Check every track before any release.

Keep private correspondence, sign-in details, keys, user records and personal screenshots out of this public repository.
