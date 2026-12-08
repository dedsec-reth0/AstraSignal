# ASTRASIGNAL — Functional Specification

Status: research only. No source code was modified in either project. Nothing was implemented.

Sources audited (read-only clones, shallow where noted):
- AstraGram: https://github.com/dedsec-reth0/astragram (full history, 33,005 commits). Local clone used for this audit: `scratchpad/astragram`.
- Signal iOS: https://github.com/signalapp/Signal-iOS (depth-1 clone). Local clone: `scratchpad/Signal-iOS`.

Path convention: file paths below are relative to the repository root of the project named in the section.

Verification legend used throughout:
- **[V]** verified by reading the source file cited.
- **[U]** unverified: inferred from grep, from comments, from the README, or not traced to runtime.

---

## 1. Executive summary

AstraGram is a fork of Telegram iOS. Its custom code is concentrated in two places:
- `submodules/TelegramCore/Sources/AstraGram/` (about 4,560 lines across 17 files), which hooks into Telegram's state, network and Postbox layers, and
- `submodules/AstraGramUI/Sources/` (about 40 files), which holds the settings UI, AI, plugin manager, streak UI, keyboard, and tools.

Stock Telegram behaviour is not counted here as AstraGram functionality. The audit found roughly 100 boolean and enumerated settings in `AstraGramSettingsValues` [V: `AstraGramSettings.swift`], plus several subsystems that are large in their own right: a local message store with anti-delete, a JavaScriptCore plugin system, a Cloudflare Worker backend (streak bot) with D1, an OpenAI-compatible AI client, and a Telegram-engine-level presence and read-receipt controller.

Signal iOS is an AGPL-3.0 end-to-end encrypted messenger with its own protocol (libsignal), its own server, and no presence, no channels, no ads, no Premium, and no scripting layer. Most of AstraGram's privacy controls map onto settings Signal already has. The features that do not map are mostly the ones that work against the sender's or the server's intent (deleted-message retention, view-once bypass, screenshot allowance in secret chats) or that need a server Signal does not expose (streak server, badges, gift storage).

Bottom line of this audit:
1. **Directly portable and low risk:** local message utilities (filters, templates, bookmarks, double-tap action, confirm-before-send, markdown toggle, muted-groups switch, on-device OCR, tracker stripping, clipboard expiry, per-chat app lock, local streak counter with local reminders).
2. **Already present in Signal and only need exposing or tuning:** hide typing, hide story views, hide read receipts, screen lock with biometrics, app-switcher cover, edit history, disappearing messages.
3. **Adaptable but needs a privacy decision first:** AI actions (user-key only, opt-in per message), plugins (needs a permission model and a store that is encrypted), link safety heuristics, voice transcription.
4. **Server-dependent or not feasible as specified:** online status hiding (Signal has no presence), badge sync, streak server with friend graph, gift storage, local Premium, ad removal (no ads exist), Telegram-server translation, the scheduled-send presence trick.
5. **Recommend not porting, or porting only as an explicit, visible, opt-in mode:** keeping deleted messages after the sender deleted them, keeping view-once media, screenshots in secret chats, copy-restriction bypass, the free third-party AI fallback that sends message text to a third party by default, and the iOS private `suspend` API.

Several AstraGram defaults are unsafe for a secure messenger and must not be copied as-is (Section 10).

---

## 2. AstraGram functionality inventory

Each entry: **ID**, name, one-line behaviour, and whether it is custom (AstraGram) or stock Telegram. Only custom items are listed. Detailed verification is in Section 3.

### 2.1 Ghost mode (presence, reads, activity)
- **G1** Hide online status — keep the account shown as offline. Custom mechanism (not a single flag) [V].
- **G2** Hide read receipts — chats are read locally, server stays unread [V].
- **G3** Mark read after send — one-time read push after the user sends a message, while receipts are hidden [V].
- **G4** Mark read after reaction / poll vote — same, triggered by reaction or vote [V].
- **G5** "Read until here" — send a read receipt up to one message only [V].
- **G6** Hide story views — do not report stories as viewed [V].
- **G7** Hide typing / recording / uploading activity [V].
- **G8** Hide listened voice / opened media — do not send "read contents" [V].
- **G9** Send via schedule — send messages as scheduled a few seconds ahead so the send does not mark the account online [V].
- **G10** Per-peer online exceptions — dead: see Section 3.1 [V].
- **G11** Relative "last seen" text — shows relative time for activity under 7 days [V].

### 2.2 Deleted stays and edit history
- **D1** Save server-deleted messages to a local store (`ayugram.sqlite`) [V].
- **D2** Keep deleted messages in the chat, marked as deleted; or "saved-only" mode [V].
- **D3** Save deleted messages from channels (optional) [V].
- **D4** Save edit history (up to 50 versions per message) [V].
- **D5** Rescue deleted media — download media for kept messages; 150 MiB cap for non-photos [V].
- **D6** Keep self-destructing and view-once media viewable after opening [V — broad check, see 3.2].
- **D7** Deleted / edited text marks (`deletedMark`, `editedMark`) [V].

### 2.3 Privacy and security
- **P1** Per-chat lock with biometric or device passcode (`lockedChats`) [V].
- **P2** Lock AstraGram settings behind biometrics (`biometricForAstraGram`) [V].
- **P3** Cover screen in app switcher (`hideInAppSwitcher`) [V].
- **P4** Block third-party keyboards (`blockThirdPartyKeyboards`) [V — mechanism in 3.3].
- **P5** Streamer mode — hide content from screen recording/sharing (`streamerMode`) [V].
- **P6** Allow screenshots of secret chats and self-destructing media (`allowScreenshots`) [V].
- **P7** Dangerous-link warning — heuristic (`warnSuspiciousLinks`) [V].
- **P8** Strip tracking parameters from links (`stripLinkTrackers`) [V].
- **P9** Clipboard expiry (60 s) and local-only clipboard (`clipboardExpire`, `clipboardLocalOnly`) [V].
- **P10** Remove copy and forward restrictions (`removeCopyRestrictions`) [V].
- **P11** Hide messages from blocked users in groups and channels (`hideBlockedUsersMessages`) [V].
- **P12** In-app privacy policy screen (`AstraPrivacyPolicy.swift`) [V].
- **P13** Passcode: custom passcode module with Keychain credentials and attempt cooldown (`PasscodeCore`) [V — see docs/passcode.md].

### 2.4 AI features
- **A1** OpenAI-compatible chat client with user-supplied endpoint, key and model [V].
- **A2** Free third-party fallback when no key is set (Pollinations) [V].
- **A3** Per-host consent before text is sent to an AI host (`aiConsentEndpoint`) [V].
- **A4** https-only endpoint policy, localhost exempt [V].
- **A5** Actions on one message: translate, summarize, explain, replies, improve, formal, friendly [V].
- **A6** Chat summary and action points from the last 100 messages in the local store [V].
- **A7** Voice and video transcription via `/audio/transcriptions` (whisper-1), user-key only [V].
- **A8** On-device text recognition (OCR) with Apple Vision [V].
- **A9** AI key stored in Keychain, excluded from backups [V].
- **Not AI:** outgoing "translate my messages" uses Telegram's server translation [V].

