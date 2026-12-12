FROM python:3.14-slim
ENV PYTHONUNBUFFERED=1
LABEL authors="pascalau"

ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.12.19 /uv /uvx /bin/

COPY uv.lock .
COPY pyproject.toml .

# Install only third-party dependencies (cached layer, no dev group)
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-dev --no-install-project

COPY src ./src

EXPOSE 8000

CMD ["uvicorn", "ecommerce_app.app:app", "--app-dir", "src", "--host", "0.0.0.0", "--port", "8000"]







