# O6 — Double-tap action

Status: **implemented** — iOS `ebfa3c5ea0`, Android `be0bbfa671`. Unit tests pass (iOS `AstraDoubleTapTest` 6; Android `AstraDoubleTapTest` 6, `ChatsSettingsViewModelTest` 21, `ChatsSettingsScreenTest` 24).
Source in AstraGram: `submodules/TelegramUI/Sources/AstraDoubleTap.swift` (`astraHandleDoubleTap`), the `doubleTapAction` setting (`AstraGramSettings.swift:140`): 0 Telegram quick reaction, 1 reply, 2 copy, 3 forward, 4 save to "Saved Messages", 5 own — edit / other's — reply, 6 nothing.

## What Signal already has

In Signal, double-tapping **your own** message opens editing (iOS: `CVComponentMessage.handleDoubleTap` → `DoubleTapToEditOnboardingController`; Android: `ConversationFragment.onItemDoubleClick` → `onDoubleTapToEdit` with `DoubleTapEditEducationSheet`). This remains the **default** behavior.

## Requirement

A "Double-tap on message" setting (AstraSignal section in "Chat settings"), with these options:

| Key (shared) | Action |
|---|---|
| `signal_default` | Edit own message — as in Signal (default) |
| `reply` | Reply |
| `copy` | Copy text |
| `forward` | Forward |
| `edit_or_reply` | Own — edit, other's — reply (AstraGram, option 5) |
| `none` | Nothing |

Main rule: **the action is performed only if the long-press menu of that message offers it.** A double-tap cannot do what the menu forbids (a reply in an announcement channel without permission, forwarding a view-once message, copying with no text, etc.).

- iOS: `MessageActionBuilder.textActions` rules — copy: `canCopyOrShareOrSpeakText`; reply: `shouldAllowMessageSendActions`; forward: `canForwardMessage`; edit: `canEditMessage` (+ `shouldAllowMessageSendActions` for non-default options).
- Android: `MenuState.getMenuState(...)` — `shouldShowEditAction/ReplyAction/CopyAction/ForwardAction`.
- `signal_default` goes through Signal's **exact previous path** (no new checks).
- An unknown stored value → `signal_default`.

What was not ported from AstraGram, and why:
- **Quick reaction** (option 0): Signal has no double-tap "quick reaction"; possibly later as a separate `react` option (with emoji selection).
- **Save to "Saved Messages"** (option 4): the equivalent is forwarding to "Note to Self"; it needs a separate implementation without a recipient picker dialog. Later.

iOS limitation: Signal recognizes a double-tap only on messages with text (`canHandleDoubleTapGesture` → `bodyTextView != nil`); a double-tap on media without a caption is not handled. On Android, any message works.

## Shared decision table

`resolve(canEdit, canReply, canCopy, canForward)`:

| Option | everything allowed | nothing allowed | cannot edit, can reply |
|---|---|---|---|
| `signal_default` | edit | — | — |
| `reply` | reply | — | reply |
| `copy` | copy | — | copy |
| `forward` | forward | — | forward |
| `edit_or_reply` | edit | — | reply |
| `none` | — | — | — |

## Implementation

| | iOS | Android |
|---|---|---|
| Logic | `SignalServiceKit/AstraSignal/AstraDoubleTap.swift` | `app/.../astra/AstraDoubleTapAction.kt` |
| Setting | `AstraSettingsStore` `O6.doubleTapAction` | `SignalStore.astra.doubleTapAction` (`astra.O6.double_tap_action`) |
| Integration | `CVComponentDelegate.astraResolveDoubleTap` (default — Signal's rule for other screens); `CVComponentMessage.canHandleDoubleTap`; `ConversationViewController.didDoubleTapTextViewItem` | `ConversationFragment.onItemDoubleClick` → `astraHandleDoubleTap` |
| UI setting | "Chat settings" → AstraSignal → "Double-tap on message" (action sheet) | "Chat settings" → AstraSignal → "Double-tap on message" (`Rows.RadioListRow`) |
| Tests | `AstraDoubleTapTest` | `AstraDoubleTapTest`, a case in `ChatsSettingsViewModelTest` |

## Not verified

Manual check in a chat — a registered account is needed.
