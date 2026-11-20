# syntax=docker/dockerfile:1

FROM ghcr.io/astral-sh/uv:0.8.13 AS uv

FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

# Install locked runtime dependencies without adding uv to the final image.
COPY --from=uv /uv /uvx /bin/
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY app ./app
COPY migrations ./migrations
COPY alembic.ini ./alembic.ini

ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000

# Run as an unprivileged user. Use exec-form CMD so signals reach Uvicorn.
RUN useradd --create-home --uid 10001 appuser && chown -R appuser:appuser /app
USER 10001:10001

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
