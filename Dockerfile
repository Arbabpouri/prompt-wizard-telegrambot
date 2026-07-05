# Install uv
FROM python:3.13-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Change the working directory to the `app` directory
WORKDIR /app

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV UV_SYSTEM_PYTHON=0

# Install dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-editable

# Copy the project into the intermediate image
COPY . .
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-editable

ENV I18N_PATH=/app/locales
RUN uv run i18n_compile

FROM python:3.13-slim

RUN groupadd -r app && useradd -r -g app -m -d /home/app app

WORKDIR /app

ENV SESSION_PATH=/sessions/
RUN mkdir -p /sessions && chown -R app:app /sessions

COPY --from=builder --chown=app:app /app /app/

ENV I18N_PATH=/app/locales
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app"

EXPOSE 8000
USER app

CMD ["bot"]
