# AstraSignal — Architecture

Status: milestone 1 (environment and source code). No changes to Signal code yet.

Legend: **[V]** — verified against the sources in this repository; **[U]** — not verified.

## 1. Principles

1. **One specification, two native implementations.** Functional requirements and feature IDs (G2, P1, A8…) are shared and live in `docs/ASTRASIGNAL_FUNCTIONAL_SPECIFICATION.md` and `docs/ASTRASIGNAL_FEATURE_CHECKLIST.md`. Code is written separately in Swift (iOS) and Kotlin/Java (Android). Code is not copied between platforms.
2. **Signal's protocol and cryptography are not changed.** Both platforms use libsignal 0.108.8 [V: `ios` SPM `LibSignalClient`, `android/gradle/libs.versions.toml:31`]. No custom protocol and no replacement of the encryption.
3. **The server is only the Signal server.** External servers (AstraGram streaks, badges, gifts) are not connected without the project owner's explicit approval.
4. **Security over parity.** If an AstraGram feature cannot be built without weakening E2EE, disappearing messages, view-once, or authentication, it is not built. The decision is recorded in the specification.
5. **Minimal intervention.** New features are added as separate modules or files with the `Astra` prefix. This keeps upstream merges clean. Existing Signal components are not rewritten without justification.

## 2. Workspace structure

```
AstraSignal/
├── ios/        — git: Signal-iOS, remote "upstream", branch astra-signal-ios
├── android/    — git: Signal-Android, remote "upstream", branch astra-signal-android
├── docs/       — shared specification, checklist, architecture, build status, roadmap
├── scripts/    — build and upstream sync
└── .build/     — build artifacts, logs, JDK 21 (not in git)
```

Location: `/Users/dedsec/Developer/AstraSignal` (the real directory). `/Users/dedsec/Documents/Signal Clone/AstraSignal` is a symbolic link to it. **The workspace path must not contain spaces:** the Signal-iOS build script `Scripts/update_plist_info.sh` runs `cd $PROJECT_DIR` without quotes, and Xcode resolves symbolic links to the real path (details in BUILD_STATUS.md).

`ios/` and `android/` are independent git repositories. The root `AstraSignal/` is not a git repository yet (see open question 1 in BUILD_STATUS.md).

Syncing with upstream: `git fetch upstream && git merge upstream/main` on the `astra-signal-*` branch. Push to upstream is disabled: `remote.upstream.pushurl = DISABLED-do-not-push-to-upstream`.

## 3. iOS

