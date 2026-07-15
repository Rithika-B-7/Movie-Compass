# 🎬 Movie Compass

**Guiding You to the Right Movies**

Movie Compass is an AI-powered movie recommendation platform that blends
content-based filtering, collaborative filtering, and popularity signals to
help people find movies worth their time. It's built on IMDb's public
datasets for catalog data and TMDb's API for rich media (posters, trailers,
backdrops).

> **Status:** Phase 1 of 9 — Project architecture, setup, and UI foundation.
> See [Roadmap](#roadmap) below for what's built and what's next.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Folder Structure](#folder-structure)
- [Getting Started](#getting-started)
  - [Backend Setup](#backend-setup)
  - [Frontend Setup](#frontend-setup)
- [Environment Variables](#environment-variables)
- [IMDb Dataset Setup](#imdb-dataset-setup)
- [TMDb API Setup](#tmdb-api-setup)
- [Roadmap](#roadmap)
- [Deployment Guide](#deployment-guide)
- [Screenshots](#screenshots)
- [License](#license)

---

## Features

Planned across the full build (see [Roadmap](#roadmap) for phase-by-phase status):

- JWT authentication (register, login, profile with favorite genres/actors/directors)
- Hybrid recommendation engine — content-based (TF-IDF + cosine similarity),
  collaborative filtering (user- and item-based, cosine similarity over the
  ratings matrix), and popularity, blended with configurable weights
  (default 40/40/20 via `REC_WEIGHT_*`), min-max normalized per component
  so no single signal dominates purely from scale
- Cold-start handling for new users via trending/popular/top-rated fallbacks
- Smart search across movies, actors, directors, genres, language, rating, and year
- Rich movie detail pages (cast, crew, trailers, similar movies, AI recommendations)
- User dashboard: watchlist, ratings, recently viewed, recommendation history
- Lightweight rule-based "AI Assistant" — parses natural-language queries
  (genre, mood, runtime, rating, recency, "similar to X") into structured
  filters and runs them through the real search/recommendation engine; no
  external LLM call, fully explainable, works offline
- Dark mode by default, full light mode support, glassmorphism UI, and
  Framer Motion micro-interactions throughout

## Tech Stack

**Frontend:** React, Vite, Tailwind CSS v4, React Router, Axios, Framer Motion, lucide-react
**Backend:** FastAPI, SQLAlchemy, Alembic, JWT auth (python-jose + passlib)
**Machine Learning:** Pandas, NumPy, scikit-learn (TF-IDF, cosine similarity)
**Database:** SQLite for development → PostgreSQL for production (swap `DATABASE_URL`, no code changes)
**Data:** IMDb Non-Commercial Datasets + TMDb API

## Folder Structure

```
movie-compass/
├── backend/
│   ├── app/
│   │   ├── api/v1/routers/      # Route handlers (health, auth, movies, ...)
│   │   ├── core/                # Settings, security (JWT/password hashing)
│   │   ├── db/                  # SQLAlchemy engine/session
│   │   ├── models/               # ORM models
│   │   ├── schemas/               # Pydantic request/response schemas
│   │   ├── services/            # Business logic layer
│   │   ├── repositories/        # Data-access layer (repository pattern)
│   │   ├── ml/                  # Recommendation engine (content/collab/hybrid)
│   │   ├── utils/
│   │   ├── data/imdb/            # Downloaded IMDb datasets (gitignored)
│   │   └── main.py               # FastAPI app entrypoint
│   ├── scripts/                  # IMDb download/import pipeline + seed_movies.py (dev data)
│   ├── alembic/                   # DB migrations
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/           # Navbar, Footer, RootLayout
│   │   │   ├── ui/                # Logo, ThemeToggle, MovieCard, Skeleton
│   │   │   ├── home/              # Hero
│   │   │   └── movie/            # MovieRow
│   │   ├── context/              # ThemeContext, AuthContext
│   │   ├── pages/                 # Home, Login, Register, ComingSoonPage, NotFound
│   │   ├── routes/                # React Router config
│   │   ├── services/             # Axios client
│   │   └── lib/                   # Mock data (until real data is wired in)
│   └── .env.example
└── docs/
```

## Getting Started

### Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Generate a real JWT secret and paste it into .env:
python -c "import secrets; print(secrets.token_urlsafe(64))"
# Add your TMDb credentials into .env (see below)

uvicorn app.main:app --reload
```

The API is now running at `http://localhost:8000`. Interactive docs at
`http://localhost:8000/api/docs`. Health check at `/api/v1/health`.

### Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

The app is now running at `http://localhost:5173`.

## Environment Variables

**Backend (`backend/.env`)** — see `backend/.env.example` for the full list,
including `JWT_SECRET`, `DATABASE_URL`, `TMDB_API_KEY`,
`TMDB_READ_ACCESS_TOKEN`, and recommendation-engine blend weights.

**Frontend (`frontend/.env.local`)** — just `VITE_API_BASE_URL`, pointing at
the backend API.

**Never commit a real `.env` file.** Both are gitignored; only `.env.example`
files with placeholders are tracked.

## IMDb Dataset Setup

Phase 5+ introduces a script (`backend/scripts/`) that automatically:

1. Downloads the required datasets from `datasets.imdbws.com`:
   `title.basics`, `title.ratings`, `title.principals`, `title.crew`,
   `title.akas`, `name.basics` (optional: `title.episode`)
2. Extracts and cleans the `.tsv.gz` files
3. Imports them into the configured database
4. Maps IMDb `tconst` IDs to TMDb IDs where possible

No manual code changes are needed to swap from sample/mock data to the full
IMDb import — only running the script.

## TMDb API Setup

1. Create an account at [themoviedb.org](https://www.themoviedb.org/) and
   request an API key from **Settings → API**.
2. Copy your **API Key** and **API Read Access Token** into `backend/.env`.
3. TMDb is used to enrich IMDb records with posters, backdrops, trailers,
   taglines, and trending/popular/upcoming lists.

## API Overview (implemented so far)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health` | Liveness check |
| POST | `/api/v1/auth/register` | Create account, returns token pair |
| POST | `/api/v1/auth/login` | Authenticate, returns token pair |
| POST | `/api/v1/auth/refresh` | Exchange a refresh token for a new pair |
| GET | `/api/v1/auth/me` | Current authenticated user |
| GET | `/api/v1/users/me` | Current user's profile |
| PATCH | `/api/v1/users/me` | Update profile (name, avatar, favorite genres/actors/directors) |
| GET | `/api/v1/movies` | Search movies — `q`, `genre`, `actor`, `director`, `language`, `min_rating`, `year`, `page`, `page_size` |
| GET | `/api/v1/movies/trending` | Trending movies (by popularity) |
| GET | `/api/v1/movies/top-rated` | Top rated movies (by vote average) |
| GET | `/api/v1/movies/{id}` | Full movie detail — genres, cast, director, similar movies (TF-IDF) |
| GET | `/api/v1/recommendations/for-you` | Personalized recommendations — hybrid blend of content-based, collaborative, and popularity (weights configurable via `REC_WEIGHT_*`), cold-start fallback for new users |
| PUT | `/api/v1/movies/{id}/rating` | Rate a movie (1–5), upserts |
| DELETE | `/api/v1/movies/{id}/rating` | Remove your rating |
| GET | `/api/v1/watchlist` | List your saved movies |
| PUT | `/api/v1/watchlist/{movie_id}` | Add a movie to your watchlist |
| DELETE | `/api/v1/watchlist/{movie_id}` | Remove a movie from your watchlist |
| GET | `/api/v1/users/me/dashboard` | Aggregated stats — watchlist/ratings counts, genre insights, recent activity |
| GET | `/api/v1/users/me/ratings` | All of your ratings with movie details |
| POST | `/api/v1/assistant/ask` | Natural-language movie assistant — parses genre/mood/runtime/rating/"similar to X" into filters, no external LLM |

Full interactive docs (Swagger UI) are available at `/api/docs` while the
backend is running.

### Seeding a local movie catalog

Phase 4's search and detail endpoints need data to query. Until the Phase 5+
IMDb/TMDb import pipeline is built, a small fictional catalog (12 movies,
9 genres, 12 people) can be seeded for local development and testing:

```bash
cd backend
source .venv/bin/activate
alembic upgrade head
python -m scripts.seed_movies
```

This data is intentionally fictional (invented titles/cast) so there's no
dependency on live network access to seed a working local environment. The
schema is shaped to match what the real IMDb dataset + TMDb enrichment will
populate, so no code changes are needed when that pipeline replaces it.

## Roadmap

| Phase | Description | Status |
|---|---|---|
| 1 | Project architecture, setup, UI foundation | ✅ Done |
| 2 | Authentication & database | ✅ Done |
| 3 | Homepage & navigation | ✅ Done |
| 4 | Search & movie details | ✅ Done |
| 5 | Recommendation engine (content-based) | ✅ Done |
| 6 | Collaborative filtering & hybrid recommendations | ✅ Done |
| 7 | User dashboard, ratings, watchlist | ✅ Done |
| 8 | AI movie assistant | ✅ Done |
| 9 | Performance, testing, deployment, docs | 🔜 Next |

## Deployment Guide

*To be completed in Phase 9.* Planned target: containerized backend (Docker),
static frontend build served via a CDN/edge host (e.g. Vercel/Netlify), and a
managed PostgreSQL instance for production.

## Screenshots

*Add screenshots here as each phase's UI is finalized.*

`docs/screenshots/home-dark.png`
`docs/screenshots/home-light.png`
`docs/screenshots/movie-detail.png`

## License

MIT — see `LICENSE`.
