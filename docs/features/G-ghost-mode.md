# G — Ghost Mode (режим невидимки)

Статус: реализовано — Android `71c3bc7170`, iOS `a7162ece72`. Unit-тесты проходят на обеих платформах; оба приложения запускаются.
Источник в AstraGram: `submodules/TelegramCore/Sources/AstraGram/AstraGhostMode.swift` и настройки `hideReadReceipts`, `hideStoryViews`, `hideTyping`, `hideMessageContentsRead`, `markReadAfterSend` (`AstraGramSettings.swift`).

## Главное отличие от Telegram

В Signal нет «онлайн»-статуса и последнего визита, поэтому G1, G9 и G11 не нужны (не применимо).

В Signal выключение отчётов о прочтении, индикатора набора или просмотров историй **взаимно**: выключив своё, перестаёшь видеть чужое. Это проверяется при приёме:
- Android: `ReceiptMessageProcessor.handleReadReceipt` (:77), `MessageTable` (:7428), `MessageContentProcessor.handleTypingMessage` (:582), `StoryViewsViewModel`;
- iOS: `OWSReceiptManager.processReadReceipts` (:1125), `TypingIndicatorsImpl.typingAddress` (:144), `StoryViewsViewController` (:100).

Ghost Mode этот код **не меняет**. Штатные переключатели Signal остаются включёнными, а Ghost Mode гасит только **исходящее** в местах отправки. Итог: вы видите отметки и набор собеседников, а они ваши — нет.

## Требование

Раздел «Режим невидимки» в настройках приватности (AstraSignal). Все переключатели по умолчанию выключены, кроме G3.

| ID | Переключатель | Что не уходит | Android | iOS |
|---|---|---|---|---|
| G2 | Не отправлять отчёты о прочтении | read receipt автору | `SendReadReceiptJob.enqueue` → удержание в `astra.db` | `OWSReceiptManager.messageWasRead` → удержание в `AstraGhostHeldReadReceipts` |
| G3 | Отмечать прочитанным после ответа (вкл.) | — (отправляет удержанные для этого чата) | `MessageSender.send` / `sendPushWithPreUploadedMedia` → `AstraGhost.onMessageSent` | `messageWasSent` (6 путей отправки в чате) и ответ из уведомления → `astraReleaseHeldReadReceipts` |
| G8 | Не сообщать о прослушивании голосовых и открытии одноразовых медиа | viewed receipt (не истории) | `SendViewedReceiptJob.doRun` | `OWSReceiptManager.messageWasViewed` |
| G6 | Не сообщать о просмотре историй | viewed receipt истории | `SendViewedReceiptJob.doRun` | `OWSReceiptManager.storyWasViewed` |
| G7 | Не показывать, что я печатаю | typing start/stop | `TypingSendJob.doRun` | `TypingIndicators.sendTypingMessageIfNecessary` (внутри транзакции записи) |

Правила:
- Локальное состояние «прочитано» и синхронизация со своими связанными устройствами не меняются (сообщения у вас прочитаны, на Desktop тоже).
- Удержанные квитанции хранятся в зашифрованной БД; «после ответа» уходят обычным путём Signal и только если штатная настройка Signal «Отчёты о прочтении» включена.
- Квитанции для чатов с непринятым запросом на переписку при G2 не записываются (при принятии не уйдут).
- Связанные устройства (Desktop, iPad) Ghost Mode не затрагивает: если читать там, отчёт уйдёт. Это указано в подсказке.
- Одноразовые сообщения и исчезающие сообщения работают как в Signal: G8 скрывает только факт открытия, а не меняет поведение медиа.

## Тесты

- Android: случаи в `PrivacySettingsViewModelTest` (все переключатели).
- iOS: `AstraGhostTest` — значения по умолчанию, выборка удержанных по чату и по порядку, без дублей.

## Не проверено

Поведение с реальным собеседником (что отчёты не доходят и доходят после ответа) — нужны два зарегистрированных тестовых аккаунта.
