# syntax=docker/dockerfile:1.7
FROM python:3.12.14-slim-bookworm AS build
WORKDIR /app
COPY pyproject.toml uv.lock ./
# Optional public CA mount supports managed proxies without embedding session trust.
RUN --mount=type=secret,id=proxy_ca \
    if [ -f /run/secrets/proxy_ca ]; then export PIP_CERT=/run/secrets/proxy_ca SSL_CERT_FILE=/run/secrets/proxy_ca; fi; \
    pip install --no-cache-dir uv==0.7.8 && uv sync --frozen --no-dev
FROM python:3.12.14-slim-bookworm AS runtime
RUN useradd --create-home --uid 10001 app
WORKDIR /app
COPY --from=build --chown=app:app /app/.venv /app/.venv
COPY --chown=app:app packages packages
COPY --chown=app:app services services
COPY --chown=app:app content content
COPY --chown=app:app scripts/ops/certificates/rds-global-bundle.pem /app/certificates/rds-global-bundle.pem
ENV PGSSLROOTCERT="/app/certificates/rds-global-bundle.pem"
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 APP_ENV=production AUTH_MODE=oidc
USER 10001
EXPOSE 8000
CMD ["uvicorn", "services.api.app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
