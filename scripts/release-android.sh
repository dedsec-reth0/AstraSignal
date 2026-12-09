#!/bin/bash
# Выпускает новую версию AstraSignal для Android: собирает APK (website-сборка со встроенным
# автообновлением), выкладывает его и latest.json релизом в github.com/dedsec-reth0/astrasignal-releases.
# Телефоны находят обновление сами (проверка раз в 6 часов или «Настройки → Обновления → Проверить»).
set -euo pipefail
W=/Users/dedsec/Developer/AstraSignal
REPO=dedsec-reth0/astrasignal-releases
export JAVA_HOME=$W/.build/toolchains/jdk-21/Contents/Home
LAST=$(gh release list --repo "$REPO" --limit 100 --json tagName -q '.[].tagName' | sed -n 's/^astra-\([0-9]*\)$/\1/p' | sort -n | tail -1)
N=$(( ${LAST:-0} + 1 ))
echo "Сборка astra-$N"
cd "$W/android"
rm -rf app/build/outputs/apk/websiteProd/debug
./gradlew -q assembleWebsiteProdDebug -PastraBuild=$N
APK=$(ls app/build/outputs/apk/websiteProd/debug/*arm64-v8a*.apk | head -1)
AAPT=$(ls -d "$HOME"/Library/Android/sdk/build-tools/*/ | sort -V | tail -1)aapt2
VC=$("$AAPT" dump badging "$APK" | sed -n "s/.*versionCode='\([0-9]*\)'.*/\1/p")
VN=$("$AAPT" dump badging "$APK" | sed -n "s/.*versionName='\([^']*\)'.*/\1/p")
OUT=$W/dist/release-astra-$N; mkdir -p "$OUT"
NAME=AstraSignal-android-$VN-arm64-v8a.apk
cp "$APK" "$OUT/$NAME"
SHA=$(shasum -a 256 "$OUT/$NAME" | cut -d' ' -f1)
cat > "$OUT/latest.json" <<JSON
{
  "versionCode": $VC,
  "versionName": "$VN",
  "url": "https://github.com/$REPO/releases/download/astra-$N/$NAME",
  "sha256sum": "$SHA",
  "uploadTimestamp": $(date +%s)000
}
JSON
gh release create "astra-$N" "$OUT/$NAME" "$OUT/latest.json" --repo "$REPO" --title "AstraSignal $VN" \
  --notes "Android: $NAME (arm64). SHA-256: $SHA" --latest
echo "Опубликовано: astra-$N ($VN, versionCode $VC)"
