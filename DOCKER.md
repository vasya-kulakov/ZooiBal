# Docker Compose

Compose запускает PostgreSQL, FastAPI и собранный frontend. Веб-интерфейс доступен на `http://localhost:8080`, Swagger UI backend — на `http://localhost:8000/docs`.

## Первый запуск

Нужны Docker Desktop (Windows/macOS) или Docker Engine с Compose plugin (Linux), а также файл `Database/backup.dump`.

В корне проекта:

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose ps
```

Для Linux/macOS вместо `Copy-Item` используйте `cp .env.example .env`.

PostgreSQL восстанавливает backup при первом создании пустого volume. Скрипт поддерживает custom-format архив `pg_dump` и plain SQL dump. Файл backup подключается к контейнеру БД только для чтения и исключён из Docker build context. Если файл хранится в другом месте, укажите путь к нему в `DATABASE_BACKUP_PATH` в `.env`.

## Данные и повторный запуск

Данные PostgreSQL сохраняются в именованном volume `postgres_data`. Обычные `docker compose down` и последующий `docker compose up` сохраняют базу; backup повторно не загружается. Для обновления только кода используйте `docker compose up --build -d`.

Удаление volume необратимо удаляет локальную БД. Если действительно нужно создать её заново из backup, остановите проект командой `docker compose down -v`, затем повторите первый запуск. Не выполняйте эту команду, если нужно сохранить внесённые данные.

## Настройки

- `POSTGRES_VERSION` задаёт версию PostgreSQL (по умолчанию 17); для архивов, созданных более новой версией `pg_dump`, используйте совместимую версию PostgreSQL.
- `POSTGRES_PASSWORD` и `JWT__SECRET_KEY` — локальные значения из `.env.example`; замените их перед публикацией сервиса.
- `DATABASE_BACKUP_PATH` задаёт путь к backup относительно корня проекта.
- `API_PORT` и `WEB_PORT` меняют локальные порты. Сервисы привязаны к `127.0.0.1`, а PostgreSQL доступен только внутри Docker-сети.

Compose передаёт FastAPI `DB_HOST=db` и остальные параметры подключения. Nginx во frontend проксирует `/api/v1` и `/openapi.json` к API, поэтому отдельная настройка CORS для этой сборки не нужна.
