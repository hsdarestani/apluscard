#!/usr/bin/env bash
# Verify the release archive and the universal APK derived from it.
set -Eeuo pipefail
umask 077
bundle=mobile/android/app/build/outputs/bundle/release/app-release.aab
package=de.aplussolution.loungeplus
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
tools="$(find "$ANDROID_HOME/build-tools" -mindepth 1 -maxdepth 1 -type d | sort -V | tail -1)"
mkdir -p evidence
jar="$work/bundletool.jar"
curl -fsSL --retry 3 https://github.com/google/bundletool/releases/download/1.18.3/bundletool-all-1.18.3.jar -o "$jar"
echo "a099cfa1543f55593bc2ed16a70a7c67fe54b1747bb7301f37fdfd6d91028e29  $jar" | sha256sum -c -
jarsigner -verify -certs "$bundle" > "$work/jarsigner"
grep -q 'jar verified' "$work/jarsigner"
if grep -qi 'unsigned entries' "$work/jarsigner"; then exit 1; fi
cert="$(keytool -exportcert -keystore "$ANDROID_KEYSTORE_PATH" -storepass:env ANDROID_KEYSTORE_PASSWORD -alias "$ANDROID_KEY_ALIAS" | sha256sum | cut -d' ' -f1)"
actual="$(keytool -printcert -jarfile "$bundle" -rfc | openssl x509 -outform DER | sha256sum | cut -d' ' -f1)"
test "$cert" = "$actual"
echo "AAB upload certificate SHA-256 $cert" | tee evidence/signature.txt
java -jar "$jar" validate --bundle="$bundle" > "$work/validate"
java -jar "$jar" dump manifest --bundle="$bundle" > "$work/manifest.xml"
python3 - "$work/manifest.xml" <<'PY'
import os, sys, xml.etree.ElementTree as ET
root = ET.parse(sys.argv[1]).getroot()
attr = "{http://schemas.android.com/apk/res/android}"
assert root.get("package") == "de.aplussolution.loungeplus"
assert root.get(attr+"versionCode") == os.environ["ANDROID_VERSION_CODE"]
assert root.get(attr+"versionName") == os.environ["ANDROID_VERSION_NAME"]
app = root.find("application")
assert app.get(attr+"debuggable") != "true" and app.get(attr+"usesCleartextTraffic") != "true"
assert app.get(attr+"icon") and app.get(attr+"roundIcon")
assert any(m.get(attr+"name") == "com.google.firebase.messaging.default_notification_icon" for m in app.findall("meta-data"))
assert {"android.permission.CAMERA", "android.permission.USE_BIOMETRIC", "android.permission.INTERNET", "android.permission.POST_NOTIFICATIONS"} <= {x.get(attr+"name") for x in root.findall("uses-permission")}
print("Bundle manifest verified", root.get("package"), root.get(attr+"versionCode"), root.get(attr+"versionName"))
PY
printf '%s' "$ANDROID_KEYSTORE_PASSWORD" > "$work/store-password"
printf '%s' "$ANDROID_KEY_PASSWORD" > "$work/key-password"
java -jar "$jar" build-apks --bundle="$bundle" --output="$work/release.apks" --mode=universal \
  --ks="$ANDROID_KEYSTORE_PATH" --ks-key-alias="$ANDROID_KEY_ALIAS" \
  --ks-pass="file:$work/store-password" --key-pass="file:$work/key-password"
unzip -p "$work/release.apks" universal.apk > evidence/universal.apk
"$tools/apksigner" verify --verbose --print-certs evidence/universal.apk > "$work/apk-signer"
grep -Fiq "certificate SHA-256 digest: $cert" "$work/apk-signer"
"$tools/aapt" dump badging evidence/universal.apk > "$work/badging"
grep -Fq "package: name='$package' versionCode='$ANDROID_VERSION_CODE' versionName='$ANDROID_VERSION_NAME'" "$work/badging"
grep -Fq "application-label:'LoungePlus Rewards'" "$work/badging"
grep -E '^(package:|application:|application-label:|launchable-activity:|targetSdkVersion:|sdkVersion:)' "$work/badging" | tee evidence/identity.txt
"$tools/aapt2" dump resources evidence/universal.apk > "$work/resources"
if grep -Ei "sam['’]?s[ _-]+(club|lounge|card)|\\bSCL\\b" "$work/resources" "$work/badging"; then exit 1; fi
grep -E ' (string/(app_name|title_activity_main)|mipmap/ic_launcher|drawable/(splash|rewards_splash|ic_stat_rewards)|color/ic_launcher_background)' "$work/resources" > evidence/resources.txt
for resource in ic_launcher_round ic_launcher_foreground ic_launcher_monochrome ic_stat_rewards rewards_splash; do
  grep -q "$resource" evidence/resources.txt
done
mkdir -p "$work/bundle"
unzip -qq "$bundle" 'base/res/*' 'base/assets/*' -d "$work/bundle"
node mobile/ci/check-artwork.cjs "$work/bundle/base" evidence
for item in capacitor.config.json public/index.html; do
  unzip -p evidence/universal.apk "assets/$item" | cmp - "$work/bundle/base/assets/$item"
done
cp "$bundle" evidence/
(cd evidence && sha256sum app-release.aab universal.apk | tee SHA256SUMS)
echo "$GITHUB_SHA" > evidence/revision.txt
