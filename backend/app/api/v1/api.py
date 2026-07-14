"""
Aggregates all v1 routers into a single APIRouter mounted by main.py.
As phases progress, add: auth, users, movies, search, recommendations, watchlist.
"""
from fastapi import APIRouter

from app.api.v1.routers import health

api_router = APIRouter()
api_router.include_router(health.router)

# Phase 2+  api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
# Phase 4+  api_router.include_router(movies.router, prefix="/movies", tags=["Movies"])
# Phase 4+  api_router.include_router(search.router, prefix="/search", tags=["Search"])
# Phase 5+  api_router.include_router(recommendations.router, prefix="/recommendations", tags=["Recommendations"])
# Phase 7+  api_router.include_router(watchlist.router, prefix="/watchlist", tags=["Watchlist"])
