# V — Design (section 7 of the owner's request)

Order of work (owner's decision 2026-12-08: "design first"):

| ID | Feature | Status |
|---|---|---|
| V1 | Monochrome styling | **done**: iOS `3314d47da0`, Android — see the "AstraSignal V1" commit in `astra-signal-android` |
| V2 | Hiding UI elements and the stories bar | next |
| V3 | Liquid Glass and glass variants (clear / frosted) | planned |
| V4 | Visual effects in chats (snow, sakura, leaves, stars, hearts, fireflies, seasonal) | planned |
| — | Hiding ads in channels | **not applicable**: Signal has no ads or channels |

## V1 — Monochrome

Source in AstraGram: `submodules/TelegramPresentationData/Sources/AstraMonochromeTheme.swift`: the dark variant has a white accent and gray bubbles; the light variant has a black accent and black bubbles; all other colors become the gray of their brightness.

Requirement: a "Monochrome" toggle in "Appearance" → AstraSignal settings, **off** by default. Stored in the encrypted DB.

| | iOS | Android |
|---|---|---|
| Accent | `UIColor.Signal.ultramarine/accent/link` → black / white | Compose: `SignalTheme` → `astraMonochrome()`; Views: the `AstraSignal.Monochrome` theme overlay in `DynamicTheme.onCreate` |
| Surfaces | — (in iOS Signal they are already neutral) | `ColorScheme` and `ExtendedColors` → gray of the same brightness |
| Bubbles | `ConversationStyle.chatColorValue` → #111111 / #3A3A3C | `Recipient.chatColors` → #111111 / #3A3A3C |
| Switches, window | `UISwitch.appearance().onTintColor`, `OWSWindow.tintColor` | via theme attributes |
| Storage | `AstraSettingsStore` + an `AstraAppearance` cache (read at render time) | `SignalStore.astra.monochrome`, `CoreUiDependencies.isAstraMonochrome` |
| Applying | immediately (theme change notification); some screens — after reopening | the Activity is recreated |

Difference from AstraGram: **red stays** for destructive actions (safety over stylistic purity); warnings and alerts on Android too.

Android limitation: layouts that reference a color directly (`@color/signal_...`, without a theme attribute) stay in Signal's colors. Their list should be collected during manual verification.

Debugging (debug builds only): iOS — the `--astra-monochrome` argument or `defaults write <bundle> AstraDebugMonochrome -bool YES`; Android — the file `files/astra-debug-monochrome` in the app folder (`adb shell run-as … touch …`). Needed to check screens without an account.

Verification: unit tests (iOS `AstraAppearanceTest`; Android `AstraMonochromeSchemeTest`, `AppearanceSettingsViewModelTest`); before/after screenshots — `docs/evidence/ios-v1-monochrome-{off,on}.png`, `docs/evidence/android-v1-monochrome-{off,on}.png`.
