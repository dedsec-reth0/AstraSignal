# P9 — Защита буфера обмена

Статус: **реализовано** — iOS `01357e3af0` (обе настройки), Android `5f7dc3ae5c` (срок жизни; «только это устройство» — ограничение платформы). Unit-тесты проходят на обеих платформах (iOS `AstraClipboardTest` 5; Android `AstraClipboardProtectionTest` 4 + случаи в тестах экрана настроек). iOS-приложение после изменения запускается (проверено в симуляторе).
Источник в AstraGram: `submodules/AstraGramUI/Sources/AstraSecurity.swift:242–268` (`pasteboardChanged`). Настройки `clipboardExpire` и `clipboardLocalOnly`, обе по умолчанию **выключены** (`AstraGramSettings.swift:305–306`).

## Требование

Две независимые настройки. Обе касаются только того, что копируется **из AstraSignal**.

1. **«Очищать скопированное через минуту»** (`clipboardExpire`): скопированное исчезает из буфера обмена через 60 секунд.
2. **«Оставлять скопированное на этом устройстве»** (`clipboardLocalOnly`): скопированное не передаётся на другие устройства пользователя.

Обе по умолчанию выключены, как в AstraGram. Хранятся локально в зашифрованной БД.

## Платформы

| | iOS | Android |
|---|---|---|
| Как узнаём о копировании | `UIPasteboard.changedNotification` (iOS шлёт его только активному приложению) | `ClipboardManager.addPrimaryClipChangedListener` (Android 10+ сообщает только приложению в фокусе) |
| Срок жизни | элементы перезаписываются с `UIPasteboard.OptionsKey.expirationDate = сейчас + 60 с` — iOS удаляет их сам | будильник `AlarmManager` через 60 с → `ClearClipboardAlarmReceiver` Signal (тот же, что очищает скопированные секреты) |
| Только это устройство | `UIPasteboard.OptionsKey.localOnly = true` (выключает Universal Clipboard) | **нет аналога в Android** — переключатель не показывается (ограничение платформы) |
| Содержимое буфера | перечитываются элементы, только что скопированные самим приложением (как в AstraGram) | содержимое **не читается**, проверяется лишь наличие клипа |

### Важные решения

- Android: у будильника AstraSignal **свой** `requestCode`. Signal очищает скопированные секреты (PIN, ключ восстановления) своим будильником с `requestCode = 0`; если бы мы использовали тот же, наш будильник заменял бы будильник Signal и мог отложить очистку секрета.
- Android: очистка через 60 с безусловная (как у Signal для секретов): если за эту минуту пользователь скопировал что-то в другом приложении, оно тоже будет очищено. На iOS такого нет — срок жизни привязан к самому элементу.
- iOS: наблюдатель регистрируется в `AppDelegate` до запуска остальной системы, но читает настройки только когда приложение готово (`AppReadinessObjcBridge.isAppReady`).

## Реализация

| | iOS | Android |
|---|---|---|
| Логика | `SignalServiceKit/AstraSignal/AstraClipboard.swift` (`pasteboardOptions`) | `app/.../astra/AstraClipboardProtection.kt` (`shouldScheduleClear`) |
| Наблюдатель | `Signal/AstraSignal/AstraClipboardObserver.swift`, запуск в `AppDelegate` | `AstraClipboardProtection.install`, запуск в `ApplicationContext` (`astra-clipboard`) |
| Настройки | `AstraSettingsStore` `P9.clipboardExpire`, `P9.clipboardLocalOnly` | `SignalStore.astra.clipboardExpire` (`astra.P9.clipboard_expire`) |
| Переключатели | раздел AstraSignal в настройках приватности (2 шт.) | раздел AstraSignal в настройках приватности (1 шт.) |
| Тесты | `SignalServiceKitTests/AstraSignal/AstraClipboardTest.swift` | `AstraClipboardProtectionTest`, случаи в `PrivacySettingsViewModelTest`, `PrivacySettingsScreenTest` |

## Не проверено

- Поведение на устройстве (копирование и ожидание 60 с) — нужен зарегистрированный аккаунт, чтобы открыть экраны с копированием.
- Universal Clipboard — нужен второй Apple-девайс.
