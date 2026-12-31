# syntax=docker/dockerfile:1.7
# walmerklx-console — Static operator console UI ONLY (NOT a security boundary)
FROM node:22.14.0-alpine3.21 AS builder

ARG SOURCE_DATE_EPOCH=0
ENV SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH}" \
    NODE_ENV=production

WORKDIR /build
COPY walmerklx-console/package.json walmerklx-console/package-lock.json ./
RUN npm ci --include=dev --ignore-scripts
COPY walmerklx-console/ ./
RUN npm run build:renderer

FROM nginxinc/nginx-unprivileged:1.27.4-alpine3.21@sha256:62a904036bfc0e4a4f2b556e34cbf17bc136b47fde8cdb4628762725f48c5782 AS runtime

ARG VERSION=1.0.0
ARG VCS_REF=unknown

LABEL org.opencontainers.image.title="walmerklx-console" \
      org.opencontainers.image.description="Walmerklx Static Operator Console UI" \
      org.opencontainers.image.source="https://github.com/TheOrionGD/Walmerklx" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${VCS_REF}"

COPY walmerklx-console/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /build/dist /usr/share/nginx/html
USER 101:101
EXPOSE 8109
HEALTHCHECK --interval=15s --timeout=3s --retries=3 \
  CMD wget -qO- http://127.0.0.1:8109/health || exit 1