### 2.5 JavaScript plugin system
- **E1** Install a plugin from a file picker or the clipboard (no URL install) [V].
- **E2** One JavaScriptCore context per plugin [V].
- **E3** Plugin API: `astra.version`, `astra.log`, `astra.storage.get/set`, `plugin.commands`, `plugin.onOutgoing`, `plugin.shouldHide` [V].
- **E4** Outgoing-text hook on send [V]; incoming hide hook for message filtering [V].
- **E5** Per-plugin key-value storage in UserDefaults [V].
- **E6** Watchdog that times out long-running script calls (0.5 s) and a crash marker that disables a plugin that hangs the app [V].
- **E7** Plugin management UI with install, replace, enable/disable [V].
- **E8** Plugin sources are included in backups; plugin storage is not [V].
- **E9** Plugin hooks also run from the background notifier [V].

### 2.6 Streak system
- **S1** Local streak counting: a day is the device's local calendar day; counts when both sides sent at least 3 messages [V].
- **S2** Restore a lost streak by sending a chat message with an invisible day mark [V].
- **S3** Cloudflare Worker + D1 backend ("streak bot") with routes for sync, status, setup, gifts, badge, feedback, donation, account deletion [V].
- **S4** Authentication: Bearer token (stored as SHA-256 server-side) or Telegram initData HMAC [V].
- **S5** Friends sync payload (friend Telegram IDs, daily counts, timezone) [V].
- **S6** Server-side reminders at 19:00 and a broadcast queue, driven by a Cron trigger every minute [V].
- **S7** Streak pet UI (visual companion for the streak) [V — UI only, not analysed further].
- **S8** Badge sync — shows the AstraGram badge to other AstraGram users; off by default [V].
- **S9** Auto-deploy of the Worker from `.github/workflows/streak-bot.yml` on every push to master [V].

### 2.7 Other functionality
- **O1** Local Premium — client-only feature unlock for the user's own account [V].
- **O2** Hide sponsored messages (channel sponsored messages only) and hide stories in the chat list [V].
- **O3** Hide stickers and GIFs from others (whole message hidden) [V].
- **O4** Message filters — hide messages matching rules (plugin hook and built-in rules) [V].
- **O5** Keyword alerts and message templates [V — stored in settings; enforcement not traced in full, U].
- **O6** Double-tap action on a message (reaction, reply, copy, forward, save, edit, none) [V].
- **O7** Send-control options: confirm before send, confirm voice/sticker send, send silently by default, comma after mention, disable Markdown [V].
- **O8** Bookmarks (saved items as local JSON) [V].
- **O9** Save original media without recompression (`AstraSaveOriginal.swift`) [V — not traced end to end, U].
- **O10** Video seek step and pause media when minimised [V].
- **O11** Visual gifts, worn gifts and premium looks stored on the streak server (`/api/gifts`) [V].
- **O12** Bot consent gate: "turn on the bot" screen before server features [V].
- **O13** Data controls: full account data deletion on the server (`/api/delete`) [V].
- **O14** Keep-alive: plays a silent 1-second audio file to stay in the background; background refresh every 15 min [V].
- **O15** DEDSEC silence: turns off notifications for all groups and channels across accounts [V].
- **O16** Update checker against GitHub releases [V].
- **O17** Private `suspend` selector call to background the app on restart (`AstraAppRestart`) [V].
- **O18** Custom in-app keyboard with word lists for 19 languages and prediction; not a system keyboard extension [V].
- **O19** Screen and custom effects (particle overlays in chats) [V — cosmetic class].
- **O20** Feedback and donation requests to the streak server [V].
- **O21** Custom message widgets (`MessageWidget`, `WidgetRuntime`, QuickJS, widget-sandbox) [V].
- **O22** Interface hiding switches: share button, compose button, camera tile, send-as, folder counters, All Chats tab, sticker time, reactions by chat type, etc. [V].
- **O23** Backup and restore of AstraGram settings and data (`AstraToolsControllers.swift`) [V].
- **O24** Local data-only "Liquid Glass" beta flag — dead (no control; reads a UserDefaults key nothing writes) [V].

Items found but not AstraGram features (exclude from porting): Telegram Premium, Telegram Stars gifts purchase flow, Telegram stories, channels, bots platform, secret chat (stock), passcode lock (stock), Telegram translation of incoming messages.

---

## 3. Verified implementation details

### 3.1 Ghost mode

**Mechanism overview [V].** Telegram exposes "online" as a side effect of most requests: sending, reading, reacting, voting, and more. AstraGram cannot simply skip one request, so it uses an approach borrowed from AyuGram:
- `Network.swift` (lines around 1377–1477) marks the account online after any request not on a read-only list.
- `AstraGhostMode.swift` (lines 45–65) defines the read-only list by method-name prefix (`get`, `search`, `check`, `resolve`, `export`, `fetch`, `received`) and namespace (`help.`, `langpack.`, `updates.`, `upload.`, `auth.`, `payments.get`, `stats.`). A small set of reads still counts as activity: `messages.getMessagesViews`, `messages.getBotCallbackAnswer`, `stories.incrementStoryViews`.
- `ManagedAccountPresence.swift` (lines 36–150) answers each mark with `account.updateStatus(offline: true)` immediately, again 3 s later, and every 30 s while the app is in use.
- Limitation [V from code, runtime behaviour U]: a short online window exists between the request and the offline update. Other devices of the same account may still show online during that window.

**G1 Hide online status.** Enforced in `ManagedAccountPresence.swift`. Setting: `hideOnlineStatus` in `AstraGramSettings.swift`. UI: `AstraGramSettingsController.swift`. Server-dependent: yes, the server is Telegram's; the client sends `updateStatus(offline:true)` to override it.

**G2 Hide read receipts.** Enforced in `SynchronizePeerReadState.swift` (around lines 222, 275), `ApplyMaxReadIndexInteractively.swift`, and `ReplyThreadHistory.swift`. The chat is marked read locally; the server stays unread. `AstraGhostMode.keepingLocalReadMarks` keeps the local read mark ahead of the server during chat-list hole fill and account reset. Server-dependent: the server must not receive `readHistory`.

**G3 Mark read after send.** `AstraGhostMode.didSendMessage` (AstraGhostMode.swift) grants a one-time allowance per account and chat (`readAllowances`), then pushes the read state once. A scheduled send skips this push when online status is hidden.

**G4 Mark read after reaction or vote.** `AstraGhostMode.didInteract`, same allowance mechanism.

**G5 Read until here.** `AstraGhostMode.pushReadReceipt` sends `messages.readHistory` (or `channels.readHistory`) with `maxId` set to the chosen message. It does not push the local read state, which would be further ahead.

**G6 Hide story views.** `ManagedSynchronizeViewStoriesOperations.swift` and `Stories.swift`. Settings: `hideStoryViews`. Enforcement: `stories.readStories` and `stories.incrementStoryViews` are suppressed.

**G7 Hide typing.** `ManagedLocalInputActivities.swift`. Setting: `hideTyping`. Suppresses `messages.setTyping`.

**G8 Hide listened voice / opened media.** `ManagedSynchronizeConsumeMessageContentsOperations.swift`, `ManagedConsumePersonalMessagesActions.swift`, `ManagedSynchronizeMarkAllUnseenPersonalMessagesOperations.swift`. Setting: `hideMessageContentsRead`. Self-destructing media is still reported as read even when this is on [V] — intentional, but the setting name is misleading.

