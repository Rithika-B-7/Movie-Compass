from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.user import User
from app.repositories.movie_repository import MovieRepository
from app.repositories.rating_repository import RatingRepository
from app.ml.recommender_cache import get_content_recommender, get_collaborative_recommender
from app.ml.hybrid import blend_scores
from app.schemas.movie import MovieSummary
from app.schemas.recommendation import RecommendationResponse, RecommendationReason


class RecommendationService:
    def __init__(self, db: Session):
        self.db = db
        self.movies = MovieRepository(db)
        self.ratings = RatingRepository(db)

    def for_user(self, user: User, limit: int = 20) -> RecommendationResponse:
        has_content_profile = bool(
            user.favorite_genres or user.favorite_actors or user.favorite_directors
        )

        content_recommender = get_content_recommender(self.db)
        collaborative_recommender = get_collaborative_recommender(self.db)
        has_collaborative_signal = collaborative_recommender.has_signal_for_user(user.id)

        if not has_content_profile and not has_collaborative_signal:
            return self._cold_start(limit)

        return self._hybrid(
            user, limit, content_recommender, collaborative_recommender,
            has_content_profile, has_collaborative_signal,
        )

    def _hybrid(
        self,
        user: User,
        limit: int,
        content_recommender,
        collaborative_recommender,
        has_content_profile: bool,
        has_collaborative_signal: bool,
    ) -> RecommendationResponse:
        already_rated = {r.movie_id for r in self.ratings.get_for_user(user.id)}
        candidate_ids = [mid for mid in self.movies.list_all_ids() if mid not in already_rated]

        if not candidate_ids:
            return self._cold_start(limit)

        # --- Content-based component ---
        if has_content_profile:
            profile_parts = (
                list(user.favorite_genres) * 3
                + list(user.favorite_actors)
                + list(user.favorite_directors)
            )
            full_content_scores = content_recommender.score_profile(" ".join(profile_parts))
            content_scores = {mid: full_content_scores.get(mid, 0.0) for mid in candidate_ids}
        else:
            content_scores = {mid: 0.0 for mid in candidate_ids}

        # --- Collaborative component ---
        if has_collaborative_signal:
            collaborative_scores = collaborative_recommender.predict(user.id, candidate_ids)
            collaborative_scores = {mid: collaborative_scores.get(mid, 0.0) for mid in candidate_ids}
        else:
            collaborative_scores = {mid: 0.0 for mid in candidate_ids}

        # --- Popularity component (always available, keeps cold movies from vanishing) ---
        popularity_map = self.movies.popularity_map()
        popularity_scores = {mid: popularity_map.get(mid, 0.0) for mid in candidate_ids}

        blended = blend_scores(
            content_scores=content_scores,
            collaborative_scores=collaborative_scores,
            popularity_scores=popularity_scores,
            weight_content=settings.REC_WEIGHT_CONTENT,
            weight_collaborative=settings.REC_WEIGHT_COLLABORATIVE,
            weight_popularity=settings.REC_WEIGHT_POPULARITY,
        )

        ranked_ids = sorted(blended, key=lambda mid: blended[mid], reverse=True)[:limit]
        movies_by_id = {m.id: m for m in self.movies.get_by_ids(ranked_ids)}
        results = [
            MovieSummary.model_validate(movies_by_id[mid])
            for mid in ranked_ids
            if mid in movies_by_id
        ]

        if has_content_profile and has_collaborative_signal:
            reason = RecommendationReason.HYBRID
            message = (
                f"A hybrid mix from your taste profile and viewers with similar "
                f"ratings ({int(settings.REC_WEIGHT_CONTENT * 100)}% taste, "
                f"{int(settings.REC_WEIGHT_COLLABORATIVE * 100)}% similar viewers, "
                f"{int(settings.REC_WEIGHT_POPULARITY * 100)}% popularity)."
            )
        elif has_content_profile:
            reason = RecommendationReason.CONTENT_BASED
            message = "Based on your favorite genres, actors, and directors."
        else:
            reason = RecommendationReason.COLLABORATIVE
            message = "Based on viewers with similar ratings to yours."

        return RecommendationResponse(
            reason=reason,
            message=message,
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
