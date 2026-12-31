# syntax=docker/dockerfile:1.7
FROM python:3.12.10-slim-bookworm

ARG SOURCE_DATE_EPOCH=0
ARG VERSION=1.0.0
ARG VCS_REF=unknown

LABEL org.opencontainers.image.title="walmerklx-model-gateway" \
      org.opencontainers.image.description="Walmerklx Model Gateway, DLP & Prompt Guardrails" \
      org.opencontainers.image.source="https://github.com/TheOrionGD/Walmerklx" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${VCS_REF}"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONHASHSEED=0 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH}" \
    WALMERKLX_ENV=production \
    PORT=8105

WORKDIR /app

COPY requirements-services.lock /app/requirements-services.lock
RUN groupadd -r walmerklx && useradd -r -g walmerklx walmerklx \
    && pip install --no-cache-dir --only-binary=:all: -r /app/requirements-services.lock || pip install --no-cache-dir -r /app/requirements-services.lock

COPY --chown=walmerklx:walmerklx walmerklx-policy/policies /app/walmerklx-policy/policies
COPY --chown=walmerklx:walmerklx walmerklx_platform/common /app/walmerklx_platform/common
COPY --chown=walmerklx:walmerklx walmerklx-model-gateway /app/walmerklx-model-gateway

USER walmerklx
EXPOSE 8105

HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8105/health', timeout=2)" || exit 1

CMD ["python", "/app/walmerklx-model-gateway/main.py"]