**G9 Send via schedule.** `ChatController.swift` (around lines 9366–9383) gates the feature. The message is sent with a server-side schedule roughly 12 s ahead (about 17 s for short voice notes) [V]. Only active when `hideOnlineStatus` is also on [V]. Server-dependent: yes, it uses Telegram's scheduled-messages support.

**G10 Per-peer online exceptions — dead.** `AstraGhostOnlineExceptions.swift` only restores a privacy setting at launch, from a key that nothing in the repo writes [V]. Do not port.

**G11 Relative last seen.** `PresenceStrings.swift` (around line 593): shows a relative time instead of an absolute time for differences under 7 days [V]. Cosmetic-class but it changes information shown; treat as a display option.

### 3.2 Deleted stays and edit history

**Storage [V].** `AstraMessageStore.swift` (lines 371–407) defines two tables in `ayugram.sqlite`:
- `deleted_messages` — one row per saved message.
- `edit_history` — previous versions, capped at 50 per message.

The database is SQLCipher-encrypted; the key is derived from the Postbox key (`AstraMessageStore.swift:190–236`). Message text inside is **plaintext** once the database is opened (the file is encrypted at rest, the content is readable to any process holding the key). Retention: no pruning [V].

**Interception [V].** `AstraAntiDelete.swift` (lines 61–107) intercepts deletions delivered by the server and keeps the message if `keepDeletedMessagesInChat` is on, or saves it only if off. "Saved-only" mode removes the cached media files and does not fetch them [V]. The deleted list shows text and media kind, not a media view [V — runtime behaviour U].

**Media rescue [V].** `AstraDeletedMediaRescue.swift` (lines 13, 80–89). Rescue runs only for kept messages. Files over 150 MiB (non-photo) are skipped; photos have no cap. Paid media is not fetched.

**Self-destructing and view-once media [V].** `AstraSelfDestructingMedia.swift`. When `keepSelfDestructingMedia` is on, the local self-destruct timer is not started. **Concern:** `keepsMedia` does not verify that the message actually is self-destructing media [V]. Any incoming non-secret message with an auto-delete timer could have its countdown stopped. Unverified at runtime.

**Edit history viewer.** `AstraEditHistoryController.swift` [V — file exists, UI not traced].

### 3.3 Privacy and security

**Locks [V].** `AstraSecurity.swift` (lines 12–59):
- Uses `LAContext` with `.deviceOwnerAuthentication`, so the device passcode also unlocks [V].
- Without a device passcode the check fails open (lines 19–23) [V].
- Lock state is in memory only and clears when the app backgrounds; a restart re-locks [V].
- Locked chats are listed in `lockedChats` (`AstraGramSettings.swift:100`), stored as plain UserDefaults [V].
- Settings lock: `biometricForAstraGram`, enforced at `PeerInfoScreenSettingsActions.swift:316` [V].
- Backup restore merges lock lists and cannot remove locks (`AstraToolsControllers.swift:424`) [V].

**Keyboard [V].** `blockThirdPartyKeyboards` is not a stock iOS feature. iOS gives an app no general API to forbid third-party keyboards. The check is applied per field (secure entry) only [U on exact code path]. Treat as **not generally feasible**.

**Streamer mode [V].** Uses a private UIKit subview name (`UIKitUtils.m:310–330`). Fragile across iOS versions [V from code, behaviour U].

**Link safety [V].** `AstraLinkSafety.swift` applies heuristics: lookalike hosts, IP-address hosts, imitation of "telegram", dangerous file extensions, and other-app schemes. Tracker stripping uses a fixed list (`AstraLinkSafety.swift:25–29`). Applied at open time in `OpenUrl.swift:362–394`. No network lookups.

**Clipboard [V].** Copied items are rewritten with a 60 s expiry and/or local-only flag (`AstraLinkSafety`/clipboard code, lines 242–268 in the relevant file).

**Storage locations [V].**
- AI key: Keychain, `AfterFirstUnlockThisDeviceOnly` (`AstraGramSettings.swift:632–714`), blanked in backups.
- Settings JSON: app-group UserDefaults, not encrypted (`AstraGramSettings.swift:717, 769`).
- Message store: SQLCipher (Section 3.2).
- Bookmarks: plain JSON with iOS file protection only (`AstraBookmarks.swift:29–57`).
- Telegram API ID and hash: UserDefaults, not Keychain (`BuildConfig.m:133–175`).

**Passcode [V].** Replaced by a repo-local `PasscodeCore` module with Keychain-backed credentials and attempt cooldown (`docs/passcode.md:33–40`). Not stock Telegram.

**Defaults that are unsafe for a secure messenger [V].**
- `removeCopyRestrictions: true` (`AstraGramSettings.swift:275`).
- `allowScreenshots: true` (`AstraGramSettings.swift:276`).
- `serverConnection: true` (`AstraGramSettings.swift:217`) — data goes to the AstraGram server by default.
- `sendViaSchedule: true`, `keepSelfDestructingMedia: true`, `saveDeletedMessages` defaults on.

### 3.4 AI features

**Client [V].** `AstraAI.swift`, one OpenAI-compatible client.
- With the user's key: `aiEndpoint` (default `https://api.openai.com/v1`, `AstraGramSettings.swift:320`), model `gpt-4o-mini` by default.
- Without a key: sends to `freeEndpoint = https://text.pollinations.ai/openai` (`AstraAI.swift:18`). **Text leaves to a third party with no key and no consent beyond the per-host alert.**

**Consent [V].** Per-host alert (`AstraAI.swift:76–102`). Consent is by host, so changing only the path does not ask again.

**Transport [V].** Non-https endpoints are refused, localhost excepted (`AstraAI.swift:32–49`).

**Refusal retry [V].** A refusal resends the text a second time (`AstraAI.swift:117–127`). Doubles the data sent to the host on refusal.

**Actions [V].** `AstraMessageTools.swift:132–166`; menu `ChatInterfaceStateContextMenus.swift:1600–1700`.
- Single-message: translate, summarize, explain, replies, improve, formal, friendly. Sends one message's text.
- Chat summary and action points: sends the last 100 messages from the local store (`AstraMessageStore`) — i.e. decrypted history.
- Results shown in a panel with copy; never sent back to the chat [V].

**Transcription [V].** Voice and video audio uploaded to `/audio/transcriptions` (whisper-1), own key only (`AstraAI.swift:207`).

**OCR [V].** `AstraOCR.swift:6–32`, Apple Vision, on-device.

**Outgoing translation [V].** Uses Telegram's server translation (`ChatControllerNode.swift:5289`, `Translate.swift:48`), not AI.

**Hardcoded values [V].** The default OpenAI endpoint and the Pollinations endpoint are present. No API key literal was found. Secrets were not recorded here.

**Unverified [U].** Exact request bodies for the AstraGram server; the claim that the phone number is never sent (`AstraPrivacyPolicy.swift:29`).

### 3.5 JavaScript plugin system

**Engine [V].** **JavaScriptCore**, not QuickJS. `AstraPluginManager.swift:2` imports `JavaScriptCore`; one `JSContext` per plugin at `AstraPluginManager.swift:333`. QuickJS (`third-party/quickjs-ng`, `WidgetRuntime/BUILD:24`) is used only by the widget system. The commit "QuickJS and widget renderer fixes" (`be96832b59`) does not touch plugins.

**Loading [V].** Install from file picker or clipboard only; no URL install (`AstraPluginsController.swift:173–194`). Files stored in `Documents/ayugram-plugins/<id>.js` (`AstraPluginManager.swift:61–64`). The Documents folder is not exposed in the Files app (`Info.plist:318–319`).

