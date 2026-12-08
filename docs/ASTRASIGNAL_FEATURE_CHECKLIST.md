# ASTRASIGNAL — Feature Checklist

One task per feature. Use during development. Companion to `ASTRASIGNAL_FUNCTIONAL_SPECIFICATION.md` (section and file references are there).

Columns: **[ ]** task · **ID** (matches spec) · **Cat** (DP directly portable, EX already in Signal, AD adaptable, SS Signal-specific, SD server-dependent, NF not feasible, NA not applicable) · **Prio** (1 first, 2 needs design, 3 major, X do not build) · **Verified** (V source-verified, U unverified).

## Ghost Mode and Deleted Messages (owner request, 2026-12-08)

- [x] G2 Don't send read receipts (still see others') — **iOS ✅ `a7162ece72`, Android ✅ `71c3bc7170`**
- [x] G3 Mark as read when I reply (held receipts sent on reply) — **iOS ✅, Android ✅**
- [x] G6 Don't report story views — **iOS ✅, Android ✅**
- [x] G7 Don't send typing indicators (still see others') — **iOS ✅, Android ✅**
- [x] G8 Don't report played voice messages / opened view-once — **iOS ✅, Android ✅**
- [x] D1/D2 Keep messages others delete for everyone, marked, with a log — **iOS ✅, Android ✅** (off by default; own deletes, stories, disappearing and view-once untouched)
- [x] D4 Edit history — already in Signal; kept when a delete is kept
- [ ] D6 Keep view-once / disappearing media — **not done: conflicts with the owner's milestone-1 rule "respect disappearing messages and view-once"; needs an explicit decision**
- Manual check with a real second account: pending (needs test accounts)

## Phase 1 — expose existing Signal controls and low-risk local features

- [x] F0-1 AstraSignal settings storage (encrypted DB, local only) — **iOS `AstraSettingsStore`, Android `SignalStore.astra`** (with P8)

- [ ] Expose hide-typing indicator setting — G7 — EX — 1 — V
- [ ] Expose hide-story-views setting — G6 — EX — 1 — V
- [ ] Expose hide-read-receipts setting and verify it stops sending receipts — G2 — EX — 1 — V
- [ ] Hide listened voice state (gated by read-receipt setting) — G8 — EX — 1 — V
- [ ] Verify app-switcher cover on background — P3 — EX — 1 — V
- [ ] Verify edit history viewer shows prior versions — D4 — EX — 1 — V
- [ ] Per-chat lock with biometric or device passcode, Keychain-backed, not plaintext — P1 — AD — 1 — V
- [ ] Settings lock behind biometric — P2 — AD — 1 — V
- [x] Strip tracking parameters from links when opening them — P8 — DP — 1 — V — **iOS ✅ `474040c959`, Android ✅ `4bc3e3d5cc`**; unit tests pass on both; manual UI check pending a registered test account. Preview-fetch and outgoing-text stripping split off as follow-ups (see docs/features/P8-strip-link-trackers.md)
- [x] Clipboard expiry (60 s) and local-only copies — P9 — DP — 1 — V — **iOS ✅ `01357e3af0` (both options), Android ✅ `5f7dc3ae5c` (expiry only; local-only has no Android API — platform limitation)**; unit tests pass; manual check pending a test account
- [ ] Hide messages from blocked users in groups — P11 — DP — 1 — V
- [ ] Privacy policy screen with accurate text — P12 — DP — 1 — V
- [ ] On-device text recognition (OCR) for image attachments — A8 — DP — 1 — V
- [ ] Store AI key (if any) in Keychain, excluded from backups — A9 — DP — 1 — V
- [ ] Hide stickers and GIFs from other senders (hide the whole message) — O3 — DP — 1 — V
- [ ] Message filters: hide rules applied locally — O4 — DP — 1 — V
- [ ] Keyword alerts (local match and notify) — O5 — DP — 1 — V
- [ ] Message templates (local, insert on tap) — O5 — DP — 1 — V
- [x] Double-tap action on a message — O6 — DP — 1 — V — **iOS ✅ `ebfa3c5ea0`, Android ✅ `be0bbfa671`** (Signal default, reply, copy, forward, edit-or-reply, none; quick reaction and save-to-Note-to-Self not yet); unit tests pass; manual check pending a test account
- [ ] Confirm before sending text, voice, sticker — O7 — DP — 1 — V — **in progress: code set aside in `git stash` on both branches (untested)**
- [ ] Disable Markdown in typed text — O7 — DP — 1 — V
- [ ] Comma after a mention chosen at start of message — O7 — DP — 1 — V
- [ ] Mute all groups and channels with one switch (per-chat exceptions kept) — O15 — DP — 1 — V
- [ ] Interface-hiding switches (share, compose, camera tile, send-as, folder counters) — O22 — DP — 1 — V
- [ ] Bookmarks stored encrypted in the local database (not plaintext JSON) — O8 — DP — 1 — V
- [ ] Video seek step and pause on minimise — O10 — DP — 1 — V
- [ ] Local streak counting (local day, 3-message rule) — S1 — DP — 1 — V
- [ ] Local reminders via local scheduled notifications — S5 — DP — 1 — V

