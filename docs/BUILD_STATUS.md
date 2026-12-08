# AstraSignal — Статус сборки

Дата проверки: 2026-12-08. Веха 1: собирались **оригинальные** приложения Signal без изменений. После решений владельца в ветках есть служебные коммиты (идентификаторы, фикс скрипта) — см. «Решения владельца».

## Итог вехи 1

| Платформа | Сборка | Запуск | Доказательство |
|---|---|---|---|
| iOS | **BUILD SUCCEEDED** (Debug, симулятор) | Запущено в симуляторе iPhone 17 Pro, iOS 26.3: экран приветствия | `evidence/ios-simulator-launch.png` |
| Android | **BUILD SUCCESSFUL** за 26 мин 19 с (`assemblePlayProdDebug`) | Установлено и запущено в эмуляторе Android 15 (API 35, arm64): `RegistrationActivity` | `evidence/android-emulator-launch.png` |

Регистрация аккаунта не выполнялась: нужен реальный номер телефона, а это решение владельца (см. «Открытые вопросы»).

## Репозитории

| | iOS | Android |
|---|---|---|
| Каталог | `AstraSignal/ios` | `AstraSignal/android` |
| Источник | https://github.com/signalapp/Signal-iOS | https://github.com/signalapp/Signal-Android |
| Remote | `upstream` (push отключён: `DISABLED-do-not-push-to-upstream`) | то же |
| Исходная ветка | `main` | `main` |
| **Исходный коммит** | `bfac545b7c9c0797bed7ef56a6ead8c44fdf6e2d` (2026-12-02, «Update translations») | `a9e65a59fbe7780966d2d3cf15623e9d2a0c2541` (2026-12-03, «Bump version to 8.38.2») |
| Ближайший тег | `5.38.0.0-internal` | `v8.38.2` |
| Коммитов в истории | 41 288 | 21 590 |
| Ветка разработки | `astra-signal-ios` | `astra-signal-android` |
| Способ клонирования | полная история коммитов, `--filter=blob:none` (содержимое старых файлов догружается по запросу) | то же |

Отслеживание обновлений: `scripts/sync-upstream.sh` делает `fetch` и показывает число новых коммитов upstream. Слияние выполняется вручную.

## Окружение

Машина: macOS 27.2.1, Apple Silicon (arm64).

### iOS
| Компонент | Требуется (upstream) | Установлено |
|---|---|---|
| Xcode | 27.2 (`.xcode-version`) | 27.2 (27B52) ✅ |
| Swift | из Xcode | 6.4.2 |
| SDK | iOS Simulator | iphonesimulator27.2, iphoneos27.2 |
| Минимальная iOS | 15.0 | — |
| Зависимости | SPM (разрешены автоматически): LibSignalClient, SignalRingRTC, GRDB, SQLCipher, SwiftProtobuf, MobileCoin, SDWebImage, libwebp, Lottie, BonMot, PureLayout, CocoaLumberjack, libPhoneNumber, swift-log, blurhash, BinaryDependencies | ✅ |
| Ruby (fastlane) | 3.4.13 (`.ruby-version`) | не нужен для локальной сборки |
| Симуляторы | — | iOS 26.3: iPhone 17 Pro/Pro Max/17/17e/Air; iOS 27.2: iPhone 18 Pro/Pro Max, 17, 17e, Air, Duo |
| Подпись | `DEVELOPMENT_TEAM = U68MSDN6DR` (Signal) | для симулятора не нужна; для устройства нужен свой Team ID |

### Android
| Компонент | Требуется (upstream) | Установлено |
|---|---|---|
| JDK | 21 (`javaVersion`, `jvmToolchain`) | Eclipse Temurin 21.0.13.1+2, в `.build/toolchains/jdk-21` (SHA-256 проверен) ✅ |
| Gradle | 9.6.0 (wrapper) | 9.6.0 ✅ |
| AGP | 9.4.0 | ✅ |
| Kotlin | 2.2.20 (плагин); embedded Gradle Kotlin 2.3.21 | ✅ |
| compileSdk / targetSdk / minSdk | 37 / 36 / 23 | android-37.0 установлен Gradle автоматически ✅ |
| build-tools | 36.0.0 | ✅ |
| NDK | 28.0.13004108 (`libs.versions.toml`) | для `playProdDebug` не понадобился |
| Android SDK | — | `~/Library/Android/sdk` (новый каталог; лицензии скопированы из `~/Android/emu-sdk`) |
| Android Studio | — | 2026.2 (встроенный JBR 25 не подходит для toolchain 21) |
| Эмулятор | — | `~/Android/emu-sdk/emulator`; AVD `arizona_research` (API 35, google_apis, arm64) запускался **только с `-read-only`** |