**API surface [V].** `AstraPluginManager.swift:370–381`:
- `astra.version`
- `astra.log`
- `astra.storage.get` / `astra.storage.set`
- `plugin.commands`
- `plugin.onOutgoing`
- `plugin.shouldHide`

No network, filesystem, or Telegram API access.

**Hooks [V].**
- Outgoing text: `submodules/TelegramCore/Sources/PendingMessages/EnqueueMessage.swift:766`.
- Incoming hide: `AstraMessageFilters.swift:110`.
- The hide hook also runs from `submodules/TelegramUI/Sources/AstraBackgroundNotifier.swift:133`, so plugin code can run during background wake-ups [V].

**Permissions [V].** None. The plugin header is self-declared and unsigned (`AstraPluginManager.swift:262–279`). Reinstalling the same id replaces silently apart from a UI warning, and storage carries over if the self-declared author matches (`:164–169`).

**Storage [V].** UserDefaults key `ayugram.plugins.storage.<id>` (`AstraPluginManager.swift:345–376`). Plaintext, no quota. Not included in backups; plugin sources are (`AstraToolsControllers.swift:401`).

**Limits [V].** 0.5 s watchdog implemented with a private `dlsym` symbol (`AstraPluginManager.swift:411–426`). A `.running` marker disables a plugin that hangs the app on next launch (`:78–108`). No memory limit, no size limit.

**Tests [V].** No plugin tests in the repo.

### 3.6 Streak system

**Counting [V].** `AstraStreak.swift:53–70, 243–247`. A day is the device's local calendar day. A day counts when both sides sent at least 3 messages. Entirely local; the server is not needed for counting.

**Restore [V].** `AstraStreak.swift:91–112`. A restore is a visible chat message with an invisible day mark. **The other person sees the message** [V].

**Server [V].** Cloudflare Worker and D1 database (`streak-bot/wrangler.toml:10–18`). Routes listed at `streak-bot/worker.js:1821–1841`.
- Auth: Bearer token, stored server-side only as SHA-256 (`worker.js:164–170`), or Telegram initData HMAC (`worker.js:1084–1105`).
- Unauthenticated routes: `GET /setup` (`worker.js:1798`), `GET /api/status` (`worker.js:464`). No Swift code calls `/api/status`, so a kill switch is not wired into the client [V].
- Client default URL: `https://astragram-streak-bot.dedsec-reth0.workers.dev` (`AstraStreakController.swift:53`) [V].

**Cron [V].** Every minute (`wrangler.toml:18`): broadcast drain, cleanup at minute 5, and 19:00 reminders (`worker.js:1844–1880`).

**Deploy [V].** `.github/workflows/streak-bot.yml` deploys on every push to master. No test step in the workflow.

**Privacy [V].**
- Sync payload: friend Telegram IDs, daily message counts, timezone (`AstraStreakController.swift:690–731`).
- Badge (when on): up to 1,000 chat and contact IDs every 30 minutes (`AstraBadgeSync.swift:86–114`). Off by default.

**Secrets [V].** None found in the repo; only secret names are referenced. The admin ID is a constructed number at `worker.js:23` (value not recorded here).

**Tests [V].** `streak-bot/test/sync_test.mjs`: 160 checks. No Swift tests for streak counting, badge, or plugins.

**Possible issue [U].** Whether an imported settings file can change the streak server URL that receives the Bearer token. Not traced.

### 3.7 Other functionality

**Local Premium [V].** `AstraLocalPremium` at `AstraGramSettings.swift:900`. Applied to `isPremium` at `submodules/TelegramCore/Sources/Utils/PeerUtils.swift:249`. Emoji status and colours stored in UserDefaults. Other users do not see the local status or colours. Server-checked features are unchanged [V].

**Ads [V].** `hideSponsoredMessages` covers channel sponsored messages only (`AdMessages.swift:458, 499`). No other sponsored-content path found. `hideStoriesInChatList` at `ChatListController.swift:2266`. Signal has no ads; this item does not port.

**Hidden messages [V].** `hideStickersFromOthers` and `hideGifsFromOthers` hide the whole message, not just the sticker (`AstraMessageFilters.swift:98–106`). Filters hide messages from history but do not delete them.

**Gifts and looks [V].** No Telegram Stars payment in the gift flow (no payment calls found). Visual gifts, worn gifts and looks are stored on the streak server via `/api/gifts` (`AstraVisualGifts.swift:308–337`). Gift messages are ordinary text with invisible characters (`AstraGiftMessage.swift`).

**Feedback and donation [V — inconsistency].** Feedback and donate calls use `publicRequest` (`AstraStreakController.swift:370`), which does not check `serverConnection`. The off-switch text says nothing is sent when it is off. This is a bug or a misleading label.

**Keep-alive [V].** `AstraBackgroundKeepAlive.swift` plays a silent 1-second WAV at volume 0.01 in the background. Gated at `SharedWakeupManager.swift:1108`. Background refresh every 15 min (`AstraBackgroundNotifier.swift:188`).
- `UIBackgroundModes` in `Telegram/Telegram-iOS/Info.plist:305–312` includes `location` and `voip`. Whether AstraGram added them is **unverified** [U].
- Battery impact unverified [U].

**DEDSEC silence [V].** `AstraDedsecSilence.swift:9–18` turns off group and channel notifications across all accounts. Chats with their own exception still notify.

**Update checker [V].** `AstraUpdateChecker.swift:40` calls `api.github.com/repos/dedsec-reth0/astragram/releases/latest`.

**Private API [V].** `AstraAppRestart.swift:18` calls the `suspend` selector.

**Custom keyboard [V].** `AstraKeyboard.swift` and `AstraKeyboardWordLists.swift`: an in-app keyboard with prediction in 19 languages, not an iOS keyboard extension. The `keyboardLanguages` default is `["ru", "en"]`.

**Dead flag [V].** `liquidGlassBeta` (`AstraGramSettings.swift:81`) has no settings control. Enforcement reads UserDefaults key `astragram.liquidGlass.gradientBackground` (`ChatListUI/Sources/AstraLiquidGlassBackground.swift:12`), which nothing writes. Effectively dead.

**Widgets [V].** Custom: `docs/message-widgets-native-runtime.md`, `third-party/widget-sandbox` (vendored at v0.5.0), `MessageWidget/PROVENANCE.md` states "This module is ours". Not stock Telegram.

---

## 4. Relevant source files and code references (index)

