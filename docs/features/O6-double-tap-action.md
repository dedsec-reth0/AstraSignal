# O6 — Действие по двойному тапу

Статус: **реализовано** — iOS `ebfa3c5ea0`, Android `be0bbfa671`. Unit-тесты проходят (iOS `AstraDoubleTapTest` 6; Android `AstraDoubleTapTest` 6, `ChatsSettingsViewModelTest` 21, `ChatsSettingsScreenTest` 24).
Источник в AstraGram: `submodules/TelegramUI/Sources/AstraDoubleTap.swift` (`astraHandleDoubleTap`), настройка `doubleTapAction` (`AstraGramSettings.swift:140`): 0 быстрая реакция Telegram, 1 ответ, 2 копировать, 3 переслать, 4 сохранить в «Избранное», 5 своё — изменить / чужое — ответить, 6 ничего.

## Что уже есть в Signal

В Signal двойной тап по **своему** сообщению открывает редактирование (iOS: `CVComponentMessage.handleDoubleTap` → `DoubleTapToEditOnboardingController`; Android: `ConversationFragment.onItemDoubleClick` → `onDoubleTapToEdit` с `DoubleTapEditEducationSheet`). Это остаётся поведением **по умолчанию**.

## Требование

Настройка «Двойной тап по сообщению» (раздел AstraSignal в «Настройках чатов»), варианты:

| Ключ (общий) | Действие |
|---|---|
| `signal_default` | Изменить своё сообщение — как в Signal (по умолчанию) |
| `reply` | Ответить |
| `copy` | Копировать текст |
| `forward` | Переслать |
| `edit_or_reply` | Своё — изменить, чужое — ответить (AstraGram, вариант 5) |
| `none` | Ничего |

Главное правило: **действие выполняется, только если меню долгого нажатия этого сообщения его предлагает.** Двойной тап не может сделать то, что меню запрещает (ответ в канале объявлений без прав, пересылка одноразового сообщения, копирование без текста и т.п.).

- iOS: правила `MessageActionBuilder.textActions` — копировать: `canCopyOrShareOrSpeakText`; ответить: `shouldAllowMessageSendActions`; переслать: `canForwardMessage`; изменить: `canEditMessage` (+ `shouldAllowMessageSendActions` для не-default вариантов).
- Android: `MenuState.getMenuState(...)` — `shouldShowEditAction/ReplyAction/CopyAction/ForwardAction`.
- `signal_default` идёт **точно прежним путём** Signal (без новых проверок).
- Неизвестное сохранённое значение → `signal_default`.

Что не перенесено из AstraGram и почему:
- **Быстрая реакция** (вариант 0): в Signal нет «быстрой реакции» на двойной тап; возможно позже как отдельный вариант `react` (с выбором эмодзи).
- **Сохранить в «Избранное»** (вариант 4): аналог — пересылка в «Заметки для себя»; требует отдельной реализации без диалога выбора получателя. Позже.

Ограничение iOS: Signal распознаёт двойной тап только на сообщениях с текстом (`canHandleDoubleTapGesture` → `bodyTextView != nil`); на медиа без подписи двойной тап не обрабатывается. На Android — любые сообщения.

## Общая таблица решений

`resolve(canEdit, canReply, canCopy, canForward)`:

| Вариант | всё разрешено | ничего не разрешено | нельзя изменить, можно ответить |
|---|---|---|---|
| `signal_default` | edit | — | — |
| `reply` | reply | — | reply |
| `copy` | copy | — | copy |
| `forward` | forward | — | forward |
| `edit_or_reply` | edit | — | reply |
| `none` | — | — | — |

## Реализация

| | iOS | Android |
|---|---|---|
| Логика | `SignalServiceKit/AstraSignal/AstraDoubleTap.swift` | `app/.../astra/AstraDoubleTapAction.kt` |
| Настройка | `AstraSettingsStore` `O6.doubleTapAction` | `SignalStore.astra.doubleTapAction` (`astra.O6.double_tap_action`) |
| Встраивание | `CVComponentDelegate.astraResolveDoubleTap` (по умолчанию — правило Signal для прочих экранов); `CVComponentMessage.canHandleDoubleTap`; `ConversationViewController.didDoubleTapTextViewItem` | `ConversationFragment.onItemDoubleClick` → `astraHandleDoubleTap` |
| Настройка в UI | «Настройки чатов» → AstraSignal → «Двойной тап по сообщению» (action sheet) | «Настройки чатов» → AstraSignal → «Двойной тап по сообщению» (`Rows.RadioListRow`) |
| Тесты | `AstraDoubleTapTest` | `AstraDoubleTapTest`, случай в `ChatsSettingsViewModelTest` |

## Не проверено

Ручная проверка в чате — нужен зарегистрированный аккаунт.
