# Auth System (test task)

Кастомная система аутентификации и авторизации (RBAC) на Django + DRF + Postgres.  
Встроенный django-auth для пользователей не используется: модель User своя, пароль — bcrypt,  
идентификация — через JWT + кастомный middleware.

## Стек
- Python 3.11
- Django 5.x
- DRF
- Postgres
- bcrypt
- PyJWT

## Как запустить

1. Создать и активировать venv, установить зависимости
```bash
pip install -r requirements.txt
```

2. Создать `.env` в корне рядом с `manage.py`
```env
DEBUG=1
SECRET_KEY=dev-secret-key-change-me

DB_NAME=auth_db
DB_USER=auth_user
DB_PASSWORD=auth_pass
DB_HOST=127.0.0.1
DB_PORT=5432

JWT_SECRET=dev-jwt-secret-change-me
JWT_ALG=HS256
JWT_EXP_MINUTES=30
```

3. Создать базу и пользователя Postgres
```sql
CREATE DATABASE auth_db;
CREATE USER auth_user WITH PASSWORD 'auth_pass';
GRANT ALL PRIVILEGES ON DATABASE auth_db TO auth_user;
ALTER DATABASE auth_db OWNER TO auth_user;
```

4. Применить миграции
```bash
python manage.py migrate
```

5. Засеять RBAC тестовыми данными
```bash
python manage.py seed_rbac
```

6. Запустить сервер
```bash
python manage.py runserver
```

## Схема БД (RBAC)

### users_user
Собственная таблица пользователей: ФИО, email, password_hash (bcrypt), is_active (soft delete).

### rbac_role
Справочник ролей (admin/manager/user).

### rbac_businesselement
Справочник ресурсов/модулей приложения, на которые настраиваются права.  
Примеры: users, products, orders, shops, access_rules.

### rbac_accessrule
Права конкретной роли на конкретный ресурс. Флаги:
- can_read / can_read_all
- can_create
- can_update / can_update_all
- can_delete / can_delete_all

Логика:
- *_all = действие над любыми объектами ресурса
- без *_all = действие только над объектами, где owner_id == user.id

### rbac_userrole
Связь пользователей с ролями (many-to-many).

## Аутентификация

### Регистрация
`POST /api/register/`
- принимает first_name, last_name, middle_name, email, password, password2
- валидирует пароли и уникальность email
- сохраняет bcrypt-хэш в password_hash
- назначает дефолтную роль `user`

### Логин
`POST /api/login/`
- принимает email + password
- проверяет bcrypt-хэш
- отдаёт JWT access token

JWT payload:
- sub = user_id (строкой)
- iat / exp

### Middleware
`JWTAuthMiddleware`
- читает `Authorization: Bearer <token>`
- валидирует JWT
- кладёт пользователя в `request.user`

### Профиль и удаление (User module)

- `GET /api/me/` — вернуть профиль текущего пользователя (нужен JWT).
- `PATCH /api/me/` — частично обновить профиль (ФИО, email).
- `DELETE /api/me/` — мягкое удаление: ставит `is_active=false`, после чего логин невозможен.
- `POST /api/logout/` — демонстрационный логаут для JWT (клиент должен удалить токен).

Примеры:
```bash
curl -H "Authorization: Bearer <token>" http://127.0.0.1:8000/api/me/

curl -X PATCH http://127.0.0.1:8000/api/me/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d "{\"first_name\":\"NewName\"}"

curl -X DELETE http://127.0.0.1:8000/api/me/ \
  -H "Authorization: Bearer <token>"


Чтобы DRF не перетирал пользователя, используется адаптер:  
`MiddlewareJWTAuthentication`, который подхватывает user из middleware  
и выставляет его в DRF `request.user`.

## Авторизация (RBAC)

Проверка через сервис `has_access(user, element_code, action, owner_id=None)`:
- если user None → False
- собираются роли пользователя
- ищутся правила AccessRule по ролям и ресурсу
- если хоть одна роль даёт нужное право → True

Ошибки:
- 401 если пользователь не определён
- 403 если пользователь определён, но прав нет

## Mock бизнес-эндпоинты

### Products
`GET /api/products/`
- 401 без токена
- 403 без права read
- 200 со списком товаров при доступе

### Orders
`GET /api/orders/`  
Демонстрация "свои vs все":
- user видит только свои
- manager/admin видят все (read_all)

## Админское API RBAC

Доступно только пользователю с ролью `admin`.

- `GET /api/rbac/rules/` — список всех правил
- `PATCH /api/rbac/rules/<id>/` — обновление булевых флагов

Пример PATCH:
```bash
curl -X PATCH http://127.0.0.1:8000/api/rbac/rules/10/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d "{\"can_read_all\": false}"
```
