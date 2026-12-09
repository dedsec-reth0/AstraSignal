#!/bin/bash
# Builds an unsigned IPA (App Store Release) and puts it into LiveContainer on the iPhone (Documents folder).
# Build progress: run scripts/ios-build-progress.sh in another window.
set -euo pipefail
W=/Users/dedsec/Developer/AstraSignal
DEVICE=${ASTRA_IPHONE:-00008140-000224500CE8801C}   # iPhone 0900 (iPhone 16 Pro Max)
LOG=$W/.build/ios-build-device.log
rm -f "$LOG"
cd "$W/ios"
if ! xcodebuild build -workspace Signal.xcworkspace -scheme Signal -configuration "App Store Release" \
    -destination 'generic/platform=iOS' -derivedDataPath "$W/.build/ios-DerivedData-device" \
    CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" > "$LOG" 2>&1; then
  echo "build exit 1" >> "$LOG"; grep " error:" "$LOG" | head; exit 1
fi
echo "build exit 0" >> "$LOG"
git -C "$W/ios" checkout -q -- Signal/Signal-Info.plist  # the build writes build details into it
APP="$W/.build/ios-DerivedData-device/Build/Products/App Store Release-iphoneos/Signal.app"
V=$(/usr/libexec/PlistBuddy -c "Print CFBundleShortVersionString" "$APP/Info.plist")
STAMP=$(date +%m%d-%H%M)
NAME="AstraSignal-ios-${V}-${STAMP}-unsigned.ipa"
T=$(mktemp -d); mkdir "$T/Payload"; ditto "$APP" "$T/Payload/Signal.app"
mkdir -p "$W/dist"; (cd "$T" && ditto -c -k --sequesterRsrc --keepParent Payload "$W/dist/$NAME"); rm -rf "$T"
echo "IPA: $W/dist/$NAME"
LC=$(xcrun devicectl device info apps --device "$DEVICE" 2>/dev/null | grep -o "com\.kdt\.livecontainer[^ ]*" | head -1)
[ -n "$LC" ] || { echo "LiveContainer not found on the iPhone (is the phone connected and unlocked?)"; exit 1; }
xcrun devicectl device copy to --device "$DEVICE" --domain-type appDataContainer --domain-identifier "$LC" \
  --source "$W/dist/$NAME" --destination "Documents/$NAME" > /dev/null
echo "Sent to LiveContainer: Documents/$NAME"
