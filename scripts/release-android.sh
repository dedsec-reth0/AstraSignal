#!/bin/bash
# Releases a new AstraSignal version for Android: builds the APK (website build with built-in
# auto-update), and publishes it with latest.json as a release in github.com/dedsec-reth0/AstraSignal.
# Phones find the update on their own (checked every 6 hours, or via "Settings → Updates → Check").
set -euo pipefail
W=/Users/dedsec/Developer/AstraSignal
REPO=dedsec-reth0/AstraSignal
export JAVA_HOME=$W/.build/toolchains/jdk-21/Contents/Home
LAST=$(gh release list --repo "$REPO" --limit 100 --json tagName -q '.[].tagName' | sed -n 's/^astra-\([0-9]*\)$/\1/p' | sort -n | tail -1)
N=$(( ${LAST:-0} + 1 ))
echo "Building astra-$N"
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
# The newest iOS build (scripts/ios-ipa-to-livecontainer.sh) goes into the same release.
ASSETS=("$OUT/$NAME" "$OUT/latest.json")
IPA=$(ls -t "$W"/dist/AstraSignal-ios-*-unsigned.ipa 2>/dev/null | head -1 || true)
IOS_LINE="iPhone: no IPA in this release."
if [ -n "$IPA" ]; then
  IV=$(unzip -p "$IPA" Payload/Signal.app/Info.plist | plutil -extract CFBundleShortVersionString raw -o - - 2>/dev/null || echo ios)
  cp "$IPA" "$OUT/AstraSignal-ios-$IV-unsigned.ipa"
  ASSETS+=("$OUT/AstraSignal-ios-$IV-unsigned.ipa")
  IOS_LINE="iPhone: \`AstraSignal-ios-$IV-unsigned.ipa\` (unsigned: install with LiveContainer, AltStore, SideStore or Sideloadly). SHA-256: \`$(shasum -a 256 "$OUT/AstraSignal-ios-$IV-unsigned.ipa" | cut -d' ' -f1)\`"
fi
NOTES="## Downloads
- Android: \`$NAME\` (arm64-v8a). SHA-256: \`$SHA\`. Installed copies update themselves.
- $IOS_LINE

Install guide: https://github.com/$REPO/blob/main/docs/INSTALL.md
\`latest.json\` is read by the Android app's updater."
gh release create "astra-$N" "${ASSETS[@]}" --repo "$REPO" --title "AstraSignal $VN" --notes "$NOTES" --latest
echo "Published: astra-$N ($VN, versionCode $VC)"