## Phase 2 — adaptable, needs a privacy design first

- [ ] Design per-host consent for any AI endpoint (keep, from A3) — A3 — DP — 2 — V
- [ ] Enforce https-only AI endpoints, localhost exempt — A4 — DP — 2 — V
- [ ] AI client: OpenAI-compatible, user endpoint, user key, user model — A1 — AD — 2 — V
- [ ] AI message actions (translate, summarise, explain, replies, improve, formal, friendly) — per message, opt-in, labelled — A5 — AD — 2 — V
- [ ] Voice and video transcription, opt-in, own key only — A7 — AD — 2 — V
- [ ] Do NOT default-enable a free third-party AI fallback; if ever offered, explicit per-message opt-in — A2 — SS — X — V
- [ ] Chat summary from local history — on-device model only, or do not build — A6 — SS — X — V
- [ ] Read receipt variant: mark read after sending a message — G3 — AD — 2 — V
- [ ] Read receipt variant: mark read after reaction or poll vote — G4 — AD — 2 — V
- [ ] Read receipt variant: read up to one message — G5 — AD — 2 — V
- [ ] Heuristic dangerous-link warning (on-device only, no lookup service) — P7 — AD — 2 — V
- [ ] Delayed local send (replaces server-scheduled send trick) — G9 — AD — 2 — V
- [ ] Custom PIN cooldown comparison with Signal's PIN — P13 — AD — 2 — V
- [ ] Streamer mode via public `UIScreen.isCaptured`, not private UIKit subviews — P5 — AD — 2 — V
- [ ] Save original media via Signal's send-as-file path — O9 — AD — 2 — U
- [ ] Edit-marker labels for edited and deleted messages (cosmetic-class) — D7 — AD — 3 — V
- [ ] Streak pet UI (visual companion) — S6 — AD — 3 — V
- [ ] Screen and custom effects overlays (cosmetic) — O19 — AD — 3 — V
- [ ] Update checker for sideloaded builds only — O16 — AD — 3 — V
- [ ] Streak restore message, labelled, peer-visible — S2 — AD — 2 — V

## Phase 3 — major design work

- [ ] Plugin system: JavaScriptCore bridge, one context per plugin — E2 — AD — 3 — V
- [ ] Plugin install from file or clipboard, with an App Store review check — E1 — AD — 3 — U
- [ ] Plugin API surface (version, log, storage) — E3 — AD — 3 — V
- [ ] Plugin permissions model (required before any plugin API) — E7 — AD — 3 — V
- [ ] Plugin storage in encrypted store, not UserDefaults — E5 — AD — 3 — V
- [ ] Plugin outgoing-text hook placed before encryption; no plaintext in logs — E4 — SS — 3 — V
- [ ] Plugin incoming hide hook — E4 — SS — 3 — V
- [ ] Plugin management UI (install, replace, enable, disable) — E7 — AD — 3 — V
- [ ] Plugin execution time limit via a public mechanism (replace the private-symbol watchdog) — E6 — AD — 3 — V
- [ ] Plugin hooks in background notifications, only within NSE time budget — E8 — SS — 3 — V
- [ ] Backup of AstraGram data integrated with Signal backups — O23 — SS — 3 — V
- [ ] Custom in-app keyboard with prediction — O18 — AD — 3 — V (not recommended as a system keyboard)

