# SpecLab

FastAPI + SQLAlchemy scaffold for offline API design and documentation workflows.

## Run locally

```bash
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Test

```bash
pytest
```

## Environment

- `DATABASE_URL`: SQLAlchemy connection string, defaults to a local SQLite file.
- `DATA_DIR`: directory for generated artifacts and the local database file.
- `SESSION_HEADER`: header name used for session tokens, defaults to `X-Session-Token`.
