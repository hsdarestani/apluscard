#!/usr/bin/env bash
# Publisher command for the new, Android-only LoungePlus release.
# Do not synthesize Firebase configuration or fall back to the suspended package.
set -Eeuo pipefail
umask 077
cd "$(dirname "$0")/../.."
export ANDROID_VERSION_NAME="${APP_VERSION_NAME:?Publisher release version is required}"
export ANDROID_VERSION_CODE="${APP_BUILD_NUMBER:?Publisher build number is required}"
config_tmp="$(mktemp)"
key_tmp=""
trap 'rm -f "$config_tmp"; if [ -n "$key_tmp" ]; then rm -f "$key_tmp"; fi' EXIT
if [ -n "${LOUNGEPLUS_GOOGLE_SERVICES_JSON_BASE64:-}" ]; then
  printf '%s' "$LOUNGEPLUS_GOOGLE_SERVICES_JSON_BASE64" | base64 --decode > "$config_tmp"
elif [ -n "${LOUNGEPLUS_GOOGLE_SERVICES_JSON_PATH:-}" ]; then
  cp "$LOUNGEPLUS_GOOGLE_SERVICES_JSON_PATH" "$config_tmp"
else
  echo 'Missing official LoungePlus Firebase configuration.' >&2; exit 1
fi
python3 - "$config_tmp" <<'PY'
import json,sys
data=json.load(open(sys.argv[1]))
assert any(c.get("client_info",{}).get("android_client_info",{}).get("package_name")=="de.aplussolution.loungeplus" for c in data.get("client",[])), "Firebase config must match new package"
PY
if [ -z "${ANDROID_KEYSTORE_PATH:-}" ]; then
  key_tmp="$(mktemp)"
  printf '%s' "${ANDROID_KEYSTORE_BASE64:?Publisher-provided upload key is required}" | base64 --decode > "$key_tmp"
  export ANDROID_KEYSTORE_PATH="$key_tmp"
fi
test -s "$ANDROID_KEYSTORE_PATH"
: "${ANDROID_KEYSTORE_PASSWORD:?}" "${ANDROID_KEY_ALIAS:?}" "${ANDROID_KEY_PASSWORD:?}"
export ANDROID_KEYSTORE_PATH="$(realpath "$ANDROID_KEYSTORE_PATH")"
(
  cd mobile
  npm install --no-audit --no-fund
  rm -rf android
  npx cap add android
  npx cap sync android
  npm run assets:android
  cp "$config_tmp" android/app/google-services.json
  cp ci/sams-release-signing.gradle android/app/
  printf '\napply from: "sams-release-signing.gradle"\n' >> android/app/build.gradle
  python3 - <<'PY'
from pathlib import Path
p=Path("android/app/src/main/AndroidManifest.xml")
s=p.read_text()
permissions=[]
if "android.permission.CAMERA" not in s:
    permissions.extend(['<uses-permission android:name="android.permission.CAMERA" />','<uses-feature android:name="android.hardware.camera.any" android:required="false" />'])
if "android.permission.USE_BIOMETRIC" not in s:
    permissions.append('<uses-permission android:name="android.permission.USE_BIOMETRIC" />')
if permissions:
    end=s.index(">",s.index("<manifest"))+1
    s=s[:end]+"\n"+"\n".join(permissions)+s[end:]
    p.write_text(s)
PY
  cd android
  chmod +x gradlew
  ./gradlew :app:bundleRelease --no-daemon --stacktrace
)
export GITHUB_SHA="$(git rev-parse HEAD)"
bash mobile/ci/verify-android.sh