AstraGram core (TelegramCore):
- `submodules/TelegramCore/Sources/AstraGram/AstraGhostMode.swift` — ghost mode decisions, read allowances, online detection.
- `submodules/TelegramCore/Sources/AstraGram/AstraGramSettings.swift` — settings model (~1,100 lines), defaults, persistence.
- `submodules/TelegramCore/Sources/AstraGram/AstraAntiDelete.swift` — deletion interception.
- `submodules/TelegramCore/Sources/AstraGram/AstraMessageStore.swift` — local SQLCipher store.
- `submodules/TelegramCore/Sources/AstraGram/AstraDeletedMediaRescue.swift` — media rescue.
- `submodules/TelegramCore/Sources/AstraGram/AstraSelfDestructingMedia.swift` — self-destruct keep logic.
- `submodules/TelegramCore/Sources/AstraGram/AstraMessageFilters.swift` — hide rules.
- `submodules/TelegramCore/Sources/AstraGram/AstraPluginHooks.swift` — plugin hook entry points.
- `submodules/TelegramCore/Sources/AstraGram/AstraStreak.swift` — local streak logic (519 lines).
- `submodules/TelegramCore/Sources/AstraGram/AstraBadge.swift`, `AstraLinkSafety.swift`, `AstraChatLooks.swift`, `AstraPremiumLooks.swift`, `AstraWornGifts.swift`, `AstraGiftMessage.swift`, `AstraForward.swift`, `AstraMessageActions.swift`, `AstraBlockedPeers.swift`, `AstraDedsecSilence.swift`.
- `submodules/TelegramCore/Sources/State/ManagedAccountPresence.swift` — presence offline timers.
- `submodules/TelegramCore/Sources/State/SynchronizePeerReadState.swift` — read receipt suppression.
- `submodules/TelegramCore/Sources/Network/Network.swift` (1377–1477) — online marking after requests.
- `submodules/TelegramCore/Sources/PendingMessages/EnqueueMessage.swift:766` — outgoing plugin hook.

AstraGram UI (AstraGramUI):
- `submodules/AstraGramUI/Sources/AstraGramSettingsController.swift` — settings UI.
- `submodules/AstraGramUI/Sources/AstraSecurity.swift` — locks.
- `submodules/AstraGramUI/Sources/AstraAI.swift` — AI client, consent, transport.
- `submodules/AstraGramUI/Sources/AstraMessageTools.swift`, `AstraOCR.swift`, `AstraOutgoingTranslation.swift`.
- `submodules/AstraGramUI/Sources/AstraPluginManager.swift`, `AstraPluginsController.swift`.
- `submodules/AstraGramUI/Sources/AstraStreakController.swift`, `AstraStreakPet.swift`, `AstraBadgeSync.swift`.
- `submodules/AstraGramUI/Sources/AstraKeyboard.swift`, `AstraKeyboardWordLists.swift`.
- `submodules/AstraGramUI/Sources/AstraUpdateChecker.swift`, `AstraAppRestart.swift`, `AstraFeedback.swift`, `AstraToolsControllers.swift`.

AstraGram app target and other:
- `submodules/TelegramUI/Sources/AstraBackgroundKeepAlive.swift`, `AstraBackgroundNotifier.swift`, `AstraDoubleTap.swift`.
- `submodules/ChatListUI/Sources/AstraLiquidGlassBackground.swift` (dead flag).
- `submodules/TelegramUI/Components/Chat/ChatTextInputPanelNode/Sources/AstraTranslateGlowView.swift`.
- `streak-bot/worker.js`, `streak-bot/schema.sql`, `streak-bot/wrangler.toml`, `streak-bot/test/sync_test.mjs`.
- `.github/workflows/streak-bot.yml`.
- `plugins/README.md`, `plugins/examples/tools.js`.
- `docs/passcode.md`.

Signal iOS references are in Section 5.

---

## 5. Signal architecture analysis

Source: `scratchpad/Signal-iOS` (depth-1 clone). File paths relative to that root.

**Licence [V].** AGPL-3.0-only (`LICENSE`, SPDX headers). Porting Signal code into a product makes that product AGPL. Because the app is network-served software, source-offering obligations also apply. Plan the project under AGPL if any Signal code is reused. This is a legal decision for the user, not a technical one.

**Build [V].** Xcode project and workspace with Swift Package Manager. No Podfile or Bazel. Deployment target iOS 15.0. Built with Xcode 27.2 and `-warnings-as-errors`.

**Layout [V].** `Signal/` (839 Swift files), `SignalServiceKit/` (1,234 Swift files plus about 72 ObjC files), `SignalUI/`, `SignalNSE/` (notification service extension), `SignalShareExtension/`.

**Protocol [V].** libsignal 0.108.8 (`LibSignalClient`). X3DH and Double Ratchet in `SignalServiceKit/Axolotl/`. Sealed sender in `MessageSender.swift` (around lines 976 and 2175). Session establishment via `processPreKeyBundle` [V]; full session-establishment conditions **not traced** [U].

**Database [V].** GRDB over SQLCipher (`GRDBDatabaseStorageAdapter.swift`). The 48-byte database key is stored in the Keychain (service `GRDBKeyChainService`). Attachments are encrypted per file under `attachment_files/` [V].

**Read receipts and typing [V].** Both are user settings in key-value stores, checked before sending (`OWSReceiptManager`, `TypingIndicatorsImpl`). Both sync via StorageService. UI toggle in `PrivacySettingsViewController`.

**Presence / last seen [V].** Not present. Grep hits were unrelated.

**Stories [V].** Present (`StoryManager`). View receipts gated by `StoryManager.areViewReceiptsEnabled`.

**Voice listened state [V].** Present. Marked in `AudioAttachment.swift:185`; viewed receipts gated by the read-receipt setting.

**Disappearing messages and view-once [V].** Present: `DisappearingMessagesExpirationJob`, `ViewOnceMessages`.

**Edit history [V].** Kept locally. Limits: 1-day send window with max 10 edits; 2-day receive window with max 100 edits. Remote delete strips content and clears past revisions.

**Screen lock [V].** Present, biometrics via `LAContext`. App-switcher blank screen when screenshot protection is active.

**Screenshot protection [V].** App-wide, not per chat. Requires iOS 27 and a remote-config flag. No capture detection. No secret-chat concept beyond Signal's own (Signal has no separate "secret chat" type in the sense Telegram does — it is end-to-end by default) [V].

**Link previews [V].** Fetched on the sender's device, direct to the target URL, no proxy.

**Notifications [V].** Notification service extension, plus websocket and APNs wake. No keep-alive mode.

**Backups [V].** Encrypted backups, local-file backups, and a plaintext export exist.

**Other [V].** Badges, donations and gift badges exist. Usernames and PNI exist. SVR and registration exist. Linked devices and provisioning exist. Remote config exists.

**Absent [V].** Translation of messages, AI, OCR beyond QR codes, plugin or JavaScript scripting, server-side presence.

**Not verified [U].**
- Exact session-establishment conditions (only `processPreKeyBundle` traced).
- The concrete `NotificationPresenter` file and direct `PKPushRegistry` use.
- What the server can see — server code is not in this repository.
- Licences of binary dependencies (libsignal, RingRTC) and Signal's trademark policy.

---

## 6. AstraGram-to-Signal compatibility matrix

Categories (as specified):
- **DP** — DIRECTLY PORTABLE: the underlying function can be recreated in Signal.
- **AD** — ADAPTABLE: possible, but needs a different implementation.
- **SS** — SIGNAL-SPECIFIC IMPLEMENTATION REQUIRED: must be redesigned around Signal's architecture.
- **SD** — SERVER-DEPENDENT: needs server-side or protocol support we cannot change independently.
- **NF** — NOT FEASIBLE: technical reason given.
- **NA** — NOT APPLICABLE: the Signal product has no equivalent concept.
- **EX** — ALREADY IN SIGNAL: Signal has the same control; expose or tune it.

Difficulty: L (low, days), M (medium, weeks), H (high, months), X (not recommended).

