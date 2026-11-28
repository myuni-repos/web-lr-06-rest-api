# API биржи услуг

Учебное REST API на Django REST Framework, SimpleJWT и PostgreSQL.

## Запуск

```bash
docker compose up --build -d
docker compose exec web python manage.py createsuperuser
```

Миграции применяются при запуске `web`. Суперпользователь нужен для создания
категорий через API или [Django Admin](http://localhost:8000/admin/).

- [Swagger UI](http://localhost:8000/api/docs/)
- [Схема OpenAPI](http://localhost:8000/api/schema/)

Настройки Compose предназначены для локальной разработки. Если порт `8000`
занят, укажи `WEB_PORT=8001` в `.env` рядом с `compose.yaml` и открой адреса
с новым портом. CORS разрешает запросы к `/api/` с `http://localhost:3000` и
`http://localhost:5173`. Если фронтенд использует другой адрес, укажи его
в `CORS_ALLOWED_ORIGINS` (несколько адресов через запятую).

## Как попробовать в Swagger

1. Зарегистрируй пользователя: `POST /api/register/` (`username`, `password`).
2. Отправь эти данные в `POST /api/token/`. Из ответа скопируй значение `access`.
3. Нажми **Authorize** и вставь токен без префикса `Bearer`: Swagger добавит
   его в заголовок `Authorization` автоматически. Проверь через `GET /api/me/`.
4. Когда `access` истечёт, отправь `refresh` в `POST /api/token/refresh/` и
   замени токен в Swagger.

## Ресурсы

| URL | Доступ |
| --- | --- |
| `/api/categories/` | Чтение доступно всем, создание, изменение и удаление — администратору. |
| `/api/services/` | Активные услуги видны всем. Владелец видит также свои неактивные услуги и может редактировать или удалять свои услуги. Создание требует JWT. |
| `/api/orders/` | Создание требует JWT. Заказ доступен только заказчику и исполнителю услуги. |

Списки возвращают `count`, `next`, `previous` и `results`, по 10 записей на
страницу. Следующую страницу можно открыть через `?page=2` или по ссылке из `next`.

Чтобы оформить заказ, отправь `POST /api/orders/` с ID активной чужой услуги
в поле `service` и необязательным `comment`. Статус меняется запросом
`PATCH /api/orders/{id}/` с телом `{"status": "accepted"}`:

- Исполнитель: `pending → accepted → completed`.
- Заказчик: `pending → cancelled`.

Заказы сохраняются в истории. Услугу с заказами нельзя удалить, но можно
установить ей `is_active: false`, чтобы скрыть её из публичного каталога.

## Где читать код

- `service_marketplace/models.py` — модели и связи таблиц.
- `service_marketplace/serializers.py` — форматы запросов и проверка смены статусов.
- `service_marketplace/views.py` — API каталога и заказов, ограничения видимости.
- `accounts/` — регистрация, профиль и маршруты JWT.
- `lr_06_rest_api/settings.py` — настройки DRF, PostgreSQL, CORS и Swagger.
