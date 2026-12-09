# D — Deleted messages

Status: implemented — Android `71c3bc7170`, iOS `a7162ece72`. Unit tests pass on both platforms; both apps launch.
Source in AstraGram: `AstraAntiDelete.swift`, `AstraMessageStore.swift`, `AstraDeletedMessagesController.swift`, `AstraEditHistoryController.swift`.

**Decision change:** in the original specification D1/D2 were on the "do not build" list. The project owner explicitly asked for this feature (2026-12-08). It is built **off by default** and with the restrictions below.

## Requirement

A "Keep deleted messages" toggle (AstraSignal section in privacy settings), **off** by default.

When on, and **another person** (the message author or a group admin) deletes a message "for everyone":
1. The deletion is not applied: the message stays in the chat in full (text, attachments, reactions, edit history).
2. In the message footer: "Deleted · time".
3. A copy (chat, author, who deleted it, whether it was an admin, send and deletion times, text, whether there were attachments) is written to the log.
4. "Deleted messages log" is a separate screen, newest first, with a "Clear" button (messages in chats remain, the mark disappears).

| | Android | iOS |
|---|---|---|
| Interception | `DataMessageProcessor.handleRemoteDelete` and `handleAdminRemoteDelete`, before `markAsRemoteDelete` | `TSMessage.remotelyDeleteMessage`, two "deleted by someone else" branches → `astraApplyOrKeepRemoteDelete` |
| Storage | `astra.db` (a separate SQLCipher DB, Signal key), table `deleted_message` | Signal's GRDB/SQLCipher, collection `AstraDeletedMessages` |
| Mark | `ConversationItemFooter.presentDate`, `V2ConversationItemTextOnlyViewHolder.presentDate` | `CVComponentFooter.buildState` |
| Log | `AstraDeletedMessagesActivity` (behind Signal's screen lock) | `AstraDeletedMessagesViewController` |

## What does not change

- **Your own deletions** — on this device and synced from another of your devices (the deletion author is you) — are applied as in Signal.
- "Delete for me" works as in Signal.
- **Stories** are deleted as in Signal.
- **Disappearing messages and view-once media** work as in Signal. The item "keep media that disappears after viewing" is **not built**: it contradicts the owner's milestone 1 rule "Respect disappearing messages and view-once semantics". A separate explicit decision is needed.
- Edit history (D4) already exists in Signal and is available; with kept deletions it is not erased.

## Security and privacy

- Data is stored only on the device, in encrypted DBs, and is never sent anywhere.
- The sender does not learn that their deletion was not applied.
- Retention is unlimited (as in AstraGram); cleanup is manual, in the log.

## Tests

- Android: `AstraDeletedMessagesTest` (the `shouldKeep` rule: on/off, own deletion, stories); a case in `PrivacySettingsViewModelTest`. Verified on the emulator: `astra.db` is created and encrypted.
- iOS: `AstraDeletedMessagesTest` (the rule, the default value, log order, clearing).

## Not verified

Real deletion by a contact — two registered test accounts are needed.
