# Taskich • лабораторная работа 4

Проект запускается в двух контейнерах. PostgreSQL 16 хранит данные в именованном томе. Контейнер app ждёт готовности БД, выполняет `alembic upgrade head`, затем `alembic check` и запускает FastAPI. При первом запуске появляются три пользователя, два проекта и пять задач. Существующая SQLite не импортируется.

## Запуск в Windows

Запусти Docker Desktop в режиме Linux containers. Распакуй архив и открой PowerShell в папке с docker-compose.yaml. При первом запуске нужен интернет для загрузки образов и пакетов.

```powershell
docker version
docker compose up -d --build
docker compose ps
docker compose logs app
```

В выводе docker version должны быть Client и Server. Дождись сообщения Application startup complete. Открой [приложение](http://localhost:8000) или [Swagger UI](http://localhost:8000/docs).

Локальные параметры для DBeaver или pgAdmin — PostgreSQL, 127.0.0.1, порт 5433, база и логин taskich, пароль taskich_local. Контейнер app подключается к db:5432. Если порт занят, скопируй .env.example в .env и поменяй PG_PORT или WEB_PORT. Пароль для локальной демонстрации можно изменить до первой инициализации тома. Приложение без авторизации доступно только на локальном интерфейсе хоста.

## Проверка и защита

```powershell
docker compose exec app alembic current
docker compose exec app alembic check
docker compose exec db psql -U taskich -d taskich -c "\dt"
docker compose exec db psql -U taskich -d taskich -c "\d tasks"
docker compose exec app python verify.py
```

Ожидаются версия 0001_taskich (head), шесть предметных таблиц и alembic_version. Последняя команда использует случайную временную схему. Она выполняет через API Alembic эквиваленты `alembic init migrations`, `alembic revision --autogenerate -m "Taskich from empty schema"`, `alembic upgrade head`, проверки и откат. Затем отдельно применяет сохранённую миграцию, проверяет API, связи и откат. Успешный результат заканчивается строкой PostgreSQL and Alembic OK. Для диагностики при остановленном app используй `docker compose run --rm app python verify.py`.

Покажи связь M:N в psql командой `docker compose exec db psql -U taskich -d taskich`. Выполни запрос и выйди через `\q`.

```sql
SELECT t.id, t.title, p.name AS project, u.username,
       string_agg(g.name, ', ' ORDER BY g.name) AS tags
FROM tasks AS t
LEFT JOIN projects AS p ON p.id = t.project_id
LEFT JOIN users AS u ON u.id = t.assignee_id
LEFT JOIN task_tags AS tt ON tt.task_id = t.id
LEFT JOIN tags AS g ON g.id = tt.tag_id
GROUP BY t.id, p.name, u.username
ORDER BY t.id;
```

Консольное меню запускается через `docker compose exec app python -m taskich.cli`. Для демонстрации есть логины alice, bob и charlie. Команда `docker compose down` остановит контейнеры с сохранением тома.

## Изменение схемы

Сначала определяем сущности, ключи, ограничения и правила удаления в [ER-модели](docs/er.md). Сохранённая начальная миграция написана вручную по схеме и не зависит от текущих классов ORM. Таблицы создаёт только Alembic. ORM отображает схему на классы, мапперы преобразуют строки в dataclass, а репозитории выполняют операции в общей транзакции Unit of Work.

Для дальнейшей разработки с установленным uv и стандартными значениями подключения запусти из корня проекта следующие команды. В Docker достаточно оставить запущенной базу.

```powershell
docker compose up -d --wait db
uv sync
uv run alembic upgrade head
uv run alembic check
uv run python main.py
```

После изменения ER-модели и ORM выполни `uv run alembic revision --autogenerate -m "describe change"`, проверь upgrade и downgrade вручную, затем `uv run alembic upgrade head` и `uv run alembic check`. Для обновления контейнера пересобери app. Повторный init в корне не требуется. Если параметры в .env менялись, используй `uv run --env-file .env` вместо `uv run`.

Исходное описание планируемого продукта находится в docs/specification.md. [Методичка лабораторной работы](https://gist.github.com/Tamerlan91011/8c9f81979009bbffe1f3ce8b7e92fad6).