| ID | AstraGram feature | AstraGram behaviour | Signal equivalent | Cat | Diff | Limitations / notes |
|---|---|---|---|---|---|---|
| G1 | Hide online status | Sends offline after activity; server otherwise shows online | No presence feature exists | NA | — | Nothing to hide. Porting would mean adding presence, which is server-dependent and weakens privacy. Do not add. |
| G2 | Hide read receipts | Read locally, server stays unread | Read-receipt setting exists (`OWSReceiptManager`) | EX | L | Already available. Only needs the "read locally, never send" variant, which is a small change. |
| G3 | Mark read after send | One-time receipt push after sending | Receipts are per-message in Signal | AD | M | Client policy: send one receipt when the user sends. Protocol-compatible. |
| G4 | Mark read after reaction/vote | As G3, triggered by reaction | Reactions exist in Signal | AD | M | Same mechanism as G3. |
| G5 | Read until here | Receipt up to one message | Receipts are per-message | AD | M | Signal sends receipts per message, so this is natural. |
| G6 | Hide story views | Do not report story views | `StoryManager.areViewReceiptsEnabled` | EX | L | Already a setting. Expose and verify. |
| G7 | Hide typing | Suppress typing indicator | `TypingIndicatorsImpl` setting | EX | L | Already a setting. |
| G8 | Hide listened voice | Do not send listened state | Viewed receipts gated by read-receipt setting (`AudioAttachment.swift:185`) | EX | L | Already gated by read receipts. |
| G9 | Send via schedule | Server schedule ~12 s ahead to avoid "online" | Signal has no server-scheduled send | SD | H | Needs server scheduling. A local delayed send (AD, M) is possible but is not the same thing. |
| G10 | Per-peer online exceptions | Dead code | — | NA | — | Do not port. |
| G11 | Relative last seen | Display only | No last seen | NA | — | Nothing to display. |
| D1 | Save server-deleted messages | Keeps deleted text in encrypted local DB | Remote delete strips content on receipt | AD | M | Technically possible in a modified client only. Defeats the sender's delete. **Not recommended as default.** See Section 9. |
| D2 | Keep deleted in chat / saved-only | As D1, shown in chat or a list | Same as D1 | AD | M | Same as D1. Must be opt-in with a visible marker if ever built. |
| D3 | Channel deletions | Save deleted channel posts | Signal has no channels | NA | — | — |
| D4 | Edit history | Up to 50 versions locally | Signal keeps edit history locally (2-day/100 edit receive window) | EX | L | Already present. Verify the viewer. |
| D5 | Deleted media rescue | Downloads media of kept messages | Attachments are downloaded on device; deleted media cleared | AD | M | Depends on D1. Same concern. |
| D6 | Keep self-destructing / view-once media | Stops the self-destruct timer | `ViewOnceMessages`, `DisappearingMessagesExpirationJob` | NF | — | Defeats the sender's view-once and expiry guarantees, which the sender cannot verify. Also the AstraGram check is too broad (3.2). **Do not port.** |
| D7 | Deleted/edited marks | Custom labels | Signal shows edits | AD | L | Cosmetic-class. Low priority. |
| P1 | Per-chat lock (biometric) | Locks chats in-app | Screen lock exists (app-wide) | AD | M | Per-thread lock UI and gating on the chat list and message DB. Keys in Keychain, not plaintext. |
| P2 | Lock settings | Biometric for settings | Screen lock exists | AD | L | Same mechanism as P1. |
| P3 | Hide in app switcher | Cover screen | Blur snapshot already in Signal | EX | L | Already present. |
| P4 | Block third-party keyboards | Per-app keyboard restriction | No public iOS API to block third-party keyboards app-wide | NF | — | Only secure-entry fields force the system keyboard. Not feasible as stated. |
| P5 | Streamer mode | Hides content during recording | Signal's screenshot protection (iOS 27, app-wide). No per-chat capture detection found [V] | AD | M | AstraGram's approach uses a private UIKit subview name (fragile). Use the public `UIScreen.isCaptured` API instead. |
| P6 | Allow screenshots in secret chats | Disables screenshot protection | Screenshot protection is app-wide by design | NF | — | Contrary to Signal's protection model. **Do not port.** |
| P7 | Dangerous-link warning | On-device heuristics | Link previews fetched by sender | AD | M | Heuristic only; false positives. Keep it local, never a lookup service. |
| P8 | Strip link trackers | Fixed param list | Signal link preview: no stripping known [U] | DP | L | On-device URL rewriting. Apply before link preview fetch. |
| P9 | Clipboard expiry and local-only | Rewrites copied items with 60 s expiry | UIKit pasteboard supports expiration and local-only | DP | L | Public API. Apply to sensitive copies only. |
| P10 | Remove copy/forward restrictions | Bypasses restricted content | Signal has no copy restrictions to bypass | NA / X | — | Do not port. |
| P11 | Hide blocked users in groups | Local filter | Blocking exists in Signal | DP | L | Local filter on blocked identity. |
| P12 | Privacy policy screen | In-app text | Signal has privacy policy | DP | L | Content only. |
| P13 | Custom passcode module | Keychain credentials, cooldown | Signal has its own PIN and screen lock | AD | M | Signal already has a PIN; only the cooldown behaviour is worth comparing. |
| A1 | OpenAI-compatible client | User endpoint and key | Signal has no AI | AD | M | Write a client against the endpoint. Needs a privacy decision on what text may be sent. |
| A2 | Free third-party fallback | Sends text to a third party with no key | — | SS | M | **Do not default on.** It breaks Signal's per-message encryption promise for any user who has not set a key. |
| A3 | Per-host consent | Asks before sending | — | DP | L | Port the consent concept. Keep it per host. |
| A4 | https-only | Refuses http except localhost | — | DP | L | — |
| A5 | Message actions (translate, summarise, replies...) | Sends one message's text to the AI | — | AD | M | Opt-in per message. Plaintext leaves Signal's protection boundary; must be clearly labelled. |
| A6 | Chat summary (100 messages) | Uploads local decrypted history | — | SS | H | Large privacy exposure. Recommend an on-device model only, or do not port. |
| A7 | Voice/video transcription | Uploads audio | — | AD | M | Opt-in per message; uploads audio. Same boundary concern as A5. |
| A8 | OCR | On-device Vision | Signal has QR scanning only | DP | L | On-device. Good candidate. |
| A9 | AI key in Keychain | Keychain, not backed up | Signal stores keys in Keychain | DP | L | — |
| A10 | Outgoing translation | Telegram server translate | — | NA | — | Telegram-specific. |
| E1 | Install plugin from file/clipboard | JS file install | No plugin system | AD | H | App Store review of user-loaded code needs checking. Design needed. |
| E2 | Per-plugin JS context | JavaScriptCore | — | AD | H | Feasible with JavaScriptCore. Scope the bridge. |
| E3 | Plugin API surface | Small API | — | AD | H | Design a permission model first (E7). |
| E4 | Outgoing and incoming hooks | Before enqueue, before display | Signal's send pipeline is in `MessageSender` | SS | H | Hook must sit before encryption and must not leak plaintext to logs. |
| E5 | Plugin storage | Plaintext UserDefaults | — | AD | M | Use the encrypted GRDB store or Keychain, not UserDefaults. |
| E6 | Watchdog | 0.5 s via private `dlsym` | — | NF | — | The private symbol is not portable and risks App Store rejection. Use a public mechanism. |
| E7 | Permissions model | None | — | AD | M | **Required** before any plugin feature. |
| E8 | Background plugin execution | Runs from background notifier | Signal NSE restrictions | SS | H | Limited to NSE time budget. |
| S1 | Local streak counting | Local days, 3-message rule | Message history is local | DP | L | Local only. Matches Signal's model. |
| S2 | Streak restore message | Visible chat message | Sending a message is protocol-level | AD | M | Peer sees it. Must be labelled. |
| S3 | Streak server (Worker + D1) | Friend graph and counts on server | Signal server does not expose custom endpoints | SD | H | Metadata leak. Do not port as designed. |
| S4 | Friend sync payload | Friend Telegram IDs to server | Signal contact discovery is via enclave, not a custom server | NF | — | Cannot access Signal's contact graph. Would leak it. |
| S5 | Reminders and broadcast | Cron on server, 19:00 | Local notifications can schedule reminders | DP | L | Use local scheduled notifications; no server. |
| S6 | Streak pet UI | Visual companion | — | AD | L | Visual. Low priority. |
| S8 | Badge sync | Shows AstraGram badge to others | Signal badges are server-issued | NF | — | Needs a trusted issuer and signed credentials. Custom badges via a third-party server would leak contact IDs. |
| S9 | Streak server auto-deploy | GitHub Action deploy | — | NA | — | Only relevant if a server is built. |
| O1 | Local Premium | Client-only unlock | No Premium concept | NF | — | Cannot fake server-verified entitlements. Cosmetic only. |
| O2 | Hide sponsored messages / stories | Channel ads and story list | Signal has no ads | NA | — | — |
| O3 | Hide stickers/GIFs from others | Local filter | — | DP | L | Local filter on sender identity. |
| O4 | Message filters | Hide rules | — | DP | L | Local. Keep notification content in mind (NSE). |
| O5 | Keyword alerts and templates | Stored strings | — | DP | L | Local. |
| O6 | Double-tap action | Configurable action | — | DP | L | UI gesture. |
| O7 | Send controls (confirm, silent, comma, no markdown) | Local send behaviour | Signal formatting exists | DP / AD | L | "Send silently" depends on the receiver's notification settings. Adaptable only. |
| O8 | Bookmarks | Plaintext JSON | — | DP | L | Store encrypted in GRDB, not JSON. |
| O9 | Save original media | Keeps unmodified file | Signal sends as file option | AD | M | Use the existing send-as-file path. |
| O10 | Video seek and pause | Local playback | — | DP | L | — |
| O11 | Visual gifts, worn gifts, looks | Server-stored | — | SD | H | Server required. |
| O12 | Bot consent gate | Server registration | Signal registration is server-based | SD | M | — |
| O13 | Full account deletion | `/api/delete` on streak server | Signal account deletion is its own | SD | M | Different server. |
| O14 | Keep-alive silent audio | Background audio hack | Signal uses APNs plus websocket and NSE | SS | M | Signal's push design makes this unnecessary when push works. App Store background-audio policy risk. Battery impact unverified. |
| O15 | DEDSEC silence | Mutes all groups and channels | Per-chat mute exists | DP | L | Apply a global mute flag across chats. |
| O16 | Update checker (GitHub) | Checks releases | App Store distribution | AD | L | Only for sideloaded builds. |
| O17 | Private `suspend` call | Private API | — | NF | — | Private API. App Store rejection risk. Do not port. |
| O18 | Custom keyboard | In-app prediction, 19 languages | System keyboard is user-chosen | AD | H | A custom keyboard extension has full access to typed text; a privacy risk in an E2EE app. Recommend not doing it as a system keyboard. |
| O19 | Screen and custom effects | Particle overlays | — | AD | L | Cosmetic. Excluded from priority. |
| O20 | Feedback and donation | Sent to streak server | Signal has support and donations | SD | M | Uses a separate server. Must respect the off-switch. |
| O21 | Custom widgets (QuickJS) | Message widgets | — | NF | — | Telegram-specific format. Wholesale port not feasible. |
| O22 | Interface hiding switches | Hide UI elements | — | DP | L | Local preferences. |
| O23 | Backup of AstraGram data | Local backup and restore | Signal has encrypted backups | SS | H | Must integrate with Signal's backup format and keys. |
| O24 | Liquid Glass beta flag | Dead | — | NA | — | Do not port. |

