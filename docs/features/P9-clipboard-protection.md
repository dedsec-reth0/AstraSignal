# P9 — Clipboard protection

Status: **implemented** — iOS `01357e3af0` (both settings), Android `5f7dc3ae5c` (lifetime; "this device only" is a platform limitation). Unit tests pass on both platforms (iOS `AstraClipboardTest` 5; Android `AstraClipboardProtectionTest` 4 + cases in the settings screen tests). The iOS app launches after the change (verified in the simulator).
Source in AstraGram: `submodules/AstraGramUI/Sources/AstraSecurity.swift:242–268` (`pasteboardChanged`). The `clipboardExpire` and `clipboardLocalOnly` settings, both **off** by default (`AstraGramSettings.swift:305–306`).

## Requirement

Two independent settings. Both apply only to what is copied **from AstraSignal**.

1. **"Clear copied content after one minute"** (`clipboardExpire`): copied content disappears from the clipboard after 60 seconds.
2. **"Keep copied content on this device"** (`clipboardLocalOnly`): copied content is not passed to the user's other devices.

Both are off by default, as in AstraGram. Stored locally in the encrypted DB.

## Platforms

| | iOS | Android |
|---|---|---|
| How we learn about copying | `UIPasteboard.changedNotification` (iOS sends it only to the active app) | `ClipboardManager.addPrimaryClipChangedListener` (Android 10+ notifies only the app in focus) |
| Lifetime | items are rewritten with `UIPasteboard.OptionsKey.expirationDate = now + 60 s` — iOS removes them itself | an `AlarmManager` alarm after 60 s → Signal's `ClearClipboardAlarmReceiver` (the same one that clears copied secrets) |
| This device only | `UIPasteboard.OptionsKey.localOnly = true` (disables Universal Clipboard) | **no equivalent on Android** — the toggle is not shown (platform limitation) |
| Clipboard contents | the items just copied by the app itself are re-read (as in AstraGram) | contents are **not read**, only the presence of a clip is checked |

### Important decisions

- Android: the AstraSignal alarm has its **own** `requestCode`. Signal clears copied secrets (PIN, recovery key) with its own alarm with `requestCode = 0`; if we used the same one, our alarm would replace Signal's and could delay clearing the secret.
- Android: clearing after 60 s is unconditional (as in Signal for secrets): if the user copied something in another app within that minute, it will be cleared too. iOS has no such issue — the lifetime is attached to the item itself.
- iOS: the observer is registered in `AppDelegate` before the rest of the system starts, but reads settings only once the app is ready (`AppReadinessObjcBridge.isAppReady`).

## Implementation

| | iOS | Android |
|---|---|---|
| Logic | `SignalServiceKit/AstraSignal/AstraClipboard.swift` (`pasteboardOptions`) | `app/.../astra/AstraClipboardProtection.kt` (`shouldScheduleClear`) |
| Observer | `Signal/AstraSignal/AstraClipboardObserver.swift`, started in `AppDelegate` | `AstraClipboardProtection.install`, started in `ApplicationContext` (`astra-clipboard`) |
| Settings | `AstraSettingsStore` `P9.clipboardExpire`, `P9.clipboardLocalOnly` | `SignalStore.astra.clipboardExpire` (`astra.P9.clipboard_expire`) |
| Toggles | AstraSignal section in privacy settings (2) | AstraSignal section in privacy settings (1) |
| Tests | `SignalServiceKitTests/AstraSignal/AstraClipboardTest.swift` | `AstraClipboardProtectionTest`, cases in `PrivacySettingsViewModelTest`, `PrivacySettingsScreenTest` |

## Not verified

- On-device behavior (copying and waiting 60 s) — a registered account is needed to open the screens with copying.
- Universal Clipboard — a second Apple device is needed.
