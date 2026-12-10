<p align="center">
  <img src="docs/icons.svg" alt="AstraSignal app icons" width="720">
</p>

<h1 align="center">AstraSignal</h1>

<p align="center">
  <b>Signal, with the privacy controls you wish it had.</b><br>
  Ghost Mode · kept deleted messages · link-tracker removal · clipboard protection · Monochrome · 24 app icons<br>
  for <b>Android</b> and <b>iPhone</b>, end-to-end encrypted exactly like Signal.
</p>

<p align="center">
  <a href="https://github.com/dedsec-reth0/AstraSignal/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/dedsec-reth0/AstraSignal?label=download&color=000000"></a>
  <a href="LICENSE"><img alt="License: AGPL-3.0" src="https://img.shields.io/badge/license-AGPL--3.0-000000"></a>
  <a href="https://github.com/dedsec-reth0/AstraSignal-Android"><img alt="Android source" src="https://img.shields.io/badge/source-Android-000000?logo=android"></a>
  <a href="https://github.com/dedsec-reth0/AstraSignal-iOS"><img alt="iOS source" src="https://img.shields.io/badge/source-iOS-000000?logo=apple"></a>
</p>

---

AstraSignal is an unofficial, open-source build of [Signal](https://signal.org) for Android and iOS. It ports the
privacy and personalization features of [AstraGram](https://github.com/dedsec-reth0/astragram) to Signal **without
touching Signal's cryptography**: messages, calls and backups are protected by the same Signal Protocol, the same
servers and the same encrypted local storage as the official apps.

Every AstraSignal option lives in one place: **Settings → AstraSignal**. Everything is off by default except link-tracker removal
and the new icon, and Signal's own screens are left as they are.

## Features

| | Feature | How it works |
|---|---|---|
| 👻 | **Ghost Mode** | Signal sends small control messages about what you do. AstraSignal stops them *before they are sent*; you still see what others do. Five switches: no read receipts · mark as read only when you reply (held receipts are released together) · no "played/opened" receipts for voice notes and view-once media · no story-view receipts · no typing indicator. |
| 🗑 | **Kept deleted messages** | When **someone else** deletes a message for everyone, it stays in the chat marked *Deleted · time* and is copied to an encrypted log on your device. Your own deletions work as usual. |
| 🔗 | **Link-tracker removal** | Links you open from messages lose tracking parameters (`utm_*`, `fbclid`, `gclid` and dozens more). The message itself is not changed. |
| 📋 | **Clipboard protection** | Text you copy in Signal is cleared from the clipboard after one minute (unless you copied something else meanwhile). |
| 👆 | **Double-tap action** | Choose what a double tap on a message does: edit (Signal's default), reply, copy, forward, "edit mine / reply to others", or nothing. |
| ⚫ | **Monochrome** | Black, white and grays instead of Signal blue: buttons, links, switches and your bubbles. Red stays for destructive actions. |
| ✦ | **24 app icons** | A minimal black-and-white star by default, plus 23 more (star, polaris, sparkle, bubble, orbit, crescent, ghost, constellation × 3 palettes). Generated from code: [`scripts/generate-icons.py`](scripts/generate-icons.py). |
| 🔗 | **Use it next to official Signal** | Signal allows one primary phone per number. Tap **Link your account** (Android) or **Link this device** (iPhone) on the first screen and scan the code from official Signal → *Settings → Linked devices*: AstraSignal joins your account as a linked device, like Signal Desktop, and both apps stay signed in. Signal only offers this on tablets. Official Signal on the **same phone**? Tap **Show code on a computer**: the code opens as a big QR code in your computer's browser ([`docs/link`](docs/link), drawn locally, never uploaded). |
| 🔄 | **Auto-update (Android)** | Every 6 hours the app reads [`latest.json`](https://github.com/dedsec-reth0/AstraSignal/releases/latest/download/latest.json) from the latest release, downloads a newer APK over Wi-Fi, checks its SHA-256 (and Android checks the signature) and installs it. *Settings → AstraSignal → Updates → Check for updates* does it on demand. |

Per-feature design notes: [`docs/features/`](docs/features).

## Download

Get the files from the **[latest release](https://github.com/dedsec-reth0/AstraSignal/releases/latest)**.

**Android** — `AstraSignal-android-<version>-arm64-v8a.apk`
1. Open the APK on the phone and allow installs from that source.
2. Register with your phone number. Later versions install themselves (see *Auto-update*).

**iPhone** — `AstraSignal-ios-<version>-unsigned.ipa`
The IPA is unsigned: Apple only runs signed apps, so it is signed when you install it.
- **LiveContainer**, **AltStore**, **SideStore** or **Sideloadly** with your Apple ID (free signatures last 7 days).
- Or your own Apple Developer team.

AstraSignal installs **next to** the official Signal app (its own id, `com.dedsec.astrasignal`). An account can be
active on one phone at a time, as with Signal.

### Known limitations
- **Push notifications** use Signal's push credentials, which only work for Signal's own apps. Android falls back to
  Signal's built-in persistent connection; on iPhone messages arrive while the app is open or refreshed in the background.
- In **LiveContainer** the app icon is chosen by LiveContainer, not by the app.
- Current builds are debug-signed (large APK). Details: [`docs/INSTALL.md`](docs/INSTALL.md).

## Security principles

- No change to the Signal Protocol, registration, authentication or encrypted storage.
- AstraSignal data (held receipts, deleted-message log) is kept in a separate **SQLCipher-encrypted** database on Android
  and in Signal's encrypted database on iOS.
- No analytics, no third-party services, no extra servers. The only new network request is the Android update check
  against this GitHub repository.
- Disappearing messages and view-once media keep their semantics.

## Source code

| Repository | What |
|---|---|
| [`AstraSignal-Android`](https://github.com/dedsec-reth0/AstraSignal-Android) | Fork of [signalapp/Signal-Android](https://github.com/signalapp/Signal-Android), branch `astrasignal` |
| [`AstraSignal-iOS`](https://github.com/dedsec-reth0/AstraSignal-iOS) | Fork of [signalapp/Signal-iOS](https://github.com/signalapp/Signal-iOS), branch `astrasignal` |
| this repository | docs, build/release scripts, icon generator; `android/` and `ios/` are submodules |

AstraSignal code is kept in `astra/` / `AstraSignal/` folders, with small, marked hooks in Signal's code, so upstream
Signal releases can be merged regularly ([`scripts/sync-upstream.sh`](scripts/sync-upstream.sh)).

```sh
git clone --recurse-submodules https://github.com/dedsec-reth0/AstraSignal.git
cd AstraSignal
scripts/build-android.sh          # Android (JDK 21, Android SDK)
scripts/build-ios.sh              # iOS (Xcode)
```

More: [architecture](docs/ARCHITECTURE.md) · [build status](docs/BUILD_STATUS.md) · [roadmap](docs/DEVELOPMENT_ROADMAP.md) ·
[feature checklist](docs/ASTRASIGNAL_FEATURE_CHECKLIST.md) · [functional specification](docs/ASTRASIGNAL_FUNCTIONAL_SPECIFICATION.md)

## License and credits

AstraSignal is licensed under the **GNU AGPL v3**, like Signal. See [LICENSE](LICENSE).

Built on [Signal-Android](https://github.com/signalapp/Signal-Android) and [Signal-iOS](https://github.com/signalapp/Signal-iOS)
by Signal Messenger, LLC. Feature ideas from [AstraGram](https://github.com/dedsec-reth0/astragram).

> AstraSignal is an independent project. It is **not affiliated with, endorsed by or supported by Signal Messenger, LLC**.
> "Signal" is a trademark of Signal Messenger, LLC. Please do not ask Signal for support with AstraSignal.
