# BACHU API image. Build context = repo root.
FROM python:3.11-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Copy the API project and install it (asyncpg ships wheels — no build toolchain needed).
COPY apps/api/ ./
RUN pip install --upgrade pip && pip install .

EXPOSE 8000

# Apply migrations then serve. In prod, run migrations as a separate step instead.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
