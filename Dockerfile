FROM node:22.23.1-bookworm-slim AS web
WORKDIR /src
COPY package.json package-lock.json ./
COPY apps/web/package.json apps/web/package.json
RUN npm ci --no-audit --no-fund
COPY apps/web apps/web
RUN npm run check && npm run build

FROM ghcr.io/astral-sh/uv:0.12.1 AS uv
FROM python:3.12.14-slim-bookworm AS runtime
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PYTHON_DOWNLOADS=never \
    CUT_IN_WEB_ROOT=/app/web
COPY services/control/pyproject.toml services/control/uv.lock ./
COPY --from=uv /uv /usr/local/bin/uv
RUN uv sync --locked --no-dev --no-install-project
COPY services/control/cut_in_control cut_in_control
COPY --from=web /src/apps/web/dist web
USER 10001:10001
EXPOSE 8080
CMD ["/app/.venv/bin/uvicorn", "cut_in_control.main:runtime_app", "--factory", "--host", "0.0.0.0", "--port", "8080"]
