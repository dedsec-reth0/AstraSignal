# AstraSignal — Статус сборки

Дата проверки: 2026-12-08. Собирались **оригинальные** приложения Signal без изменений: на момент сборки ветки `astra-signal-*` совпадают с upstream.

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
- **Возможное улучшение:** однострочное исправление (`cd "$PROJECT_DIR"`) в ветке `astra-signal-ios` — отдельным коммитом и только с одобрения владельца.

### 2. Android: нет JDK 21 — РЕШЕНО
Системного JDK не было. Встроенный в Android Studio JBR 25 не удовлетворяет `jvmToolchain(21)`, а автозагрузка toolchain (foojay) в проекте не настроена. Скачан Temurin 21 (`.build/toolchains/jdk-21`).

### 3. Android SDK был неполным — РЕШЕНО
В `~/Android/emu-sdk` были только emulator, platform-tools и system image. Создан отдельный `~/Library/Android/sdk`; Gradle сам установил platform android-37.0 (rev 2), build-tools 36.0.0 и platform-tools 37.0.3.

### Предупреждения (не ошибки)
- iOS: 2 предупреждения `appintentsmetadataprocessor: Metadata extraction skipped` — штатные.
- Android: предупреждения Kotlin о deprecated API (`Locale(String, String)` и др.) и об экспериментальных опциях AGP (`enableScreenshotTest`, `enableTestFixturesKotlinSupport`, `disallowKotlinSourceSets`). Это upstream-код, мы его не меняли.

## Ограничения

1. **Push-уведомления в своей сборке не работают.** APNs (iOS) и FCM (Android) привязаны к сертификатам и проекту Signal. Signal об этом пишет в `ios/BUILDING.md`. На Android без FCM есть режим websocket в foreground-сервисе [V: `IncomingMessageObserver.ForegroundService`].
2. **Регистрация на сервере Signal из собственной сборки не проверена.** Может потребоваться капча и подтверждение по SMS. Для разработки нужны тестовые номера.
3. **Идентификаторы совпадают с официальным Signal.** iOS `org.whispersystems.signal`, Android `org.thoughtcrime.securesms`. На реальном устройстве сборка AstraSignal конфликтует с установленным Signal. Перед установкой на телефоны нужны свои bundle id и applicationId (iOS: `SIGNAL_BUNDLEID_PREFIX`; Android: `applicationId`/суффикс).
4. **iOS на устройстве** требует собственного Apple Developer Team ID и отключения возможностей, недоступных третьим лицам (Push, Apple Pay и др., см. `ios/BUILDING.md`).
5. **Место на диске:** после сборок свободно **31 ГБ (диск заполнен на 97%)**. Занято: `android/` 9,9 ГБ (в основном `app/build`), `.build/` 10 ГБ (DerivedData iOS), `~/.gradle` 5,9 ГБ. Release-сборки и второй вариант Android могут не поместиться. Очистка: `rm -rf .build/ios-DerivedData`, `cd android && ./gradlew clean`.

## Открытые вопросы (нужно решение владельца)

1. Делать ли корень `AstraSignal/` отдельным git-репозиторием для `docs/` и `scripts/` (без вложения `ios/` и `android/`)?
2. Собственные bundle id / applicationId и название приложения.
3. Тестовые номера для регистрации двух аккаунтов на сервере Signal.
4. Нужен ли собственный Apple Developer Team для запуска на iPhone.
5. Исправлять ли `update_plist_info.sh` (кавычки) в ветке `astra-signal-ios`.
6. Освобождение места на диске перед дальнейшей работой.
