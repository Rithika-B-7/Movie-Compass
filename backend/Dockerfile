FROM python:3.12-slim

WORKDIR /app

# System deps for building wheels (scikit-learn/numpy/pandas)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Baked-in default JWT secret is intentionally absent — the container
# fails fast if JWT_SECRET isn't provided at runtime (see docker-compose.yml
# or your platform's secret/env injection).
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

# Run migrations, then start the API. For a first-run production deploy,
# seed the catalog separately: `docker compose exec backend python -m scripts.seed_movies`
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
