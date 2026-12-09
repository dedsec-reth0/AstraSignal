# AstraSignal — Build Status

Verification date: 2026-12-08. Milestone 1: the **original** Signal apps were built without changes. After the owner's decisions, the branches contain service commits (identifiers, script fix) — see "Owner decisions".

## Milestone 1 result

| Platform | Build | Launch | Evidence |
|---|---|---|---|
| iOS | **BUILD SUCCEEDED** (Debug, simulator) | Launched in the iPhone 17 Pro simulator, iOS 26.3: welcome screen | `evidence/ios-simulator-launch.png` |
| Android | **BUILD SUCCESSFUL** in 26 min 19 s (`assemblePlayProdDebug`) | Installed and launched in an Android 15 emulator (API 35, arm64): `RegistrationActivity` | `evidence/android-emulator-launch.png` |

Account registration was not performed: it requires a real phone number, and that is the owner's decision (see "Open questions").

## Repositories

| | iOS | Android |
|---|---|---|
| Directory | `AstraSignal/ios` | `AstraSignal/android` |
| Source | https://github.com/signalapp/Signal-iOS | https://github.com/signalapp/Signal-Android |
| Remote | `upstream` (push disabled: `DISABLED-do-not-push-to-upstream`) | same |
| Source branch | `main` | `main` |
| **Source commit** | `bfac545b7c9c0797bed7ef56a6ead8c44fdf6e2d` (2026-12-02, "Update translations") | `a9e65a59fbe7780966d2d3cf15623e9d2a0c2541` (2026-12-03, "Bump version to 8.38.2") |
| Nearest tag | `5.38.0.0-internal` | `v8.38.2` |
| Commits in history | 41 288 | 21 590 |
| Development branch | `astra-signal-ios` | `astra-signal-android` |
| Clone method | full commit history, `--filter=blob:none` (old file contents are fetched on demand) | same |

Tracking updates: `scripts/sync-upstream.sh` runs `fetch` and shows the number of new upstream commits. Merging is done manually.

## Environment

Machine: macOS 27.2.1, Apple Silicon (arm64).

### iOS
| Component | Required (upstream) | Installed |
|---|---|---|
| Xcode | 27.2 (`.xcode-version`) | 27.2 (27B52) ✅ |
| Swift | from Xcode | 6.4.2 |
| SDK | iOS Simulator | iphonesimulator27.2, iphoneos27.2 |
| Minimum iOS | 15.0 | — |
| Dependencies | SPM (resolved automatically): LibSignalClient, SignalRingRTC, GRDB, SQLCipher, SwiftProtobuf, MobileCoin, SDWebImage, libwebp, Lottie, BonMot, PureLayout, CocoaLumberjack, libPhoneNumber, swift-log, blurhash, BinaryDependencies | ✅ |
| Ruby (fastlane) | 3.4.13 (`.ruby-version`) | not needed for local builds |
| Simulators | — | iOS 26.3: iPhone 17 Pro/Pro Max/17/17e/Air; iOS 27.2: iPhone 18 Pro/Pro Max, 17, 17e, Air, Duo |
| Signing | `DEVELOPMENT_TEAM = U68MSDN6DR` (Signal) | not needed for the simulator; a device needs your own Team ID |

### Android
| Component | Required (upstream) | Installed |
|---|---|---|
| JDK | 21 (`javaVersion`, `jvmToolchain`) | Eclipse Temurin 21.0.13.1+2, in `.build/toolchains/jdk-21` (SHA-256 verified) ✅ |
| Gradle | 9.6.0 (wrapper) | 9.6.0 ✅ |
| AGP | 9.4.0 | ✅ |
| Kotlin | 2.2.20 (plugin); embedded Gradle Kotlin 2.3.21 | ✅ |
| compileSdk / targetSdk / minSdk | 37 / 36 / 23 | android-37.0 installed by Gradle automatically ✅ |
| build-tools | 36.0.0 | ✅ |
| NDK | 28.0.13004108 (`libs.versions.toml`) | not needed for `playProdDebug` |
| Android SDK | — | `~/Library/Android/sdk` (new directory; licenses copied from `~/Android/emu-sdk`) |
| Android Studio | — | 2026.2 (the bundled JBR 25 does not fit toolchain 21) |
| Emulator | — | `~/Android/emu-sdk/emulator`; AVD `arizona_research` (API 35, google_apis, arm64) was run **only with `-read-only`** |

