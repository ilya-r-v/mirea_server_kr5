# Task Manager API

FastAPI-приложение для управления задачами с WebSocket-чатом.

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API будет доступен на http://localhost:8000  
Swagger UI: http://localhost:8000/docs

## Запуск тестов

```bash
pytest
```

## Запуск в Docker

```bash
docker compose up --build
```

Проверка:
```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
curl http://localhost:8000/health
```

## Структура проекта

```
app/
  main.py          — точка входа, регистрация роутеров
  dependencies.py  — зависимости: get_current_user, require_admin, get_storage
  schemas.py       — Pydantic-модели
  storage.py       — хранилище задач в памяти
  routers/
    tasks.py       — CRUD задач (/tasks)
    users.py       — маршруты пользователей (/users)
    admin.py       — административные маршруты (/admin)
    websocket.py   — WebSocket-комнаты (/ws/rooms)
tests/
  conftest.py                         — фикстуры
  test_tasks.py                       — тесты задания 1
  test_websocket.py                   — тесты задания 3
  test_dependencies_and_routing.py    — тесты задания 4
```

## HTTP-заголовки для авторизации

| Заголовок    | Описание                          |
|-------------|-----------------------------------|
| X-User-Id   | ID пользователя (обязательно)     |
| X-User-Role | Роль: `user` (по умолч.) / `admin`|