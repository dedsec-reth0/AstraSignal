# V — Дизайн (раздел 7 запроса владельца)

Порядок работ (решение владельца 2026-12-08: «сначала дизайн»):

| ID | Функция | Статус |
|---|---|---|
| V1 | Монохромное оформление | **готово**: iOS `3314d47da0`, Android — см. коммит «AstraSignal V1» в `astra-signal-android` |
| V2 | Скрытие элементов интерфейса и панели историй | следующая |
| V3 | Liquid Glass и варианты стекла (прозрачное / матовое) | запланировано |
| V4 | Визуальные эффекты в чатах (снег, сакура, листья, звёзды, сердечки, светлячки, по сезону) | запланировано |
| — | Скрытие рекламы в каналах | **не применимо**: в Signal нет рекламы и каналов |

## V1 — Монохром

Источник в AstraGram: `submodules/TelegramPresentationData/Sources/AstraMonochromeTheme.swift`: тёмный вариант — белый акцент и серые пузыри; светлый — чёрный акцент и чёрные пузыри; все прочие цвета — в серый их яркости.

Требование: переключатель «Монохром» в настройках «Оформление» → AstraSignal, по умолчанию **выкл.** Хранится в зашифрованной БД.

| | iOS | Android |
|---|---|---|
| Акцент | `UIColor.Signal.ultramarine/accent/link` → чёрный / белый | Compose: `SignalTheme` → `astraMonochrome()`; Views: наложение темы `AstraSignal.Monochrome` в `DynamicTheme.onCreate` |
| Поверхности | — (у iOS-Signal они уже нейтральные) | `ColorScheme` и `ExtendedColors` → серый той же яркости |
| Пузыри | `ConversationStyle.chatColorValue` → #111111 / #3A3A3C | `Recipient.chatColors` → #111111 / #3A3A3C |
| Переключатели, окно | `UISwitch.appearance().onTintColor`, `OWSWindow.tintColor` | через атрибуты темы |
| Хранение | `AstraSettingsStore` + кэш `AstraAppearance` (читается при отрисовке) | `SignalStore.astra.monochrome`, `CoreUiDependencies.isAstraMonochrome` |
| Применение | сразу (уведомление смены темы); часть экранов — после повторного открытия | Activity пересоздаётся |

Отличие от AstraGram: **красный остаётся** для удаляющих действий (безопасность важнее чистоты стиля); предупреждения и тревога на Android тоже.

Ограничение Android: разметка, которая ссылается на цвет напрямую (`@color/signal_...`, без атрибута темы), остаётся в цветах Signal. Их список нужно собирать по ходу ручной проверки.

Отладка (только debug-сборки): iOS — аргумент `--astra-monochrome` или `defaults write <bundle> AstraDebugMonochrome -bool YES`; Android — файл `files/astra-debug-monochrome` в папке приложения (`adb shell run-as … touch …`). Нужны, чтобы проверять экраны без аккаунта.

Проверка: unit-тесты (iOS `AstraAppearanceTest`; Android `AstraMonochromeSchemeTest`, `AppearanceSettingsViewModelTest`); снимки до/после — `docs/evidence/ios-v1-monochrome-{off,on}.png`, `docs/evidence/android-v1-monochrome-{off,on}.png`.
