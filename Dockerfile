# syntax=docker/dockerfile:1.7
# Production image: builds the Ionic web app, then serves it + the API with gunicorn.

# ---- 1. Web app ------------------------------------------------------------
FROM node:22-alpine AS web
WORKDIR /web
COPY bean-plant-diseases/package.json bean-plant-diseases/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY bean-plant-diseases/ ./
# Same-origin API: leave VITE_API_BASE_URL empty.
RUN npx tsc && npx vite build --outDir /web/dist

# ---- 2. API ----------------------------------------------------------------
FROM python:3.12-slim AS api
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    TF_CPP_MIN_LOG_LEVEL=2 \
    FRONTEND_DIST_DIR=/app/dist \
    MEDIA_ROOT=/data/media \
    DATABASE_URL=sqlite:////data/db.sqlite3

WORKDIR /app
COPY Backend/requirements.txt ./
RUN pip install -r requirements.txt

COPY Backend/ ./
COPY --from=web /web/dist ./dist
RUN rm -rf venv uploads staticfiles db.sqlite3 .env \
    && DJANGO_DEBUG=0 DJANGO_SECRET_KEY=build-only ML_BACKEND=fake python manage.py collectstatic --noinput \
    && useradd --system --uid 10001 app \
    && mkdir -p /data/media && chown -R app /data

USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/health/').status==200 else 1)"

# Each gunicorn worker loads the model once (~6 MB weights, ~300 MB RAM with TF).
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py seed_diseases && gunicorn Backend.wsgi:application --bind 0.0.0.0:8000 --workers ${WEB_CONCURRENCY:-2} --timeout 120 --access-logfile -"]