| Aspect | Fact | |
|---|---|---|
| Language | Swift (primary), about 72 ObjC files in SignalServiceKit | [V] |
| Build | `Signal.xcworkspace`, Swift Package Manager (no CocoaPods or Bazel) | [V] |
| Xcode | 27.2 required (`.xcode-version`); 27.2 (27B52) installed | [V] |
| Minimum iOS | 15.0 (`IPHONEOS_DEPLOYMENT_TARGET`) | [V] |
| Targets | `Signal`, `SignalNSE` (Notification Service Extension), `SignalShareExtension` | [V] |
| Modules | `SignalServiceKit` (protocol, DB, network), `SignalUI` (shared UI), `Signal/` (app) | [V] |
| SPM packages | LibSignalClient, SignalRingRTC, GRDB, SQLCipher, SwiftProtobuf, MobileCoin, SDWebImage, Lottie, etc. | [V: resolve log] |
| Protocol | libsignal: X3DH, Double Ratchet (`SignalServiceKit/Axolotl/`), sealed sender (`MessageSender.swift`) | [V] |
| DB | GRDB on top of SQLCipher (`GRDBDatabaseStorageAdapter.swift`), 48-byte key in Keychain | [V] |
| Attachments | Per-file AES encryption, `attachment_files/` directory | [V] |
| Settings | Key-value stores in the DB; some are synced via StorageService | [V] |
| Push | APNs + websocket, NSE | [V] |
| Signing | `DEVELOPMENT_TEAM = U68MSDN6DR` (Signal's team), `SIGNAL_BUNDLEID_PREFIX = org.whispersystems` | [V] |

**AstraSignal extension points on iOS (preliminary, verify before implementing):**
- Read receipts and typing indicator: `OWSReceiptManager`, `TypingIndicatorsImpl`, `PrivacySettingsViewController` (G2, G7, G8).
- Stories: `StoryManager.areViewReceiptsEnabled` (G6).
- Screen lock: `ScreenLock` + `LAContext` (P1, P2).
- Message sending: `MessageSender` (E4, the point before encryption).
- New AstraSignal settings: a separate key-value store in the encrypted DB, not `UserDefaults`.

## 4. Android

| Aspect | Fact | |
|---|---|---|
| Language | Kotlin 2.2.20 and Java: `app/src/main` has 2718 `.kt` and 1071 `.java` | [V] |
| Build | Gradle 9.6.0 (wrapper), Android Gradle Plugin 9.4.0 | [V] |
| JDK | Java 21 (`javaVersion = "21"`, `jvmToolchain` in the `core/*`, `lintchecks`, `fast-lint` modules) | [V] |
| SDK | compileSdk 37, targetSdk 36, minSdk 23, build-tools 36.0.0, NDK 28.0.13004108 | [V: `libs.versions.toml`] |
| Flavors | `distribution`: play, website, github, nightly; `environment`: prod, staging | [V: `app/build.gradle.kts:454–495`] |
| Modules | `app`, `core:*` (util, network, ui, database, serialization), `lib:*` (libsignal-service, storage, contacts, …), `feature:*` (app-settings, registration, camera, …) | [V: `settings.gradle.kts`] |
| Protocol | `org.signal:libsignal-android` 0.108.8; `lib/libsignal-service` | [V] |
| DB | SQLCipher for Android 4.17.0; `SignalDatabase.kt`; secret via `DatabaseSecretProvider` + `KeyStoreHelper` (Android Keystore) | [V] |
| Settings | `SignalStore` and `keyvalue/SettingsValues.kt` | [V] |
| Push | FCM (`gcm/FcmReceiveService.java`); without Play Services — websocket in the foreground service `IncomingMessageObserver.ForegroundService` | [V] |
| Calls | RingRTC 2.77.0 | [V] |
| License | AGPL-3.0 | [V] |

**Existing equivalents of AstraGram features that iOS lacks:**
- **Incognito keyboard** (`SettingsValues.isIncognitoKeyboardEnabled`, `IME_FLAG_NO_PERSONALIZED_LEARNING`) [V]. This is a legitimate Android equivalent of P4: the keyboard is told not to remember input. A full ban on third-party keyboards is also impossible on Android.
- **Screen security** (`isScreenSecurityEnabled`, `FLAG_SECURE`, `TemporaryScreenshotSecurity.kt`) [V]. An OS-level equivalent of P3/P5.
- **No-FCM mode** (websocket in a foreground service) [V]. A legitimate replacement for "keep-alive" (O14) on Android, without the silent-audio trick.

**Extension points on Android (preliminary):**
- Receipts, typing, stories: `messages/ReceiptMessageProcessor.kt`, `DataMessageProcessor.kt`, `SettingsValues`, `StoryValues` (G2, G6–G8).
- Screen lock: `service/KeyCachingService.java`, `PassphrasePromptActivity.java` (P1, P2).
- Clipboard: `components/ComposeText.java` and others (P9; Android 13+ has `ClipDescription.EXTRA_IS_SENSITIVE`).
- Link previews: `linkpreview/LinkPreviewRepository` (P8).
- Remote deletion and view-once messages: `database/MessageTable.kt`, `MessageRecord.java`. These places are not changed (see section 6).

## 5. Shared feature model

Each feature has one ID and one row in the checklist. Status is tracked per platform:

| ID | Requirement (shared) | iOS | Android | Platform limitation |
|---|---|---|---|---|
| example: P4 | Do not let the keyboard remember input | secure entry fields only | incognito keyboard (already exists) | iOS cannot forbid third-party keyboards |

Definition of done: a feature is closed when it works on both platforms **or** one platform's limitation is explicitly recorded in the checklist.

Shared conventions:
- The `Astra` prefix for new types and files on both platforms.
- All new settings are stored in the platform's encrypted DB (GRDB/SQLCipher on iOS, SignalStore/SQLCipher on Android), not in `UserDefaults` or `SharedPreferences`.
- Secrets (AI API key, etc.) go in Keychain (iOS) and Android Keystore (Android).
- A new feature is off by default if it changes what the other party sees.
- Feature flags are local, with no Signal remote config (its server belongs to Signal).

## 6. Immutable parts

These parts are not changed by any feature:
- libsignal and everything that builds, encrypts, or verifies messages (`SignalServiceKit/Axolotl/`, `MessageSender`; `lib/libsignal-service`).
- Registration, PIN, SVR, device linking.
- Encryption of the local DB and attachments.
- The semantics of disappearing messages, view-once, and delete-for-everyone (D1, D2, D5, D6 are marked "do not build" in the specification).
- Screenshot protection (P6 "do not build").

## 7. License and brand

Both repositories are under AGPL-3.0 [V: `LICENSE`]. AstraSignal, as a derivative work, inherits AGPL, including the obligation to provide source code to users. Use of the Signal name and logo in a fork is governed by Signal's trademark; the policy has not been checked [U]. Rebranding is a separate decision, outside milestone 1.

Important: AstraSignal builds cannot use Signal's APNs and FCM credentials. Push will not work in a custom build without its own infrastructure, and that would require a Signal server (see BUILD_STATUS.md, section "Limitations").
