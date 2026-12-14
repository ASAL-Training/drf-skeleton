# Django DRF Skeleton

A starting template for Django REST Framework projects. It contains only what every API
needs: split settings, environment variables, a custom user model, token auth, API docs,
one error format, rate limits, CORS, logging and tests.

An example app built on top of it lives on its own branch:

| Branch | Example |
|---|---|
| `feature/auth-app` | Auth (register, login, logout, me, profile, change password) and announcements |

## Project structure

```
django-drf-skeleton/
├── config/                 # project configuration
│   ├── settings/
│   │   ├── base.py         # settings shared by every environment
│   │   ├── dev.py          # local development (DEBUG on, browsable API, no rate limits)
│   │   └── prod.py         # production (DEBUG off, HTTPS, JSON only, docs for staff)
│   ├── urls.py             # API routes under /api/v1/, docs under /api/docs/
│   ├── wsgi.py
│   └── asgi.py
├── apps/                   # every Django app goes here
│   ├── core/               # shared code: TimeStampedModel, health check, error handler
│   ├── users/              # custom User model + auth endpoints and profile
│   └── announcements/      # example feature: list and post announcements
├── requirements/
│   ├── base.txt            # needed everywhere
│   ├── dev.txt             # + ruff, pytest
│   └── prod.txt            # + gunicorn, postgres driver
├── .env.example            # template for your local .env
├── pyproject.toml          # ruff + pytest config
└── manage.py               # uses config.settings.dev by default
```

## Getting started

```bash
git clone <this repo> my-new-project
cd my-new-project
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements/dev.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
python manage.py migrate
python manage.py runserver
```

Check it works:

- http://127.0.0.1:8000/api/v1/health/ returns `{"status": "ok"}`
- http://127.0.0.1:8000/api/docs/ shows the Swagger UI

## API docs

Generated from the code by [drf-spectacular](https://drf-spectacular.readthedocs.io/):

| URL | What |
|---|---|
| `/api/docs/` | Swagger UI: try every endpoint in the browser |
| `/api/redoc/` | ReDoc: readable reference |
| `/api/schema/` | Raw OpenAPI 3 schema (import into Postman) |

To call protected endpoints from Swagger UI, click **Authorize** and enter
`Token <your token>`. In production the docs are visible to staff users only.

A test fails if a view is missing what the docs need, so keep `pytest` green.

## Error format

Every error, from validation to a crash, has the same shape
(see `apps/core/exceptions.py`):

```json
{
  "error": {
    "code": "validation_error",
    "message": "Invalid input.",
    "details": {"email": ["This field is required."]}
  }
}
```

| Status | `code` |
|---|---|
| 400 | `validation_error` (field errors in `details`) |
| 401 | `not_authenticated` / `authentication_failed` |
| 403 | `permission_denied` |
| 404 | `not_found` |
| 429 | `throttled` |
| 500 | `server_error` (the traceback is logged, never sent) |

## Endpoints included

| Method | URL | Auth | Description |
|---|---|---|---|
| GET | `/api/v1/health/` | Public | `{"status": "ok"}`, or 503 if the database is down |

### Example app on this branch: auth (`apps/users`)

| Method | URL | Auth | Description |
|---|---|---|---|
| POST | `/api/v1/auth/register/` | Public | Create an account (`username`, `email`, `password`) |
| POST | `/api/v1/auth/login/` | Public | Returns `{"token": "..."}` |
| POST | `/api/v1/auth/logout/` | Token | Deletes the token |
| POST | `/api/v1/auth/change-password/` | Token | `old_password`, `new_password`; returns a new token |
| GET | `/api/v1/auth/me/` | Token | The logged-in user |
| GET, PATCH | `/api/v1/auth/profile/` | Token | `bio`, `avatar_url` |

Send the token as a header: `Authorization: Token <token>`

### Example app on this branch: announcements (`apps/announcements`)

| Method | URL | Auth | Description |
|---|---|---|---|
| GET | `/api/v1/announcements/` | Token | List announcements, newest first (paginated) |
| POST | `/api/v1/announcements/` | Token | Create one (`title`, `content`); author is the logged-in user |

## Everyday commands

```bash
pytest                  # run tests
ruff check .            # lint
ruff format .           # format code
```

## Adding a new app

1. `mkdir apps/<name>` then `python manage.py startapp <name> apps/<name>`
2. In `apps/<name>/apps.py`, set `name = "apps.<name>"`
3. Add `"apps.<name>"` to `LOCAL_APPS` in `config/settings/base.py`
4. Add its URLs to `api_v1` in `config/urls.py`
5. Inherit models from `apps.core.models.TimeStampedModel` to get `created_at` / `updated_at`
6. Put tests in `apps/<name>/tests/`

## Settings and environments

- `manage.py` uses `config.settings.dev`; `wsgi.py` / `asgi.py` use `config.settings.prod`.
- Override with the `DJANGO_SETTINGS_MODULE` environment variable.
- Secrets and per-machine values come from `.env` (see `.env.example`), which is never
  committed.

## Defaults worth knowing

- Every endpoint requires a token unless the view sets `permission_classes = [AllowAny]`.
- List endpoints are paginated, 10 items per page (`?page=2`).
- Anonymous users: 100 requests/hour, logged-in users: 1000/hour (`.env`, off in dev).
- `AUTH_USER_MODEL = "users.User"`: always refer to users with `get_user_model()` or
  `settings.AUTH_USER_MODEL`, never `django.contrib.auth.models.User`.