## Команды сборки

iOS (из `AstraSignal/`):
```sh
scripts/build-ios.sh
# эквивалент:
cd ios && xcodebuild build -workspace Signal.xcworkspace -scheme Signal -configuration Debug \
  -destination 'generic/platform=iOS Simulator' -derivedDataPath ../.build/ios-DerivedData
```
Результат: `.build/ios-DerivedData/Build/Products/Debug-iphonesimulator/Signal.app` (784 МБ, bundle id `org.whispersystems.signal`).

Android (из `AstraSignal/`):
```sh
scripts/build-android.sh            # по умолчанию PlayProdDebug
# эквивалент:
export JAVA_HOME="$PWD/.build/toolchains/jdk-21/Contents/Home"
cd android && ./gradlew assemblePlayProdDebug
```
Результат: `android/app/build/outputs/apk/playProd/debug/Signal-Android-play-prod-{arm64-v8a,armeabi-v7a,x86,x86_64,universal}-debug-8.38.2.apk`. Для эмулятора на Apple Silicon используется arm64-v8a (442 МБ). Пакет `org.thoughtcrime.securesms`.

Запуск в эмуляторе:
```sh
ANDROID_SDK_ROOT=~/Android/emu-sdk ~/Android/emu-sdk/emulator/emulator -avd arizona_research -read-only -no-snapshot-save
~/Library/Android/sdk/platform-tools/adb install -r <apk>
~/Library/Android/sdk/platform-tools/adb shell monkey -p org.thoughtcrime.securesms -c android.intent.category.LAUNCHER 1
```

## Обнаруженные проблемы

### 1. iOS: сборка падает, если в пути есть пробел — РЕШЕНО обходом
- **Симптом:** `** BUILD FAILED **`, `PhaseScriptExecution Run Script: update_plist_info (in target 'Signal')`. Весь код при этом компилируется.
- **Причина:** `ios/Scripts/update_plist_info.sh` выполняет `cd $PROJECT_DIR` без кавычек. Исходный путь `/Users/dedsec/Documents/Signal Clone/...` содержит пробел.
- **Что не помогло:** символическая ссылка без пробела. Xcode разрешает ссылку в реальный путь, и `PROJECT_DIR` снова содержит пробел.
- **Решение:** рабочее пространство физически перенесено в `/Users/dedsec/Developer/AstraSignal`. `/Users/dedsec/Documents/Signal Clone/AstraSignal` теперь символическая ссылка на него. Код Signal не менялся.
- **Исправлено в коде (решение владельца):** коммит `eb8c5293f5` в `astra-signal-ios` — `cd "$PROJECT_DIR"`. Сборка из пути с пробелом теперь тоже должна проходить; рабочее пространство всё равно остаётся в пути без пробелов.

### 2. Android: нет JDK 21 — РЕШЕНО
Системного JDK не было. Встроенный в Android Studio JBR 25 не удовлетворяет `jvmToolchain(21)`, а автозагрузка toolchain (foojay) в проекте не настроена. Скачан Temurin 21 (`.build/toolchains/jdk-21`).

### 3. Android SDK был неполным — РЕШЕНО
В `~/Android/emu-sdk` были только emulator, platform-tools и system image. Создан отдельный `~/Library/Android/sdk`; Gradle сам установил platform android-37.0 (rev 2), build-tools 36.0.0 и platform-tools 37.0.3.

### Предупреждения (не ошибки)
- iOS: 2 предупреждения `appintentsmetadataprocessor: Metadata extraction skipped` — штатные.
- Android: предупреждения Kotlin о deprecated API (`Locale(String, String)` и др.) и об экспериментальных опциях AGP (`enableScreenshotTest`, `enableTestFixturesKotlinSupport`, `disallowKotlinSourceSets`). Это upstream-код, мы его не меняли.

## Решения владельца (2026-12-08) и их проверка

