# Installing AstraSignal

Download from the [latest release](https://github.com/dedsec-reth0/AstraSignal/releases/latest).

| Platform | File | Signature |
|---|---|---|
| Android | `AstraSignal-android-<version>-arm64-v8a.apk` | AstraSignal debug key (same key for every release, so updates install over each other) |
| iOS | `AstraSignal-ios-<version>-unsigned.ipa` | **unsigned**: signed by your sideloading tool at install time |

Both install **alongside the official Signal app** (their own id, `com.dedsec.astrasignal`) and use Signal's servers.
The name under the icon is still "Signal" for now.

## Android

1. Download the APK on the phone (arm64-v8a fits almost every phone from recent years).
2. Open it and allow installs from that source ("Install unknown apps").
3. Register with your phone number.

**Updates.** Every 6 hours, and on *Settings → AstraSignal → Updates → Check for updates*, the app reads `latest.json` from the
latest release. A newer version is downloaded over Wi-Fi, its SHA-256 is checked, Android checks that it is signed with
the same key, and it is installed (silently on Android 12+ once AstraSignal installed itself; otherwise after a tap).

Limitations:
- Push via Firebase does not work (Signal's Firebase project belongs to Signal's package). Signal falls back to its
  persistent connection: messages arrive while the app may run in the background.
- Releases are debug builds (≈ 200 MB). A smaller release build needs a dedicated signing key, and switching keys would
  require reinstalling once.

## iPhone

The IPA is unsigned: iOS only runs signed apps. Choose one:

- **LiveContainer**: tap **+** and pick the IPA. No re-signing every 7 days. The home-screen icon is LiveContainer's.
- **AltStore / SideStore / Sideloadly** with your Apple ID: free signatures last 7 days; AltStore and SideStore re-sign
  automatically.
- **Your own Apple Developer team** ($99/year): one-year signature; build a signed IPA from the project.

Limitations:
- Push notifications (APNs) need Signal's certificate, so they do not work. Registration uses Signal's no-push path:
  the app fetches messages while it is open or refreshed in the background.
- With free signing, app groups and the keychain group are rewritten by the signing tool; the notification and share
  extensions may not start.

## Building it yourself

```sh
git clone --recurse-submodules https://github.com/dedsec-reth0/AstraSignal.git
cd AstraSignal
scripts/build-android.sh                 # debug APK
scripts/ios-ipa-to-livecontainer.sh      # unsigned IPA (+ copies it to LiveContainer on a connected iPhone)
scripts/release-android.sh               # maintainers: publish a release (APK + newest IPA + latest.json)
```
