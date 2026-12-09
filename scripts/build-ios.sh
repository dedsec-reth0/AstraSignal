#!/bin/sh
# Builds Signal-iOS (branch astra-signal-ios) for the simulator. No device signing.
set -eu
set -o pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/ios"
mkdir -p "$ROOT/.build"
xcodebuild -resolvePackageDependencies -workspace Signal.xcworkspace -scheme Signal \
  -derivedDataPath "$ROOT/.build/ios-DerivedData"
xcodebuild build -workspace Signal.xcworkspace -scheme Signal -configuration Debug \
  -destination 'generic/platform=iOS Simulator' \
  -derivedDataPath "$ROOT/.build/ios-DerivedData" 2>&1 | tee "$ROOT/.build/ios-build.log"
echo "App: $ROOT/.build/ios-DerivedData/Build/Products/Debug-iphonesimulator/Signal.app"
