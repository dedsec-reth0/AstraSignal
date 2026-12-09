# AstraSignal — Development Roadmap

Feature IDs match the specification (`ASTRASIGNAL_FUNCTIONAL_SPECIFICATION.md`) and the checklist (`ASTRASIGNAL_FEATURE_CHECKLIST.md`). Each feature is implemented separately for iOS and Android.

## Phase 0 — Foundation (milestone 1, current)

- [x] Clones of the official repositories, `upstream` remote, branches `astra-signal-ios` and `astra-signal-android`.
- [x] `AstraSignal/` structure, documents in `docs/`.
- [x] Build of the original iOS app, run in the simulator. Result: see BUILD_STATUS.md.
- [x] Build of the original Android app (debug APK), run in the emulator. Result: see BUILD_STATUS.md.
- [ ] Decision on the open questions of milestone 1 (BUILD_STATUS.md, section "Open questions").

Phase 1 starts only after milestone 1 is verified.

## Phase 1 — AstraSignal infrastructure (on both platforms)

Order matters: everything else depends on this.

1. **AstraSignal settings storage (F0-1).** A separate area in the encrypted DB. iOS: a key-value store in GRDB. Android: a new `AstraValues` class next to `SettingsValues` in `SignalStore`. No `UserDefaults` or `SharedPreferences`.
2. **"AstraSignal" settings section (F0-2).** A single screen with a list of toggles. No visual redesign: standard Signal components.
3. **Test scaffolding (F0-3).** iOS: unit tests in `SignalServiceKitTests`/`SignalTests`. Android: JVM unit tests in `app/src/test`.
4. **CI (F0-4)** — at the owner's discretion (GitHub Actions or local).

## Phase 2 — Low-risk features

First, what Signal already has and only needs verification or refinement. Then local features with no network requests.

| Order | ID | Feature | Depends on | iOS | Android |
|---|---|---|---|---|---|
| 1 | G2, G7, G6, G8 | Verify and surface existing toggles: read receipts, typing indicators, story views, voice message playback | F0-2 | exists in Signal | exists in Signal |
| 2 | **P8** | Strip trackers from links | F0-1 | new | new |
| 3 | P9 | Clipboard lifetime, local-only clipboard | F0-1 | `UIPasteboard` (expirationDate, localOnly) | `EXTRA_IS_SENSITIVE`; clear timer |
| 4 | O6 | Double-tap action | F0-1 | new | new |
| 5 | O7 | Send confirmation, disable Markdown | F0-1 | new | new |
| 6 | O3, O4, O5 | Hide stickers and GIFs, filters, keywords, templates | F0-1 | new | new |
| 7 | O15 | Mute notifications for all groups with a single toggle | F0-1 | based on mute | based on mute |
| 8 | O8 | Bookmarks in the encrypted DB | F0-1 | new table | new table |
| 9 | A8 | On-device OCR | — | Vision | ML Kit Text Recognition **(new dependency, approval required)** or no OCR |
| 10 | S1, S5 | Local streak counter and local reminders | F0-1, O8 | new | new |
| 11 | P1, P2 | Biometric lock for individual chats and settings | F0-1 | `LAContext` | `BiometricPrompt` |

## Phase 3 — Features requiring a privacy decision

Each needs a short decision document in `docs/decisions/` before it starts.

- G3, G4, G5 — receipt variants (after sending, after a reaction, "read up to here").
- A1, A3, A4, A5, A7 — AI client with the user's own key only, per-host consent, https only, explicit choice for each message. **A2 (free third-party fallback) is not being built.**
- P7 — dangerous-link heuristic, on-device only.
- G9 (replacement) — local delayed sending.
- P13 — comparison of the PIN cooldown with the Signal PIN.
- S2 — streak restore message (visible to the other party).

## Phase 4 — Major subsystems

- E1–E8 — plugins. iOS: JavaScriptCore. Android: engine not chosen (candidates: QuickJS via JNI, Rhino, Duktape). Permission model first (E7), then the API. App Store and Google Play rules for downloaded code need to be checked.
- O23 — backups of AstraSignal data in the Signal backup format.

## Not being built

D1, D2, D5, D6, P6, P10, A2 by default, S3, S4, S8, O1, O11, O17, E6 (private symbol), O18 (system keyboard). Rationale is in the specification, section 9.

## Testing requirements

For each feature:
1. **Unit tests** of the logic (filters, tracker stripping, streak counting) on both platforms.
2. **Disabled-state test:** with the feature off, Signal's behavior does not change.
3. **Protocol check:** the feature does not change the content of outgoing Signal messages, except as explicitly described in the specification.
4. **Storage check:** new data lives in the encrypted DB; secrets live in Keychain/Keystore.
5. **Manual check** in the iOS simulator and Android emulator with two test accounts. Registering test accounts on the Signal server is an open question (BUILD_STATUS.md).
6. **Upstream merge:** before each release, `git merge upstream/main` with no conflicts in Signal files, or with documented conflicts.

## Feature dependencies

```
F0-1 storage ──┬── F0-2 settings screen ── G2/G6/G7/G8, O6, O7, O15
                 ├── P8, P9
                 ├── O3–O5 filters ── E4 plugin hooks
                 ├── O8 bookmarks
                 ├── S1 streaks ── S5 reminders ── S2 restore
                 └── P1/P2 locks
A3 consent ── A1 AI client ── A5 actions ── A7 transcription
E7 permissions ── E2 engine ── E3 API ── E1 installation ── E4/E8 hooks
```
