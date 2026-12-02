# VideoPilot task dependencies

Each entry states the prerequisite task that the dependent task waits for.

- `phase-2-catalog` — Каталогизация медиа depends on `phase-1-skeleton` — Создание минимального ядра.
- `phase-3-scenes` — Извлечение кадров и обнаружение сцен depends on `phase-2-catalog` — Каталогизация медиа.
- `phase-4-ollama` — Анализ кадров через Ollama depends on `phase-3-scenes` — Извлечение кадров и обнаружение сцен.
- `phase-5-transcription` — Транскрибация аудио depends on `phase-2-catalog` — Каталогизация медиа.
- `phase-6-search-metadata` — Добавление базового поиска по метаданным depends on `phase-2-catalog` — Каталогизация медиа.
- `phase-6-search-transcript` — Добавление поиска по транскриптам depends on `phase-5-transcription` — Транскрибация аудио.
- `phase-6-search-transcript` — Добавление поиска по транскриптам depends on `phase-6-search-metadata` — Добавление базового поиска по метаданным.
- `phase-6-search-unified` — Объединение поисковых источников depends on `phase-6-search-metadata` — Добавление базового поиска по метаданным.
- `phase-6-search-unified` — Объединение поисковых источников depends on `phase-6-search-transcript` — Добавление поиска по транскриптам.
- `phase-6-search-unified` — Объединение поисковых источников depends on `phase-6-search-visual` — Добавление поиска по визуальным описаниям.
- `phase-6-search-visual` — Добавление поиска по визуальным описаниям depends on `phase-4-ollama` — Анализ кадров через Ollama.
- `phase-6-search-visual` — Добавление поиска по визуальным описаниям depends on `phase-6-search-metadata` — Добавление базового поиска по метаданным.
- `phase-7-storyboard` — Подготовка структуры ролика depends on `phase-6-search-unified` — Объединение поисковых источников.
- `phase-8-resolve-readonly` — Подключение DaVinci Resolve только для чтения depends on `phase-7-storyboard` — Подготовка структуры ролика.
- `phase-9-edit-design` — Проектирование управляемого монтажа depends on `phase-8-resolve-readonly` — Подключение DaVinci Resolve только для чтения.
