FROM python:3.11-alpine AS base

RUN apk add --no-cache \
    libcurl openssl libffi libstdc++ \
    curl-dev openssl-dev

FROM base AS builder
RUN apk add --no-cache build-base python3-dev
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
COPY . .

FROM base
LABEL org.opencontainers.image.source=https://github.com/eruditus-ginkgo/qd
WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app /app
ENV PATH="/app/.venv/bin:$PATH"
ENV PORT=80
ENV TZ=CST-8
EXPOSE $PORT/tcp
VOLUME ["/app/config"]
CMD ["python", "run.py"]
