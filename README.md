# Aiohttp Ads API

Асинхронный REST API для сайта объявлений.

## Стек технологий

- Python 3.13
- Aiohttp
- SQLAlchemy
- SQLite
- Aiosqlite
- Docker

## Методы API

| Метод | URL | Описание |
|---|---|---|
| GET | /health | Проверка работы сервера |
| POST | /users | Регистрация пользователя |
| POST | /ads | Создание объявления |
| GET | /ads/{id} | Получение объявления |
| PATCH | /ads/{id} | Редактирование объявления |
| DELETE | /ads/{id} | Удаление объявления |

Создание объявлений требует аутентификации.
Редактирование и удаление доступны только владельцу.
Используется HTTP Basic Authentication.

## Локальный запуск

```bash
pip install -r requirements.txt
python app.py
```

## Запуск через Docker

```bash
docker build -t aiohttp-ads:1.0 .
docker run -d --name aiohttp-ads -p 127.0.0.1:8085:8085 aiohttp-ads:1.0
```

## Проверка работоспособности

GET http://127.0.0.1:8085/health

Ожидаемый статус: 200 OK.