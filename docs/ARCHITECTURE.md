# AstraSignal — Архитектура

Статус: веха 1 (окружение и исходный код). Изменений в коде Signal пока нет.

Обозначения: **[V]** — проверено по исходникам в этом репозитории; **[U]** — не проверено.

## 1. Принципы

1. **Одна спецификация, две нативные реализации.** Функциональные требования и идентификаторы функций (G2, P1, A8…) общие и живут в `docs/ASTRASIGNAL_FUNCTIONAL_SPECIFICATION.md` и `docs/ASTRASIGNAL_FEATURE_CHECKLIST.md`. Код пишется отдельно на Swift (iOS) и Kotlin/Java (Android). Код между платформами не копируется.
2. **Протокол и криптография Signal не меняются.** Обе платформы используют libsignal 0.108.8 [V: `ios` SPM `LibSignalClient`, `android/gradle/libs.versions.toml:31`]. Никакого собственного протокола и замены шифрования.
3. **Сервер — только сервер Signal.** Внешние серверы (стрики, бейджи, подарки AstraGram) не подключаются без явного одобрения владельца проекта.
4. **Безопасность важнее паритета.** Если функцию AstraGram нельзя сделать без ослабления E2EE, исчезающих сообщений, одноразового просмотра или аутентификации, она не делается. Решение фиксируется в спецификации.
5. **Минимальное вмешательство.** Новые функции добавляются отдельными модулями или файлами с префиксом `Astra`. Это нужно для чистых слияний с upstream. Существующие компоненты Signal не переписываются без обоснования.

## 2. Структура рабочего пространства

```
AstraSignal/
├── ios/        — git: Signal-iOS, remote "upstream", ветка astra-signal-ios
├── android/    — git: Signal-Android, remote "upstream", ветка astra-signal-android
├── docs/       — общая спецификация, чек-лист, архитектура, статус сборки, дорожная карта
├── scripts/    — сборка и синхронизация с upstream
└── .build/     — артефакты сборки, логи, JDK 21 (не в git)
```

Расположение: `/Users/dedsec/Developer/AstraSignal` (реальный каталог). `/Users/dedsec/Documents/Signal Clone/AstraSignal` — символическая ссылка на него. **Путь к рабочему пространству не должен содержать пробелов:** скрипт сборки Signal-iOS `Scripts/update_plist_info.sh` делает `cd $PROJECT_DIR` без кавычек, а Xcode разрешает символические ссылки в реальный путь (подробнее в BUILD_STATUS.md).

`ios/` и `android/` — независимые git-репозитории. Корень `AstraSignal/` пока не является git-репозиторием (см. открытый вопрос 1 в BUILD_STATUS.md).

Синхронизация с upstream: `git fetch upstream && git merge upstream/main` в ветке `astra-signal-*`. Push в upstream отключён: `remote.upstream.pushurl = DISABLED-do-not-push-to-upstream`.

## 3. iOS

| Аспект | Факт | |
|---|---|---|
| Язык | Swift (основной), около 72 файлов ObjC в SignalServiceKit | [V] |
| Сборка | `Signal.xcworkspace`, Swift Package Manager (без CocoaPods и Bazel) | [V] |
| Xcode | Требуется 27.2 (`.xcode-version`); установлен 27.2 (27B52) | [V] |
| Минимальная iOS | 15.0 (`IPHONEOS_DEPLOYMENT_TARGET`) | [V] |
| Цели | `Signal`, `SignalNSE` (Notification Service Extension), `SignalShareExtension` | [V] |
| Модули | `SignalServiceKit` (протокол, БД, сеть), `SignalUI` (общий UI), `Signal/` (приложение) | [V] |
| Пакеты SPM | LibSignalClient, SignalRingRTC, GRDB, SQLCipher, SwiftProtobuf, MobileCoin, SDWebImage, Lottie и др. | [V: лог resolve] |
| Протокол | libsignal: X3DH, Double Ratchet (`SignalServiceKit/Axolotl/`), sealed sender (`MessageSender.swift`) | [V] |
| БД | GRDB поверх SQLCipher (`GRDBDatabaseStorageAdapter.swift`), 48-байтовый ключ в Keychain | [V] |
| Вложения | Пофайловое шифрование AES, каталог `attachment_files/` | [V] |
| Настройки | Хранилища ключ-значение в БД; часть синхронизируется через StorageService | [V] |
| Push | APNs + websocket, NSE | [V] |
| Подпись | `DEVELOPMENT_TEAM = U68MSDN6DR` (команда Signal), `SIGNAL_BUNDLEID_PREFIX = org.whispersystems` | [V] |

**Точки расширения для AstraSignal на iOS (предварительно, проверить перед реализацией):**
- Квитанции о прочтении и индикатор набора: `OWSReceiptManager`, `TypingIndicatorsImpl`, `PrivacySettingsViewController` (G2, G7, G8).
- Истории: `StoryManager.areViewReceiptsEnabled` (G6).
- Блокировка экрана: `ScreenLock` + `LAContext` (P1, P2).
- Отправка сообщений: `MessageSender` (E4, точка до шифрования).
- Новые настройки AstraSignal: отдельное хранилище ключ-значение в зашифрованной БД, не `UserDefaults`.

## 4. Android

