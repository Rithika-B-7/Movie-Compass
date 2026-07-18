# =========================================================
# Movie Compass — combined single-service image
#
# Builds the React frontend, then bakes the static output into the FastAPI
# backend image so ONE process (uvicorn) serves both the API and the app
# shell. This is what you want for simple single-URL hosting (Render,
# Railway, Fly.io, a single VM). If you'd rather scale the frontend and
# backend independently, use backend/Dockerfile + frontend/Dockerfile
# with docker-compose.split.yml instead — both remain fully supported.
# =========================================================

# --- Stage 1: build the frontend ---
FROM node:20-slim AS frontend-build

WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ .
# Same-origin deployment: the frontend calls the API via a relative path,
# so no absolute URL (and therefore no CORS) needs to be configured.
ENV VITE_API_BASE_URL=/api/v1
RUN npm run build

# --- Stage 2: backend + baked-in frontend ---
FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .
# This is the piece that makes it "one application": the built frontend
# lands at backend/static, and app/main.py serves it automatically when
# that directory is present (see app/main.py for the fallback routing).
COPY --from=frontend-build /frontend/dist ./static

ENV PYTHONUNBUFFERED=1
EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
