# P8 — Удаление трекеров из ссылок

Статус: **реализовано на iOS и Android** (iOS `474040c959`, Android `4bc3e3d5cc` в ветках `astra-signal-*`).

Проверка: unit-тесты проходят на обеих платформах (iOS — `AstraLinkTrackersTest`, 4 теста / 16 векторов; Android — `AstraLinkTrackersTest` 16 + `AstraLinkTrackersListTest` 1, плюс новые случаи в `PrivacySettingsViewModelTest` и `PrivacySettingsScreenTest`). Ручная проверка в интерфейсе (тап по ссылке в чате, переключатель) **не выполнена**: экраны чатов и настроек доступны только после регистрации, тестового аккаунта пока нет.

Замечание по лицензионному заголовку: новые файлы начинаются с `Copyright 2026 AstraSignal` и `SPDX-License-Identifier: AGPL-3.0-only`. Скрипт Signal-iOS `Scripts/lint/lint-license-headers` ожидает `Signal Messenger, LLC` и такие файлы отметит; это сознательно — код написан не Signal.
Источник в AstraGram: `submodules/TelegramCore/Sources/AstraGram/AstraLinkSafety.swift` (`removingTrackers`, список `trackers`), применение — `submodules/TelegramUI/Sources/OpenUrl.swift:362, 393`. Настройка `stripLinkTrackers`, по умолчанию **включена** (`AstraGramSettings.swift:304`).

## Требование (общее для обеих платформ)

Когда пользователь **открывает** внешнюю ссылку из сообщения (тап по ссылке, «Открыть ссылку» в меню долгого нажатия, тап по превью ссылки), из неё удаляются параметры запроса, которые только отслеживают переход. Открывается очищенная ссылка.

Не меняется:
- текст сообщения (у отправителя и получателя);
- что копируется и чем делятся через меню (как в AstraGram — очищается только открытие);
- служебные ссылки Signal (группы, `signal.me`, прокси, звонки, стикеры) — они обрабатываются до внешнего открытия;
- превью ссылок при отправке (отдельная задача, см. «Дальше»).

Настройка: «Убирать трекеры из ссылок», раздел «Приватность», по умолчанию **вкл.** Хранится локально в зашифрованной БД, на сервер и другим устройствам не синхронизируется.

## Правила очистки

1. Только `http` и `https` (без учёта регистра). Остальные схемы — без изменений.
2. Рассматривается только строка запроса (между первым `?` и первым `#`). Путь, хост, порт и фрагмент не меняются.
3. Параметр удаляется, если его имя (после percent-декодирования, без учёта регистра):
   - начинается с `utm_`;
   - входит в список: `fbclid, gclid, gclsrc, dclid, gbraid, wbraid, msclkid, yclid, ysclid, twclid, ttclid, igshid, igsh, mc_cid, mc_eid, _hsenc, _hsmi, mkt_tok, vero_id, oly_anon_id, oly_enc_id, s_cid, li_fat_id, _openstat, rb_clickid, wickedid, srsltid`;
   - равен `si`, и хост — `youtube.com`, `youtu.be`, `spotify.com` или их поддомен.
4. Оставшиеся параметры сохраняются в исходном порядке и в исходной кодировке. Если ничего не удалено — ссылка возвращается **без изменений** (байт в байт).
5. Если удалены все параметры, `?` убирается. Пустые сегменты (`&&`) при пересборке отбрасываются.

Отличие от AstraGram (исправление): `si` удаляется только на самих хостах и их поддоменах (`host == d || host.endsWith("." + d)`); в AstraGram проверка `hasSuffix` срабатывала и на `notyoutube.com`.

## Тестовые векторы (одинаковые для iOS и Android)

| # | Вход | Ожидается |
|---|---|---|
| 1 | `https://example.com/a?utm_source=x&id=5` | `https://example.com/a?id=5` |
| 2 | `https://example.com/?fbclid=abc` | `https://example.com/` |
| 3 | `https://example.com/p?a=1&gclid=2&b=3#frag` | `https://example.com/p?a=1&b=3#frag` |
| 4 | `https://example.com/p?UTM_Medium=x` | `https://example.com/p` |
| 5 | `https://www.youtube.com/watch?v=abc&si=XYZ` | `https://www.youtube.com/watch?v=abc` |
| 6 | `https://example.com/?si=keep` | без изменений |
| 7 | `https://open.spotify.com/track/1?si=abc` | `https://open.spotify.com/track/1` |
| 8 | `https://example.com/?id=1` | без изменений |
| 9 | `mailto:a@b.c?utm_source=x` | без изменений |
| 10 | `https://example.com/?q=a%20b&utm_campaign=c` | `https://example.com/?q=a%20b` |
| 11 | `https://user@youtu.be:443/x?si=1` | `https://user@youtu.be:443/x` |
| 12 | `https://notyoutube.com/?si=1` | без изменений |
| 13 | `HTTPS://Example.com/?srsltid=1&x=2` | `HTTPS://Example.com/?x=2` |
| 14 | `https://example.com/?utm%5Fsource=x` | `https://example.com/` |
| 15 | `https://example.com/a?b=1&&utm_term=2` | `https://example.com/a?b=1` |
| 16 | `https://example.com/a#x?utm_source=1` | без изменений (`?` внутри фрагмента) |

## Реализация

| | iOS | Android |
|---|---|---|
| Логика | `SignalServiceKit/AstraSignal/AstraLinkTrackers.swift` | `app/.../astra/AstraLinkTrackers.kt` |
| Настройка | `SignalServiceKit/AstraSignal/AstraSettingsStore.swift` (`NewKeyValueStore`, коллекция `AstraSignalSettings`) | `app/.../keyvalue/AstraValues.kt` (`SignalStore.astra`) |
| Применение | `ConversationViewController.handleUrl` (тап, долгое нажатие → «Открыть», превью), `LongTextViewController`, `MessageDetailViewController.didTapLinkPreview` | `ConversationFragment.openLink` (тап, превью), запасной путь `InterceptableLongClickCopyLinkSpan.onClick` |
| Переключатель | `PrivacySettingsViewController`, раздел «AstraSignal» | `PrivacySettingsScreen` (feature:app-settings) |
| Тесты | `SignalServiceKitTests/AstraSignal/AstraLinkTrackersTest.swift` | `app/src/test/.../astra/AstraLinkTrackersTest.kt` |

## Дальше (не входит в P8)

- Очистка ссылок в исходящем тексте перед отправкой (меняет то, что видит собеседник → отдельная настройка, по умолчанию выкл.).
- Очистка URL перед запросом превью ссылки при отправке.
- P7 — предупреждение об опасных ссылках (вторая половина `AstraLinkSafety`).
