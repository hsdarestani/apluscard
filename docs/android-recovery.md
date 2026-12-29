# Lounge Rewards Android recovery · 29 December 2026

| Item | Verified state |
| --- | --- |
| Source | `90825a93adcac7d3c72d276fadb74b484979b1b3` on main |
| Current revision | [Latest recovery commit](https://github.com/hsdarestani/apluscard/commits/recovery/lounge-rewards-android-20261229) · [PR #104](https://github.com/hsdarestani/apluscard/pull/104) |
| Application | `de.aplussolution.samscard` · existing Play record only |
| Last known release | [Build 31202457235](https://github.com/hsdarestani/apluscard/actions/runs/31202457235) and [publish 31202855423](https://github.com/hsdarestani/apluscard/actions/runs/31202855423) succeeded. The production trigger specifies 1.0.3 (6). 1.0.4 (7) is provisional pending App Bundle Explorer confirmation. |
| Corrections / CI | Android ticket artwork, adaptive and themed icons, splash, fallback, FCM icon and labels regenerated locally. iOS configuration matches the base. WebView, legal app labels, MFA, FCM and account email presentation changed only on Android. 184 existing tests and 5 new checks pass locally. |
| Appeal | Verified Console: Suspended under Impersonation on 29 December 2026; latest finding is Launch / On Device Icon. Existing support case `4-7241000042124` shows appeal reply sent. Test and release disabled; no fresh appeal button. Reinstatement requested by reply to existing Google support case on 29 December; no new decision. |
| Access | [Publisher inventory 52501974622](https://github.com/hsdarestani/apluscard/actions/runs/52501974622) returned HTTP 403 “The app is suspended.” No edit was opened. Enforcement and previous case verified via authorized Gmail and Play Console; inventory unavailable while suspended. |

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

## Continuation · 29 December 2026

- Main at start: `646bd62ff6d7f160c5bde6a1497325373f09983f`; [PR #104](https://github.com/hsdarestani/apluscard/pull/104) merged. [Production deployment 52504493242](https://github.com/hsdarestani/apluscard/actions/runs/52504493242) Django and STRATO jobs succeeded, including public UI verification. No redeployment or iOS build attempted.
- [Device run 52503965197](https://github.com/hsdarestani/apluscard/actions/runs/52503965197) verified signed checksum but the emulator could not find `rewards.ini`. Explicit isolated ANDROID_USER_HOME/ANDROID_AVD_HOME, AVD path and registration assertions committed at `00278021ad7024b038beb40290f2cee8f57acc45`. [Retry 52506149155](https://github.com/hsdarestani/apluscard/actions/runs/52506149155) passed against original signed artifact; no rebuild.
- [Policy status](https://play.google.com/console/u/0/developers/5407401102636608516/app/4976350781853284394/policy-center) confirms the existing record is suspended. The prior appeal received a reply; no new native upload permitted. Highest uploaded versionCode and tracks cannot yet be independently verified.
- Push smoke runs 52505014843 and 52505014864 failed connecting to SSH port 22, before executing the smoke checks. Investigation ongoing; avoid sending notifications to actual customers.
- Dependency audit identified djangorestframework 3.16.1 and Pillow 12.3.0; reported fully patched versions 3.18.2 and 13.0.0 respectively. Patch candidate must pass dependency, Django, PostgreSQL and static security checks before any release.

### Verified continuation results

- [Signed APK device acceptance 52506149155](https://github.com/hsdarestani/apluscard/actions/runs/52506149155) passed on Android 35. Exact APK 1.0.4 (7), launcher/app-info icon, Android label, landing, login and empty form exercised. [Artifact 18136524718](https://github.com/hsdarestani/apluscard/actions/runs/52506149155/artifacts/18136524718) contains device screenshots. Installed app-info, launcher, landing and login screenshots visually inspected: gold ticket logo and Lounge Rewards title. Initial still frames missed native splash; successful [cold-launch run 52508249645](https://github.com/hsdarestani/apluscard/actions/runs/52508249645) captured the original signed APK's Android splash, visually inspected frames 02 and 08: gold ticket centered on dark purple, no legacy SCL icon. [Artifact 18139836239](https://github.com/hsdarestani/apluscard/actions/runs/52508249645/artifacts/18139836239). No rebuild or iOS build.
- Google Play reinstatement request sent in existing case on 29 December. A second follow-up included verified device App info and login screenshots as attachments (no user records). No fresh appeal button; Test and release disabled; Google decision pending. Keep existing application only, wait for permission to upload, then verify all tracks/highest versionCode.
- [STRATO read-only run 52506707047](https://github.com/hsdarestani/apluscard/actions/runs/52506707047) and [transaction history check 52507169402](https://github.com/hsdarestani/apluscard/actions/runs/52507169402) confirmed live SHA `646bd62ff6d7f160c5bde6a1497325373f09983f`, expected Android/iOS login branding, HTTPS/health, PostgreSQL, running web and push-worker, Firebase OAuth and APNs provider token, 12 Android and 85 iOS active devices. Queue: 2,403 SENT, 960 SKIPPED, no other statuses; 1,355 historical successful payment-related notification deliveries. Earlier SSH refusal is no longer reproducible with canonical STRATO configuration, explicit port and bounded connection checks. Management smoke marker present; transaction smoke marker absent. There are zero active marked test wallets. No new push or payment was generated; no existing accounts or ledger entries were altered. Historical one-time smoke workflows changed on recovery branch to require deliberate manual test-target confirmation instead of auto-running on every deployment.
- Existing authenticated Django test exercises member login, dashboard, QR, receipts, and Android/iOS notification branding. Actual signed native authenticated checks still blocked by absence of an authorized marked QA account. Prepared QA workflow uses Actions secrets `LOUNGE_QA_USERNAME` and `LOUNGE_QA_PASSWORD`, requires existing marked non-staff account, and does not upload authenticated screenshots or tokens. Owner asked for authorization to provision a synthetic zero-balance account if desired; production purge is disabled.
- Dependency candidate DRF 3.18.2 and Pillow 13.0.0 reduced 48 findings to 1 [Audit 52506712807](https://github.com/hsdarestani/apluscard/actions/runs/52506712807). Residual [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) has no released fix as of 29 December, affects specific ImageMath arithmetic; check Python application code for ImageMath and keep Bandit running even when dependency audit flags residual vulnerability. No broad audit waiver. [PR #105](https://github.com/hsdarestani/apluscard/pull/105) pending final tests and safe release; Production remains at the verified prior deployment.

### Final technical checkpoint

- Exact tested source head `ed5129ab57538ab388ec49f3f051d749e8162761`: [Django regression 52508254162](https://github.com/hsdarestani/apluscard/actions/runs/52508254162) and [PostgreSQL regression 52508254201](https://github.com/hsdarestani/apluscard/actions/runs/52508254201) succeeded. [Audit 52508254071](https://github.com/hsdarestani/apluscard/actions/runs/52508254071) retains exactly one unpatched upstream CVE, confirms no application ImageMath references and passes both Bandit static checks. No audit suppression. Security dependency updates resolve 47 findings; ordinary merge/deploy controls remain in force.
- Authenticated native tests and fresh test-target push receipt remain BLOCKED without authorized marked QA account. Do not treat backend regression, historical delivery or unauthenticated device evidence as authenticated native acceptance. No Android rebuild, iOS build/submission, account modifications, or prohibited Play upload. Google decision is pending; verify tracks and code after reinstatement. For deployment evidence see PR #105 and its resulting main CI, rather than trigger duplicate deployment solely to update this document.
