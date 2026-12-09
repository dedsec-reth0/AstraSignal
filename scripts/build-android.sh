#!/bin/sh
# Builds the Signal-Android debug APK (branch astra-signal-android). Requires JDK 21.
set -eu
set -o pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
: "${JAVA_HOME:=$ROOT/.build/toolchains/jdk-21/Contents/Home}"
export JAVA_HOME
VARIANT="${1:-PlayProdDebug}"
cd "$ROOT/android"
[ -f local.properties ] || echo "sdk.dir=$HOME/Library/Android/sdk" > local.properties
./gradlew "assemble$VARIANT" 2>&1 | tee "$ROOT/.build/android-build.log"
find app/build/outputs/apk -name '*.apk' -newer local.properties 2>/dev/null || true
