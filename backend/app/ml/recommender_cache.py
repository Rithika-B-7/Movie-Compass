"""
Fits a ContentBasedRecommender from the current catalog in the database.

Cached at module level, invalidated whenever the movie count changes. This
is a pragmatic cache for a catalog that's small and rarely written to in
this phase — Phase 9 (performance) should replace the invalidation check
with something cheaper than a COUNT(*) once the real IMDb-scale catalog is
loaded (e.g. a version counter bumped by the import pipeline).
"""
from __future__ import annotations

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.movie import Movie
from app.models.rating import Rating
from app.ml.content_based import ContentBasedRecommender, ContentCorpusEntry
from app.ml.collaborative import CollaborativeRecommender, RatingEntry

_cached_recommender: ContentBasedRecommender | None = None
_cached_row_count: int | None = None

_cached_cf_recommender: CollaborativeRecommender | None = None
_cached_cf_rating_count: int | None = None


def get_content_recommender(db: Session) -> ContentBasedRecommender:
    global _cached_recommender, _cached_row_count

    current_count = db.execute(select(func.count()).select_from(Movie)).scalar_one()

    if _cached_recommender is not None and _cached_row_count == current_count:
        return _cached_recommender

    rows = db.execute(select(Movie.id, Movie.content_soup)).all()
    entries = [ContentCorpusEntry(movie_id=r.id, text=r.content_soup or "") for r in rows]

    recommender = ContentBasedRecommender()
    if entries:
        recommender.fit(entries)

    _cached_recommender = recommender
    _cached_row_count = current_count
    return recommender


def invalidate_content_recommender_cache() -> None:
    """Call after bulk catalog writes (e.g. the Phase 5+ import pipeline)
    to force a refit on the next request."""
    global _cached_recommender, _cached_row_count
    _cached_recommender = None
    _cached_row_count = None


def get_collaborative_recommender(db: Session) -> CollaborativeRecommender:
    global _cached_cf_recommender, _cached_cf_rating_count

    current_count = db.execute(select(func.count()).select_from(Rating)).scalar_one()

    if _cached_cf_recommender is not None and _cached_cf_rating_count == current_count:
        return _cached_cf_recommender

    rows = db.execute(select(Rating.user_id, Rating.movie_id, Rating.value)).all()
    entries = [RatingEntry(user_id=r.user_id, movie_id=r.movie_id, value=r.value) for r in rows]

    recommender = CollaborativeRecommender()
    recommender.fit(entries)

    _cached_cf_recommender = recommender
    _cached_cf_rating_count = current_count
    return recommender


def invalidate_collaborative_recommender_cache() -> None:
    global _cached_cf_recommender, _cached_cf_rating_count
    _cached_cf_recommender = None
    _cached_cf_rating_count = None