---

## 7. Features that can be recreated

Directly portable (DP), or already in Signal and only needing exposure (EX):
- Read receipts and hide-read variant (G2), hide typing (G7), hide story views (G6), hide listened voice (G8), app-switcher cover (P3), edit history (D4). [EX]
- Tracker stripping (P8), clipboard expiry and local-only copying (P9), hide blocked users (P11), privacy policy text (P12), https-only AI policy (A4), per-host AI consent (A3). [DP]
- On-device OCR (A8), AI key in Keychain (A9). [DP]
- Local filters: stickers/GIFs from others (O3), message filters (O4), keyword alerts and templates (O5), double-tap action (O6), send controls (O7), bookmarks (O8, store encrypted), video seek and pause (O10), mute-all groups (O15), interface hiding (O22). [DP]
- Local streak counting (S1) and local reminders (S5). [DP]

## 8. Features that require alternative implementations

- Read-receipt variants: mark read after send/reaction/read-until-here (G3–G5). Client policy on Signal's per-message receipts.
- Per-chat and settings lock (P1, P2). Replace plaintext storage with Keychain/GRDB.
- Link safety heuristics (P7). Keep local.
- PIN and cooldown (P13): compare with Signal's PIN, keep Signal's.
- AI actions (A1, A5, A7): opt-in, per message, labelled.
- Plugin system (E1–E8): JavaScriptCore is available, but needs a permission model (E7), encrypted storage (E5), and an App Store review check.
- Send via delay (G9 alternative): local delayed send only.
- Notification behaviour (O14): rely on Signal's APNs and NSE rather than a background-audio hack.
- Streak restore message (S2): a real message; peer sees it.
- Backups of AstraGram data (O23): integrate with Signal backups.
- Custom keyboard (O18): replaced by Signal's own input handling.

## 9. Features that are impossible or server-dependent

Server-dependent (need a server we do not control, or protocol support):
- G9 scheduled send trick (Telegram server schedule). Signal has no server-side schedule.
- S3 streak server with friend graph; S8 badge sync; S9 server deploy; O11 gift storage; O13 account deletion on a custom server; O20 feedback/donation to a custom server.

