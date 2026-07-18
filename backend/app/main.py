"""
Movie Compass API — application entrypoint.

Run backend-only locally with:
    uvicorn app.main:app --reload

For a combined single-service deployment (this API + the built React
frontend served from the same process), copy the frontend's production
build into backend/static/ before starting — see the root Dockerfile,
which does this automatically. When backend/static/ isn't present (e.g.
local backend-only development), the app behaves as a pure JSON API and
"/" returns a small status message instead of the app shell.
"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.api.v1.api import api_router

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered movie recommendation platform — Guiding You to the Right Movies.",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers are included first so they always win route-matching over the
# catch-all frontend handler registered below — a request to /api/v1/movies
# hits the real endpoint, never the SPA fallback, regardless of registration
# order quirks, because Starlette matches routes in registration order and
# this router is registered before the catch-all.
app.include_router(api_router, prefix=settings.API_V1_PREFIX)

FRONTEND_DIST = Path(__file__).resolve().parent.parent / "static"

if FRONTEND_DIST.is_dir():
    # Vite's hashed, immutable build assets (app-*.js, app-*.css, images
    # pulled in via import) — served directly with far-future cache headers
    # by StaticFiles rather than through the catch-all below.
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="frontend-assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_frontend(full_path: str):
        """
        Serves the React app for any path that isn't an API route or a
        known static asset. This is what makes client-side routing work:
        a hard refresh on /discover or /movies/5 has no server-side route
        for that path, so it falls back to index.html and React Router
        takes over from there — the standard SPA-on-a-backend pattern.
        """
        candidate = FRONTEND_DIST / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")

else:

    @app.get("/", tags=["Root"])
    def root():
        return {
            "message": "Welcome to the Movie Compass API",
            "docs": "/api/docs",
            "note": "No frontend build found at backend/static — running as API-only.",
        }
