admin credits:
    username: root
    email: admin@example.com
    password: D2f#09ad3

test user(executor):
    username: test_user
    password: test0q398hg

test client:
    username: test_client
    password: test0q398hg

---

## Для тестирования, без записи в основную БД

Создание изолированного compose-проекта:
```bash
WEB_PORT=8001 docker compose -p marketplace-test up --build -d
```

Добавление админа:
```bash
docker compose -p marketplace-test exec web python manage.py createsuperuser
```


Удаление этого compose-проекта и связаных с ним томов:
```bash
docker compose -p marketplace-test down -v
```

test admin credits (they're the same):
    username: root
    email: admin@example.com
    password: D2f#09ad3

