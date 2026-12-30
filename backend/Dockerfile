FROM python:3.12-slim AS base
WORKDIR /app
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
ENV PATH="/app/.venv/bin:$PATH"
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --python /usr/local/bin/python
COPY alembic.ini .
COPY migrations migrations
COPY dataguard dataguard

FROM base AS test
RUN uv sync --locked --python /usr/local/bin/python
COPY tests tests

FROM base AS runtime