| Вопрос | Решение | Сделано | Проверка |
|---|---|---|---|
| Идентификаторы | `com.dedsec.astrasignal` | iOS: коммит `7d087a1a5b`; Android: коммит `1263396e69` | обе сборки прошли, оба приложения запущены (см. ниже) |
| Git для корня | локальный репозиторий | `AstraSignal/` — git, ветка `main`; `ios/`, `android/`, `.build/` в `.gitignore` | ничего не пушится |
| `update_plist_info.sh` | исправить отдельным коммитом | `eb8c5293f5` | сборка iOS прошла |
| Диск | удалить только Android build | `android/app/build` удалён (после проверочной пересборки — повторно); arm64 APK сохранён в `.build/artifacts/` | свободно 39 ГБ |

### Идентификаторы AstraSignal

| | iOS | Android |
|---|---|---|
| Приложение | `com.dedsec.astrasignal` | `com.dedsec.astrasignal` (`applicationId` в `defaultConfig`) |
| Расширения | `com.dedsec.astrasignal.SignalNSE`, `com.dedsec.astrasignal.shareextension` | — |
| Префикс / namespace | `SIGNAL_BUNDLEID_PREFIX = com.dedsec` | `namespace = org.thoughtcrime.securesms` (не менялся: пакет классов R/BuildConfig) |
| App group / keychain | `group.com.dedsec.signal.group`, `<TeamID>.com.dedsec.signal` (выводятся из префикса, совпадают с `TSConstants.applicationGroup`) | разрешение `com.dedsec.astrasignal.ACCESS_SECRETS` (signature), `granted=true` |
| Флейвор staging | `group....staging` | `com.dedsec.astrasignal.staging` |

Проверка: в симуляторе iOS установлены одновременно `com.dedsec.astrasignal` и `org.whispersystems.signal`; в эмуляторе Android — `com.dedsec.astrasignal` и `org.thoughtcrime.securesms`. Оба AstraSignal запускаются и открывают регистрацию (`evidence/ios-astrasignal-id-launch.png`, `evidence/android-astrasignal-id-launch.png`). Пересборка Android с новым id — 3 мин 17 с (кэш Gradle).

Что сознательно не менялось: название приложения на экране («Signal»), иконки, URL-схема `sgnl://` на iOS и associated domains (`signal.me`, `signal.group`). Если на устройстве стоят оба приложения, ссылки `sgnl://` может открыть любое из них.

## Ограничения

1. **Push-уведомления в своей сборке не работают.** APNs (iOS) и FCM (Android) привязаны к сертификатам и проекту Signal. Signal об этом пишет в `ios/BUILDING.md`. На Android без FCM есть режим websocket в foreground-сервисе [V: `IncomingMessageObserver.ForegroundService`].
2. **Регистрация на сервере Signal из собственной сборки не проверена.** Может потребоваться капча и подтверждение по SMS. Для разработки нужны тестовые номера.
3. **FCM на Android не работает с новым applicationId.** `app/src/main/res/values/firebase_messaging.xml` содержит Firebase-проект Signal, привязанный к пакету `org.thoughtcrime.securesms`. Для push нужен свой Firebase-проект; без него приложение должно перейти на websocket в foreground-сервисе (поведение при регистрации не проверено [U]).
4. **iOS на устройстве** требует собственного Apple Developer Team ID (сейчас в проекте `DEVELOPMENT_TEAM = U68MSDN6DR` — команда Signal; keychain group строится от него) и отключения возможностей, недоступных третьим лицам (Push, Apple Pay и др., см. `ios/BUILDING.md`).
5. **Место на диске:** свободно **39 ГБ (96%)**. Каждая сборка Android создаёт `android/app/build` около 9 ГБ; `.build/ios-DerivedData` около 10 ГБ; `~/.gradle` около 6 ГБ. Очистка: `rm -rf .build/ios-DerivedData`, `cd android && ./gradlew clean`.

## Открытые вопросы (нужно решение владельца)

1. Тестовые номера телефонов для регистрации двух аккаунтов на сервере Signal (нужны для ручной проверки функций).
2. Собственный Apple Developer Team ID для запуска на iPhone (для симулятора не нужен).
3. Собственный Firebase-проект для push на Android — или работаем без FCM (websocket).
4. Название приложения на экране («Signal» → «AstraSignal») — относится к брендингу, отложено.