Not feasible in the stated form:
- P4 block third-party keyboards app-wide (no iOS API for it).
- P6 screenshots in secret chats (defeats Signal's screenshot protection).
- D6 keeping view-once and self-destructing media (defeats the sender's guarantees).
- S4 friend sync payload (cannot access Signal's contact graph; would leak it).
- O1 local Premium (cannot fake server-verified entitlements).
- E6 watchdog via a private symbol (private API).
- O17 private `suspend` call (private API).
- O21 AstraGram widgets wholesale (Telegram format).

Not applicable (no Signal concept): G1, G11, G10, D3, O2, A10, S9 (unless a server exists), O24.

**Recommendation on "do not port" items.** D1, D2, D5, D6, P6, P10, A2 (default-on). These are features that work by overriding a sender's or the protocol's explicit intent. Porting them would weaken the guarantees that make Signal worth using. If the owner still wants them, they should be opt-in, visibly marked to the affected people, and documented as a risk.

---

## 10. Security and privacy considerations

Unsafe defaults in AstraGram that must not be copied as defaults:
1. `removeCopyRestrictions: true` (`AstraGramSettings.swift:275`).
2. `allowScreenshots: true` (`AstraGramSettings.swift:276`).
3. `serverConnection: true` (`AstraGramSettings.swift:217`) — data to the streak server by default.
4. `sendViaSchedule`, `keepSelfDestructingMedia`, `saveDeletedMessages` on by default.
5. Free AI fallback to `text.pollinations.ai` when no key is set (`AstraAI.swift:18`).

Data exposure:
- Deleted messages stored with plaintext content inside an encrypted database; no pruning (`AstraMessageStore.swift:371–407`).
- Settings JSON in UserDefaults, unencrypted (`AstraGramSettings.swift:717, 769`).
- Plugin storage in UserDefaults, plaintext (`AstraPluginManager.swift:345–376`).
- Bookmarks as plaintext JSON (`AstraBookmarks.swift:29–57`).
- Lock list plaintext in UserDefaults.
- Telegram API ID and hash in UserDefaults (`BuildConfig.m:133–175`).
- Streak sync sends friend IDs, daily counts and timezone (`AstraStreakController.swift:690–731`).
- Badge sync sends up to 1,000 chat and contact IDs every 30 minutes when on (`AstraBadgeSync.swift:86–114`).
- Feedback and donation may bypass the off-switch (`AstraStreakController.swift:370`).

Trust and integrity:
- Plugin self-declared author and unsigned headers; no permissions (`AstraPluginManager.swift:262–279`).
- Plugin hooks run in background wake-ups (`AstraBackgroundNotifier.swift:133`).
- Possible settings-import that changes the streak server URL receiving the Bearer token [U].
- Refusal retry resends text (`AstraAI.swift:117–127`).
- Streak worker has an unauthenticated `/api/status` and `/setup` route (`worker.js:464, 1798`).

Platform and App Store:
- Private API use: `suspend` selector (`AstraAppRestart.swift:18`), `dlsym` watchdog (`AstraPluginManager.swift:411–426`), private UIKit subview name for streamer mode (`UIKitUtils.m:310–330`).
- Keep-alive with silent audio and `voip`/`location` background modes (`Info.plist:305–312`) — App Store scrutiny and battery use [U].
- User-loaded JavaScript plugins — review-guideline risk [U, needs checking].

Privacy policy:
- Privacy policy in-app (`AstraPrivacyPolicy.swift`), claims the phone number is never sent [U].

Signal-side security guarantees that must be preserved:
- End-to-end encryption via libsignal (X3DH, Double Ratchet, sealed sender).
- Local database encryption via GRDB/SQLCipher with a Keychain-held key.
- Screen lock and screenshot protection.
- No server-side presence, no server-side plaintext.
- Plugins and AI must never receive plaintext the user did not explicitly choose to send.

---

## 11. Recommended implementation priorities

Phase 1 — low risk, high value, mostly exposing or completing existing Signal controls:
1. Confirm and expose hide-typing, hide-story-views, hide-read-receipts, hide-listened-voice (G2, G6–G8).
2. Per-chat lock using Keychain-backed credentials (P1, P2).
3. Tracker stripping and clipboard expiry (P8, P9).
4. OCR on-device (A8).
5. Local filters and utilities: stickers/GIFs from others, message filters, keyword alerts, templates, double-tap action, send controls, mute-all groups, interface hiding (O3–O7, O15, O22).
6. Local streak counting and local reminders (S1, S5).
7. Encrypted bookmarks (O8).

Phase 2 — adaptable, needs a privacy design:
8. AI actions with user-supplied key only, per-host consent, per-message opt-in, labelled output (A1, A3–A5). No free default endpoint.
9. Voice transcription, opt-in (A7).
10. Read receipt policy variants: mark read after send, reaction, read-until-here (G3–G5).
11. Link safety heuristics (P7).
12. Delayed local send option (replaces G9 concept).

Phase 3 — major design work:
13. Plugin system (E1–E8): JavaScriptCore bridge, permission model, encrypted storage, App Store review check.
14. Backups for AstraGram data integrated with Signal backups (O23).
15. Streak restore message (S2), labelled, peer-visible.

Do not build, or only as an explicit opt-in with clear risk notes:
- D1, D2, D5, D6 (retaining deleted or view-once content).
- P6, P10 (screenshots and copy restrictions in secret chats).
- A2 default-on free AI fallback.
- S3, S4, S8, O11 (server-side friend graph, badges, gifts).
- O1 local Premium (cosmetic only, if at all).
- O17 private API, E6 private symbol.
- O18 custom system keyboard.

---

## 12. Open questions and unresolved technical issues

Verification gaps:
1. Keep-alive battery impact and whether AstraGram added `voip`/`location` background modes (`Info.plist:305–312`).
2. AstraGram server request bodies and whether the phone number is ever sent (`AstraPrivacyPolicy.swift:29`).
3. Plugin watchdog behaviour on device; whether secret chats and edits bypass plugin hooks.
4. Whether an imported settings file can change the streak server URL receiving the Bearer token.
5. Full trace of `ManagedAccountPresence` and the 30 s keep-offline timer under real network conditions.
6. Whether the self-destruct keep logic affects non-media messages with timers (`AstraSelfDestructingMedia.swift`).
7. Saved-only deletion mode at runtime (media removal path).
8. Save-original-media end-to-end path (`AstraSaveOriginal.swift`).
9. Exact conditions for Signal session establishment beyond `processPreKeyBundle`.
10. Signal's concrete `NotificationPresenter` and direct `PKPushRegistry` use.
11. Whether Signal's link preview path can be modified to strip trackers before fetch.

Legal and policy:
12. AGPL-3.0 implications if any Signal code is reused; decision on whether AstraSignal is AGPL.
13. App Store review for user-loaded JavaScript plugins (Guideline 2.5.2 concern — not verified against current text).
14. Licences of libsignal and RingRTC binaries (not checked).
15. Signal trademark policy for a fork (not checked).
16. Whether AstraGram's Telegram API credentials usage is permitted for any reuse (not applicable to Signal, but noted).

Product decisions for the owner:
17. Whether to keep any "retain deleted messages" feature at all, and if so whether it is opt-in, labelled to the other party, and whether the feature is acceptable at all in a secure messenger.
18. Whether the AI fallback should exist, and under what consent.
19. Whether a streak/badge/gift server is needed, and who operates it.
20. Whether the plugin system is in scope for Phase 3.

Consistency issues found during the audit (report to the AstraGram owner):
21. `liquidGlassBeta` is a dead flag (`AstraGramSettings.swift:81`).
22. Per-peer online exceptions are dead code (`AstraGhostOnlineExceptions.swift`).
23. Feedback and donation may bypass the off-switch (`AstraStreakController.swift:370`).
24. The commit title "QuickJS and widget renderer fixes" (`be96832b59`) may suggest plugins use QuickJS. They use JavaScriptCore; QuickJS is the widget engine. Worth clarifying in the AstraGram docs.
25. Streak worker has an unauthenticated `/api/status`; no Swift code calls it.
26. `keepsMedia` check for self-destruct is broader than its name.
27. Streak deploy workflow has no test step.

Audit limitations:
- Agents performed read-only grep and file reads; runtime behaviour was not tested on device or in a simulator.
- The AstraGram project has very large custom surface; some files were verified by grep and selective reads only.
- Server-side code (`worker.js`) was reviewed only for routes and auth, not for runtime behaviour.
