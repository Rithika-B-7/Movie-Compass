"""
Aggregates all v1 routers into a single APIRouter mounted by main.py.
As phases progress, add: auth, users, movies, search, recommendations, watchlist.
"""
from fastapi import APIRouter

from app.api.v1.routers import health, auth, users, movies, recommendations, ratings, watchlist, assistant

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(movies.router, prefix="/movies", tags=["Movies"])
api_router.include_router(ratings.router, prefix="/movies", tags=["Ratings"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["Recommendations"])
api_router.include_router(watchlist.router, prefix="/watchlist", tags=["Watchlist"])
api_router.include_router(assistant.router, prefix="/assistant", tags=["Assistant"])

# Phase 7+  api_router.include_router(watchlist.router, prefix="/watchlist", tags=["Watchlist"])