## Server-dependent — do not build without an owned, reviewed server

- [ ] Streak server (Worker + database) with friend graph — S3 — SD — X — V (metadata leak)
- [ ] Friend sync payload to a custom server — S4 — NF — X — V
- [ ] Badge sync to other users — S8 — NF — X — V
- [ ] Gifts and looks stored on a server — O11 — SD — X — V
- [ ] Account registration and consent gate on a custom server — O12 — SD — X — V
- [ ] Full data deletion on a custom server — O13 — SD — X — V
- [ ] Feedback and donation to a custom server, respecting the off-switch — O20 — SD — X — V
- [ ] Streak server auto-deploy workflow with tests — S9 — NA — X — V
- [ ] Server-side reminders and broadcast queue — S6 — SD — X — V

## Do not build (defeats sender or protocol intent, or unsafe)

- [ ] Save server-deleted messages after the sender deleted them — D1 — AD — X — V
- [ ] Keep deleted messages in the chat — D2 — AD — X — V
- [ ] Rescue deleted media — D5 — AD — X — V
- [ ] Keep self-destructing and view-once media viewable — D6 — NF — X — V (also overbroad check)
- [ ] Allow screenshots in secret chats — P6 — NF — X — V
- [ ] Remove copy and forward restrictions — P10 — NA — X — V
- [ ] Block third-party keyboards app-wide — P4 — NF — X — V (no public iOS API)
- [ ] Local Premium (cosmetic only) — O1 — NF — X — V
- [ ] Private `suspend` selector call — O17 — NF — X — V
- [ ] Dead flag: liquid-glass beta — O24 — NA — X — V
- [ ] Dead flag: per-peer online exceptions — G10 — NA — X — V
- [ ] Keep-alive silent audio to stay in the background — O14 — SS — X — U (App Store and battery risk)
- [ ] Custom widgets (QuickJS) wholesale port — O21 — NF — X — V

## Not applicable to Signal (no equivalent concept)

- [ ] Hide online status (no presence in Signal) — G1 — NA — X — V
- [ ] Relative last-seen display — G11 — NA — X — V
- [ ] Save deleted channel posts (no channels in Signal) — D3 — NA — X — V
- [ ] Hide sponsored messages and stories in chat list (no ads) — O2 — NA — X — V
- [ ] Outgoing translation via Telegram server — A10 — NA — X — V
- [ ] Telegram-only: stock Telegram premium, stars, gift purchase flow — NA — X — V

## Open questions tied to tasks

- [ ] Confirm whether AstraGram added `voip` and `location` background modes (keep-alive) — O14 — U
- [ ] Confirm AstraGram server request bodies and whether the phone number is ever sent — O12 — U
- [ ] Confirm whether an imported settings file can change the streak server URL — S3 — U
- [ ] Confirm self-destruct keep logic affects only media (not every timed message) — D6 — U
- [ ] Confirm saved-only deletion runtime behaviour (media removal) — D1 — U
- [ ] Confirm Signal session establishment conditions beyond `processPreKeyBundle` — protocol — U
- [ ] Confirm link preview path can strip trackers before fetch — P8 — U
- [ ] Decide AGPL-3.0 implications for AstraSignal before reusing any Signal code — legal — U
- [ ] Check App Store review guideline on user-loaded JavaScript plugins — E1 — U
- [ ] Check licences of libsignal and RingRTC — legal — U
- [ ] Check Signal trademark policy for a fork — legal — U