## Build commands

iOS (from `AstraSignal/`):
```sh
scripts/build-ios.sh
# equivalent:
cd ios && xcodebuild build -workspace Signal.xcworkspace -scheme Signal -configuration Debug \
  -destination 'generic/platform=iOS Simulator' -derivedDataPath ../.build/ios-DerivedData
```
Result: `.build/ios-DerivedData/Build/Products/Debug-iphonesimulator/Signal.app` (784 MB, bundle id `org.whispersystems.signal`).

Android (from `AstraSignal/`):
```sh
scripts/build-android.sh            # PlayProdDebug by default
# equivalent:
export JAVA_HOME="$PWD/.build/toolchains/jdk-21/Contents/Home"
cd android && ./gradlew assemblePlayProdDebug
```
Result: `android/app/build/outputs/apk/playProd/debug/Signal-Android-play-prod-{arm64-v8a,armeabi-v7a,x86,x86_64,universal}-debug-8.38.2.apk`. The emulator on Apple Silicon uses arm64-v8a (442 MB). Package `org.thoughtcrime.securesms`.

Running in the emulator:
```sh
ANDROID_SDK_ROOT=~/Android/emu-sdk ~/Android/emu-sdk/emulator/emulator -avd arizona_research -read-only -no-snapshot-save
~/Library/Android/sdk/platform-tools/adb install -r <apk>
~/Library/Android/sdk/platform-tools/adb shell monkey -p org.thoughtcrime.securesms -c android.intent.category.LAUNCHER 1
```

## Problems found

