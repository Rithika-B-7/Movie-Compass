from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.movie_repository import MovieRepository
from app.ml.recommender_cache import get_content_recommender
from app.schemas.movie import MovieSummary
from app.schemas.recommendation import RecommendationResponse, RecommendationReason


class RecommendationService:
    def __init__(self, db: Session):
        self.db = db
        self.movies = MovieRepository(db)

    def for_user(self, user: User, limit: int = 20) -> RecommendationResponse:
        has_profile = bool(
            user.favorite_genres or user.favorite_actors or user.favorite_directors
        )

        if not has_profile:
            return self._cold_start(limit)

        return self._content_based(user, limit)

    def _content_based(self, user: User, limit: int) -> RecommendationResponse:
        profile_parts = (
            list(user.favorite_genres) * 3
            + list(user.favorite_actors)
            + list(user.favorite_directors)
        )
        profile_text = " ".join(profile_parts)

        recommender = get_content_recommender(self.db)
        ranked = recommender.recommend_for_profile(profile_text, top_n=limit)

        if not ranked:
            return self._cold_start(limit)

        ids_in_order = [mid for mid, _ in ranked]
        movies_by_id = {m.id: m for m in self.movies.get_by_ids(ids_in_order)}
        results = [
            MovieSummary.model_validate(movies_by_id[mid])
            for mid in ids_in_order
            if mid in movies_by_id
        ]

        return RecommendationResponse(
            reason=RecommendationReason.CONTENT_BASED,
            message="Based on your favorite genres, actors, and directors.",
            results=results,
        )

    def _cold_start(self, limit: int) -> RecommendationResponse:
        trending = self.movies.list_trending(limit)
        top_rated = self.movies.list_top_rated(limit)
        latest = self.movies.list_latest(limit)

        seen: set[int] = set()
        blended = []
        for group in (trending, top_rated, latest):
            for movie in group:
                if movie.id not in seen:
                    seen.add(movie.id)
                    blended.append(movie)

        return RecommendationResponse(
            reason=RecommendationReason.COLD_START,
            message="Popular and trending picks to get you started — rate a "
                    "few movies or set your favorite genres for personalized picks.",
            results=[MovieSummary.model_validate(m) for m in blended[:limit]],
        )
