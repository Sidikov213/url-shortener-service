# URL Shortener (Bitly-like)

Микросервис сокращения ссылок (URL shortener) — аналог Bitly-подобных сервисов.
Поддерживает:
- создание коротких ссылок
- редиректы `302` на оригинальный URL
- подсчёт кликов и получение статистики



## Возможности

- `POST /shorten` — принимает длинный URL, валидирует его, генерирует уникальный `short_id` (6–8 символов, буквы и цифры), сохраняет в БД и возвращает `201`.
- `GET /{short_id}` — редиректит (`302`) на оригинальный URL и увеличивает счётчик кликов. Возвращает `404`, если ссылка не найдена.
- `GET /stats/{short_id}` — возвращает JSON:
  - `original_url`
  - `click_count`
  - `created_at`
  Возвращает `404`, если ссылка не найдена.
- Уникальность `short_id` гарантируется на уровне базы данных (`UNIQUE`).
- Реализованы ретраи при коллизиях генерации `short_id`.
- Валидация URL через FastAPI/Pydantic.
- Корректные HTTP-коды:
  - `201` при успешном создании
  - `302` при редиректе
  - `404` при отсутствии ссылки
  - `422` при неверном формате входных данных
- Логирование входящих запросов (метод/путь/статус/время).
- Документация и интерфейс:
  - Swagger UI: `GET /docs`
  - UI (простая веб-страница): `GET /`

## Стек технологий

- Python 3.11+
- FastAPI
- PostgreSQL
- SQLAlchemy (ORM)
- Alembic (миграции)
- Pytest (unit-тесты)
- Docker + docker-compose
- Переменные окружения через `.env`

## Структура проекта

```text
app/
  main.py
  api/
    links.py          # REST API: shorten / redirect / stats
    ui.py             # UI на `/`
  db/
    base.py           # Declarative Base
    session.py        # engine/session factory + FastAPI dependency
    settings.py       # конфигурация из env
  models/
    link.py           # ORM модель `links`
  schemas/
    links.py          # Pydantic схемы
  services/
    url_shortener.py # business-логика

alembic/
  env.py
  versions/           # миграции

tests/
  conftest.py
  test_links.py

Dockerfile
docker-compose.yml
.env.example
README.md
```

Кратко по слоям:
- `api/` — HTTP endpoints и UI
- `models/` + `db/` — схема данных и подключение/сессии
- `schemas/` — контракты запросов/ответов (Pydantic)
- `services/` — business-логика (генерация `short_id`, инкремент кликов, получение stats)
- `alembic/` — миграции БД

## Установка и запуск (Docker Compose)

### 1) Подготовьте `.env`

1. Скопируйте файл:
   - `.env.example` -> `.env`
2. Проверьте переменные (рекомендуется использовать `DATABASE_URL`).

### 2) Запуск сервисов

В корне проекта:

```bash
docker compose up --build
# или (если у тебя старый docker-compose)
docker-compose up --build
```

При старте контейнер `app` автоматически применяет миграции:
- `alembic upgrade head`

### 3) Проверка

- UI: `http://127.0.0.1:8000/`
- Swagger UI: `http://127.0.0.1:8000/docs`

## Переменные окружения (`.env.example`)

Файл `.env.example`:

```bash
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=INFO

POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=urlshortener
POSTGRES_PORT=5432

DATABASE_URL=postgresql+psycopg2://postgres:postgres@postgres:5432/urlshortener
```

Примечания:
- В Docker хост `postgres` — это имя сервиса из `docker-compose.yml`.
- Приложение читает `.env` через `python-dotenv`.

## Запуск проекта локально (опционально)

1. Установите зависимости:

```bash
pip install -r requirements.txt
```

2. Заполните `.env` и убедитесь, что `DATABASE_URL` задан.

3. Примените миграции:

```bash
python -m alembic upgrade head
```

4. Запустите сервер:

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Запуск тестов

```bash
python -m pytest -q
```

Тесты используют временную SQLite БД, поэтому PostgreSQL не требуется для прогонки unit-тестов.

## Документация API (примеры curl + JSON)

### 1) `POST /shorten`

Запрос:

```bash
curl -sS -X POST "http://127.0.0.1:8000/shorten" -H "Content-Type: application/json" -d "{\"url\":\"https://example.com\"}"
```

Ответ (`201 Created`):

```json
{
  "short_id": "AbC123"
}
```

### 2) `GET /{short_id}` (редирект)

```bash
curl -sS -o /dev/null -D - "http://127.0.0.1:8000/<short_id>"
```

Ожидаемый результат:
- HTTP `302 Found`
- `Location: <original_url>`

### 3) `GET /stats/{short_id}`

```bash
curl -sS "http://127.0.0.1:8000/stats/<short_id>"
```

Ответ (`200 OK`):

```json
{
  "original_url": "https://example.com",
  "click_count": 2,
  "created_at": "2026-03-20T16:54:51.361272Z"
}
```

## Обработка ошибок

- `422 Unprocessable Entity`
  - невалидный `url` в `POST /shorten` (валидация FastAPI/Pydantic)
- `404 Not Found`
  - `short_id` не найден в `GET /{short_id}` или `GET /stats/{short_id}`
- `500 Internal Server Error`
  - непредвиденные ошибки (детали смотрите в логах контейнера/приложения)

## Возможные улучшения

Если нужно довести проект до более “production-grade” уровня, можно добавить:

- Rate limiting (например, на `POST /shorten` и редиректы)
- Расширенная нормализация URL (canonicalization)
- Проверка/запрет редиректов на небезопасные домены (internal/private IP и т.п.)
- Публичная страница администрирования (список ссылок, поиск)
- Оптимизация статистики (кэширование / batch обработка)
- Экспорт метрик (Prometheus) и централизованные логи