### 1. iOS: the build fails if the path contains a space — RESOLVED with a workaround
- **Symptom:** `** BUILD FAILED **`, `PhaseScriptExecution Run Script: update_plist_info (in target 'Signal')`. All the code compiles anyway.
- **Cause:** `ios/Scripts/update_plist_info.sh` runs `cd $PROJECT_DIR` without quotes. The original path `/Users/dedsec/Documents/Signal Clone/...` contains a space.
- **What did not help:** a symbolic link without a space. Xcode resolves the link to the real path, and `PROJECT_DIR` contains the space again.
- **Solution:** the workspace was physically moved to `/Users/dedsec/Developer/AstraSignal`. `/Users/dedsec/Documents/Signal Clone/AstraSignal` is now a symbolic link to it. Signal code was not changed.
- **Fixed in code (owner's decision):** commit `eb8c5293f5` in `astra-signal-ios` — `cd "$PROJECT_DIR"`. Building from a path with a space should now also work; the workspace still stays in a path without spaces.

### 2. Android: no JDK 21 — RESOLVED
There was no system JDK. The JBR 25 bundled with Android Studio does not satisfy `jvmToolchain(21)`, and toolchain auto-download (foojay) is not configured in the project. Temurin 21 was downloaded (`.build/toolchains/jdk-21`).

### 3. The Android SDK was incomplete — RESOLVED
`~/Android/emu-sdk` had only the emulator, platform-tools, and a system image. A separate `~/Library/Android/sdk` was created; Gradle itself installed platform android-37.0 (rev 2), build-tools 36.0.0, and platform-tools 37.0.3.

### Warnings (not errors)
- iOS: 2 `appintentsmetadataprocessor: Metadata extraction skipped` warnings — normal.
- Android: Kotlin warnings about deprecated APIs (`Locale(String, String)` and others) and about experimental AGP options (`enableScreenshotTest`, `enableTestFixturesKotlinSupport`, `disallowKotlinSourceSets`). This is upstream code; we did not change it.

## Owner decisions (2026-12-08) and their verification

| Question | Decision | Done | Verification |
|---|---|---|---|
| Identifiers | `com.dedsec.astrasignal` | iOS: commit `7d087a1a5b`; Android: commit `1263396e69` | both builds passed, both apps launched (see below) |
| Git for the root | local repository | `AstraSignal/` — git, branch `main`; `ios/`, `android/`, `.build/` in `.gitignore` | nothing is pushed |
| `update_plist_info.sh` | fix in a separate commit | `eb8c5293f5` | the iOS build passed |
| Disk | delete only the Android build | `android/app/build` deleted (again after the verification rebuild); arm64 APK saved in `.build/artifacts/` | 39 GB free |

### AstraSignal identifiers

| | iOS | Android |
|---|---|---|
| App | `com.dedsec.astrasignal` | `com.dedsec.astrasignal` (`applicationId` in `defaultConfig`) |
| Extensions | `com.dedsec.astrasignal.SignalNSE`, `com.dedsec.astrasignal.shareextension` | — |
| Prefix / namespace | `SIGNAL_BUNDLEID_PREFIX = com.dedsec` | `namespace = org.thoughtcrime.securesms` (unchanged: the package of the R/BuildConfig classes) |
| App group / keychain | `group.com.dedsec.signal.group`, `<TeamID>.com.dedsec.signal` (derived from the prefix, match `TSConstants.applicationGroup`) | permission `com.dedsec.astrasignal.ACCESS_SECRETS` (signature), `granted=true` |
| Staging flavor | `group....staging` | `com.dedsec.astrasignal.staging` |

Verification: both `com.dedsec.astrasignal` and `org.whispersystems.signal` are installed side by side in the iOS simulator; both `com.dedsec.astrasignal` and `org.thoughtcrime.securesms` in the Android emulator. Both AstraSignal apps launch and open registration (`evidence/ios-astrasignal-id-launch.png`, `evidence/android-astrasignal-id-launch.png`). The Android rebuild with the new id took 3 min 17 s (Gradle cache).

What was deliberately not changed: the on-screen app name ("Signal"), icons, the `sgnl://` URL scheme on iOS, and associated domains (`signal.me`, `signal.group`). If both apps are installed on a device, `sgnl://` links may be opened by either one.

## Limitations

1. **Push notifications do not work in a custom build.** APNs (iOS) and FCM (Android) are tied to Signal's certificates and project. Signal says so in `ios/BUILDING.md`. On Android without FCM there is a websocket mode in a foreground service [V: `IncomingMessageObserver.ForegroundService`].
2. **Registration on the Signal server from a custom build has not been verified.** A captcha and SMS confirmation may be required. Development needs test numbers.
3. **FCM on Android does not work with the new applicationId.** `app/src/main/res/values/firebase_messaging.xml` contains Signal's Firebase project, tied to the package `org.thoughtcrime.securesms`. Push requires your own Firebase project; without it the app should fall back to websocket in a foreground service (behavior during registration has not been verified [U]).
4. **iOS on a device** requires your own Apple Developer Team ID (the project currently has `DEVELOPMENT_TEAM = U68MSDN6DR` — Signal's team; the keychain group is built from it) and disabling capabilities unavailable to third parties (Push, Apple Pay, etc., see `ios/BUILDING.md`).
5. **Disk space:** **39 GB (96%)** free. Each Android build creates about 9 GB in `android/app/build`; `.build/ios-DerivedData` is about 10 GB; `~/.gradle` is about 6 GB. Cleanup: `rm -rf .build/ios-DerivedData`, `cd android && ./gradlew clean`.

## Open questions (owner's decision needed)

1. Test phone numbers for registering two accounts on the Signal server (needed for manual feature testing).
2. Your own Apple Developer Team ID for running on an iPhone (not needed for the simulator).
3. Your own Firebase project for push on Android — or we work without FCM (websocket).
4. The on-screen app name ("Signal" → "AstraSignal") — a branding matter, deferred.
