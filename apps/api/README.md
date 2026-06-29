# BACHU API

FastAPI service for BACHU (foundation phase). See [`docs/`](../../docs) for the
full architecture; this README is the quickstart.

## Run locally

```bash
cd apps/api
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env                                # fill in Supabase DATABASE_URL
alembic upgrade head                                # apply migrations
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs for the OpenAPI UI.

## Layout

```
app/
  core/        config, logging, error handling
  db/          declarative base, async session, mixins
  models/      SQLAlchemy ORM models (one file per aggregate)
  schemas/     Pydantic v2 wire contracts (camelCase)
  repositories/data access (excludes soft-deleted rows)
  services/    business logic (organization_service real; ai_service skeleton)
  api/         deps + v1 routers (health, organizations) + ws skeleton
alembic/       migrations (async env)
tests/         DB-independent smoke tests
```

## Quality

```bash
ruff check . && ruff format --check .
mypy app
pytest
```

## Intentionally NOT built yet (Prompt 3)

- AI generation (`services/ai_service.py` is a skeleton)
- Event orchestration / realtime streaming (`api/v1/ws.py` echoes only)
- pgvector embeddings & similarity search
- Auth / RLS enforcement (RLS-ready schema, not yet enforced)