| Аспект | Факт | |
|---|---|---|
| Язык | Kotlin 2.2.20 и Java: в `app/src/main` 2718 `.kt` и 1071 `.java` | [V] |
| Сборка | Gradle 9.6.0 (wrapper), Android Gradle Plugin 9.4.0 | [V] |
| JDK | Java 21 (`javaVersion = "21"`, `jvmToolchain` в модулях `core/*`, `lintchecks`, `fast-lint`) | [V] |
| SDK | compileSdk 37, targetSdk 36, minSdk 23, build-tools 36.0.0, NDK 28.0.13004108 | [V: `libs.versions.toml`] |
| Флейворы | `distribution`: play, website, github, nightly; `environment`: prod, staging | [V: `app/build.gradle.kts:454–495`] |
| Модули | `app`, `core:*` (util, network, ui, database, serialization), `lib:*` (libsignal-service, storage, contacts, …), `feature:*` (app-settings, registration, camera, …) | [V: `settings.gradle.kts`] |
| Протокол | `org.signal:libsignal-android` 0.108.8; `lib/libsignal-service` | [V] |
| БД | SQLCipher for Android 4.17.0; `SignalDatabase.kt`; секрет через `DatabaseSecretProvider` + `KeyStoreHelper` (Android Keystore) | [V] |
| Настройки | `SignalStore` и `keyvalue/SettingsValues.kt` | [V] |
| Push | FCM (`gcm/FcmReceiveService.java`); без Play Services — websocket в foreground-сервисе `IncomingMessageObserver.ForegroundService` | [V] |
| Звонки | RingRTC 2.77.0 | [V] |
| Лицензия | AGPL-3.0 | [V] |

**Готовые аналоги функций AstraGram, которых нет на iOS:**
- **Incognito keyboard** (`SettingsValues.isIncognitoKeyboardEnabled`, `IME_FLAG_NO_PERSONALIZED_LEARNING`) [V]. Это легальный аналог P4 на Android: клавиатуре запрещается запоминать ввод. Полный запрет сторонних клавиатур в Android также невозможен.
- **Screen security** (`isScreenSecurityEnabled`, `FLAG_SECURE`, `TemporaryScreenshotSecurity.kt`) [V]. Аналог P3/P5 на уровне ОС.
- **Режим без FCM** (websocket в foreground-сервисе) [V]. Законная замена «keep-alive» (O14) на Android, без трюка с беззвучным аудио.

**Точки расширения на Android (предварительно):**
- Квитанции, набор, истории: `messages/ReceiptMessageProcessor.kt`, `DataMessageProcessor.kt`, `SettingsValues`, `StoryValues` (G2, G6–G8).
- Блокировка экрана: `service/KeyCachingService.java`, `PassphrasePromptActivity.java` (P1, P2).
- Буфер обмена: `components/ComposeText.java` и др. (P9; на Android 13+ есть `ClipDescription.EXTRA_IS_SENSITIVE`).
- Превью ссылок: `linkpreview/LinkPreviewRepository` (P8).
- Удалённое удаление и одноразовые сообщения: `database/MessageTable.kt`, `MessageRecord.java`. Эти места не меняются (см. раздел 6).

## 5. Общая модель функций

Каждая функция имеет один ID и одну строку в чек-листе. Статус ведётся отдельно по платформам:

| ID | Требование (общее) | iOS | Android | Ограничение платформы |
|---|---|---|---|---|
| пример: P4 | Не давать клавиатуре запоминать ввод | только поля secure entry | incognito keyboard (уже есть) | iOS не умеет запрещать сторонние клавиатуры |

Правило готовности: функция закрыта, когда она работает на обеих платформах **или** ограничение одной из платформ явно записано в чек-листе.

Общие договорённости:
- Префикс `Astra` для новых типов и файлов на обеих платформах.
- Все новые настройки хранятся в зашифрованной БД платформы (GRDB/SQLCipher на iOS, SignalStore/SQLCipher на Android), не в `UserDefaults` или `SharedPreferences`.
- Секреты (ключ API ИИ и т.п.) — в Keychain (iOS) и Android Keystore (Android).
- По умолчанию новая функция выключена, если она меняет то, что видит собеседник.
- Флаги функций — локальные, без remote config Signal (его сервер принадлежит Signal).

## 6. Неизменяемые части

Эти части не меняются ни при какой функции:
- libsignal и всё, что строит, шифрует или проверяет сообщения (`SignalServiceKit/Axolotl/`, `MessageSender`; `lib/libsignal-service`).
- Регистрация, PIN, SVR, привязка устройств.
- Шифрование локальной БД и вложений.
- Семантика исчезающих сообщений, одноразового просмотра и удаления для всех (D1, D2, D5, D6 в спецификации помечены «не делать»).
- Защита от снимков экрана (P6 «не делать»).

## 7. Лицензия и бренд

Оба репозитория под AGPL-3.0 [V: `LICENSE`]. AstraSignal как производная работа наследует AGPL, включая обязанность предоставлять исходный код пользователям. Использование названия и логотипа Signal в форке регулируется товарным знаком Signal; политика не проверялась [U]. Ребрендинг — отдельное решение, вне вехи 1.

Важно: сборки AstraSignal не могут использовать APNs- и FCM-учётные данные Signal. Push в собственной сборке работать не будет без собственной инфраструктуры, а для неё нужен сервер Signal (см. BUILD_STATUS.md, раздел «Ограничения»).
