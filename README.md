# Django DRF Skeleton

A starting point for Django REST Framework projects. Clone it, rename it, and start adding apps instead of setting up the same things every time.

## What's included

- Settings split into `base`, `dev` and `prod`, with secrets read from `.env`
- Custom user model and token authentication
- API docs with Swagger and ReDoc
- One JSON format for all errors
- CORS, rate limiting, logging and a health check endpoint
- File storage service that works with a local folder or any S3-compatible provider
- Tests with pytest and linting with ruff

The `main` branch is the clean skeleton. The `feature/auth-app` branch shows it in use, with register/login, user profiles with avatar upload, and an announcements app.

## Getting started

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux

pip install -r requirements/dev.txt
cp .env.example .env            # then edit .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000/api/docs/

## Project layout

```
.
├── config/
│   ├── settings/
│   │   ├── base.py          shared settings
│   │   ├── dev.py           local development
│   │   └── prod.py          production
│   └── urls.py              main URLs and API docs
├── apps/
│   ├── core/                health check, error handler, base model
│   └── users/               custom user model
├── services/
│   └── storage.py           file storage (local or S3-compatible)
├── common/
│   └── files.py             file helpers (name, size, type)
├── requirements/
│   ├── base.txt
│   ├── dev.txt
│   └── prod.txt
├── .env.example
├── manage.py
└── pyproject.toml           ruff and pytest config
```

## API docs

- Swagger: `/api/docs/`
- ReDoc: `/api/redoc/`
- OpenAPI schema: `/api/schema/`

To call protected endpoints, log in to get a token and send it as `Authorization: Token <token>`.

## Errors

Every error comes back in the same shape:

```json
{
  "error": {
    "code": "validation_error",
    "message": "Invalid input.",
    "details": {"email": ["This field is required."]}
  }
}
```

## File storage

Uploads go through `services/storage.py`. By default files are saved in a local `media/` folder. To use a cloud provider, set `USE_S3=True` and fill in the `AWS_*` values in `.env`. This works with Amazon S3, Cloudflare R2 and Supabase Storage.

## Running tests and lint

```bash
pytest
ruff check .
ruff format .
```

## Adding a new app

1. `python manage.py startapp <name> apps/<name>` (create the `apps/<name>` folder first)
2. Set `name = "apps.<name>"` in its `apps.py`
3. Add it to `LOCAL_APPS` in `config/settings/base.py`
4. Add its URLs to `api_v1` in `config/urls.py`
5. Write models, serializers, views and tests, then run `makemigrations` and `migrate`
