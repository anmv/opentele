# OpenTele

OpenTele генерирует профиль клиента Telegram для Python-проектов. Профиль содержит модель устройства, версию ОС, версию Telegram и языковые параметры.

Telethon задаёт слой TL, с которым работает соединение. OpenTele использует переданный номер слоя, чтобы выбрать совместимую версию Telegram из проверенного списка. Подключением и сессией управляет вызывающий проект.

## Установка

Закрепите тег `v1.17.0` в зависимостях. Для Poetry добавьте или замените запись в `pyproject.toml`, затем выполните `poetry update opentele`.

```toml
[tool.poetry.dependencies]
opentele = { git = "https://github.com/anmv/opentele.git", tag = "v1.17.0" }
```

Установка через pip.

```sh
python -m pip install "opentele @ git+https://github.com/anmv/opentele.git@v1.17.0"
```

## Telegram Desktop

Передайте `LAYER` из версии Telethon, установленной в самом проекте.

```python
from opentele.api import API
from telethon.tl.alltlobjects import LAYER

profile = API.TelegramDesktop.Generate(
    system="windows",
    unique_id="profile-42",
    layer=LAYER,
)
```

| Слой | Telethon | Доступные версии Telegram Desktop |
| --- | --- | --- |
| 227 | 1.44.0 | 6.9.3 |
| 229 | 1.45.0 | 7.1.1–7.1.5, 7.2.5, 7.2.7–7.2.9 |
| 233 | 1.46.0 | 7.4.0–7.4.4 |

`system` принимает `windows`, `macos` или `linux`. Для слоёв 229 и 233 генератор выбирает проверенные сочетания моделей и ОС для Windows и macOS, а строку версии приложения формирует с учётом платформы. Windows x64 получает суффикс `x64`, Apple Silicon — `arm64`, обычная сборка Linux x64 — версию без суффикса.

При одинаковых `system`, `layer`, `unique_id` и теге OpenTele выбор воспроизводим. Без `unique_id` профиль выбирается случайно. Без `layer` Desktop использует прежний каталог устройств и версию 6.9.3, соответствующую слою 227. Неподдерживаемый явный слой вызывает `ValueError`.

## Мобильные и нативные клиенты

| Генератор | Поведение в v1.17.0 |
| --- | --- |
| `API.TelegramAndroid.Generate()` | Генерирует Android-устройство и версию ОС. Версия Telegram фиксирована на `11.14.0 (6102)`. Выбор по слою отсутствует. |
| `API.TelegramIOS.Generate(layer=233)` | Подбирает совместимую пару iPhone и iOS и возвращает Telegram `13.2 (36535)`. Явный слой 229 вызывает `ValueError`. Вызов без слоя использует прежний каталог и Telegram `11.13.3`. |
| `API.TelegramMacOS.Generate()` | Генерирует профиль нативного Telegram для macOS с фиксированной версией `8.4` и `lang_pack="macos"`. Кроссплатформенный Telegram Desktop на Mac создаётся через `API.TelegramDesktop.Generate(system="macos", layer=LAYER)` и использует `lang_pack="tdesktop"`. |

## Подключение в существующем проекте

1. Закрепите тег в зависимостях проекта и обновите запись OpenTele в его lock-файле.
2. В месте создания нового Desktop-профиля добавьте `layer=LAYER` к существующему вызову `Generate()`. Выбранную платформу по-прежнему передавайте через `system`.
3. Используйте `profile.device_model`, `profile.system_version`, `profile.app_version`, `profile.lang_code` и `profile.system_lang_code` в существующей фабрике клиента. Если фабрика поддерживает `lang_pack`, передайте значение из профиля.
4. Сохраните поля нового профиля рядом с сессией. При повторном подключении используйте сохранённые значения.

[Документация Telegram о слоях TL](https://core.telegram.org/api/invoking#layers) · [Тег OpenTele v1.17.0](https://github.com/anmv/opentele/tree/v1.17.0)
