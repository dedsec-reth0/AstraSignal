# G — Ghost Mode

Status: implemented — Android `71c3bc7170`, iOS `a7162ece72`. Unit tests pass on both platforms; both apps launch.
Source in AstraGram: `submodules/TelegramCore/Sources/AstraGram/AstraGhostMode.swift` and the settings `hideReadReceipts`, `hideStoryViews`, `hideTyping`, `hideMessageContentsRead`, `markReadAfterSend` (`AstraGramSettings.swift`).

## Main difference from Telegram

Signal has no "online" status or last seen, so G1, G9, and G11 are not needed (not applicable).

In Signal, turning off read receipts, the typing indicator, or story views is **mutual**: if you turn off your own, you stop seeing others'. This is enforced on receipt:
- Android: `ReceiptMessageProcessor.handleReadReceipt` (:77), `MessageTable` (:7428), `MessageContentProcessor.handleTypingMessage` (:582), `StoryViewsViewModel`;
- iOS: `OWSReceiptManager.processReadReceipts` (:1125), `TypingIndicatorsImpl.typingAddress` (:144), `StoryViewsViewController` (:100).

Ghost Mode **does not change** this code. Signal's standard toggles stay on, and Ghost Mode suppresses only **outgoing** traffic at the sending points. Result: you see your contacts' marks and typing, but they do not see yours.

## Requirement

A "Ghost Mode" section in privacy settings (AstraSignal). All toggles are off by default, except G3.

| ID | Toggle | What is not sent | Android | iOS |
|---|---|---|---|---|
| G2 | Don't send read receipts | read receipt to the author | `SendReadReceiptJob.enqueue` → hold in `astra.db` | `OWSReceiptManager.messageWasRead` → hold in `AstraGhostHeldReadReceipts` |
| G3 | Mark as read after replying (on) | — (sends the held ones for this chat) | `MessageSender.send` / `sendPushWithPreUploadedMedia` → `AstraGhost.onMessageSent` | `messageWasSent` (6 sending paths in the chat) and reply from a notification → `astraReleaseHeldReadReceipts` |
| G8 | Don't report listening to voice messages or opening view-once media | viewed receipt (not stories) | `SendViewedReceiptJob.doRun` | `OWSReceiptManager.messageWasViewed` |
| G6 | Don't report story views | story viewed receipt | `SendViewedReceiptJob.doRun` | `OWSReceiptManager.storyWasViewed` |
| G7 | Don't show that I'm typing | typing start/stop | `TypingSendJob.doRun` | `TypingIndicators.sendTypingMessageIfNecessary` (inside a write transaction) |

Rules:
- The local "read" state and sync with your own linked devices do not change (messages are read on your side, and on Desktop too).
- Held receipts are stored in the encrypted DB; "after reply" they go out via Signal's normal path and only if Signal's standard "Read receipts" setting is on.
- Receipts for chats with a pending message request are not recorded under G2 (they will not be sent on acceptance).
- Linked devices (Desktop, iPad) are not affected by Ghost Mode: if you read there, the receipt is sent. This is stated in the hint text.
- View-once and disappearing messages work as in Signal: G8 hides only the fact of opening, and does not change media behavior.

## Tests

- Android: cases in `PrivacySettingsViewModelTest` (all toggles).
- iOS: `AstraGhostTest` — default values, selection of held receipts by chat and in order, no duplicates.

## Not verified

Behavior with a real contact (that receipts do not arrive, and arrive after a reply) — two registered test accounts are needed.
