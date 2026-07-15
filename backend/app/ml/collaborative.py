"""
Collaborative filtering: user-based and item-based, built on a sparse
user-item ratings matrix with cosine similarity.

Like the content-based recommender, this is fit fresh per request behind a
small cache (see recommender_cache.py) rather than persisted — fine at
current data volumes, and the interface won't need to change when Phase 9
adds proper caching/retraining schedules for IMDb-scale data.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class RatingEntry:
    user_id: int
    movie_id: int
    value: float


class CollaborativeRecommender:
    def __init__(self):
        self._matrix: pd.DataFrame | None = None  # rows=users, cols=movies
        self._user_similarity: pd.DataFrame | None = None
        self._item_similarity: pd.DataFrame | None = None

    def fit(self, ratings: list[RatingEntry]) -> None:
        if not ratings:
            self._matrix = None
            return

        df = pd.DataFrame([(r.user_id, r.movie_id, r.value) for r in ratings],
                           columns=["user_id", "movie_id", "value"])
        self._matrix = df.pivot_table(
            index="user_id", columns="movie_id", values="value", fill_value=0.0
        )

        if self._matrix.shape[0] >= 2:
            user_sim = cosine_similarity(self._matrix.values)
            self._user_similarity = pd.DataFrame(
                user_sim, index=self._matrix.index, columns=self._matrix.index
            )
        else:
            self._user_similarity = None

        if self._matrix.shape[1] >= 2:
            item_sim = cosine_similarity(self._matrix.values.T)
            self._item_similarity = pd.DataFrame(
                item_sim, index=self._matrix.columns, columns=self._matrix.columns
            )
        else:
            self._item_similarity = None

    @property
    def is_fitted(self) -> bool:
        return self._matrix is not None

    def has_signal_for_user(self, user_id: int) -> bool:
        return self.is_fitted and user_id in self._matrix.index

    def predict(self, user_id: int, candidate_movie_ids: list[int]) -> dict[int, float]:
        """
        Blends user-based and item-based predictions where each is
        available, returning a 0..~5 score per candidate movie. Movies the
        user already rated are naturally scorable too — the caller is
        responsible for filtering those out before display.
        """
        if not self.has_signal_for_user(user_id):
            return {}

        user_based = self._predict_user_based(user_id, candidate_movie_ids)
        item_based = self._predict_item_based(user_id, candidate_movie_ids)

        scores: dict[int, float] = {}
        for movie_id in candidate_movie_ids:
            parts = [s for s in (user_based.get(movie_id), item_based.get(movie_id)) if s is not None]
            if parts:
                scores[movie_id] = sum(parts) / len(parts)
        return scores

    def _predict_user_based(self, user_id: int, candidate_movie_ids: list[int]) -> dict[int, float]:
        if self._user_similarity is None:
            return {}

        sims = self._user_similarity.loc[user_id].drop(index=user_id, errors="ignore")
        if sims.empty or sims.abs().sum() == 0:
            return {}

        predictions = {}
        for movie_id in candidate_movie_ids:
            if movie_id not in self._matrix.columns:
                continue
            movie_ratings = self._matrix[movie_id]
            raters = movie_ratings[movie_ratings > 0]
            if raters.empty:
                continue

            relevant_sims = sims.loc[raters.index.intersection(sims.index)]
            weights = relevant_sims[relevant_sims > 0]
            if weights.empty:
                continue

            weighted_sum = sum(weights[u] * movie_ratings[u] for u in weights.index)
            predictions[movie_id] = weighted_sum / weights.sum()
        return predictions

    def _predict_item_based(self, user_id: int, candidate_movie_ids: list[int]) -> dict[int, float]:
        if self._item_similarity is None or user_id not in self._matrix.index:
            return {}

        user_ratings = self._matrix.loc[user_id]
        rated_movies = user_ratings[user_ratings > 0]
        if rated_movies.empty:
            return {}

        predictions = {}
        for movie_id in candidate_movie_ids:
            if movie_id not in self._item_similarity.columns:
                continue

            sims = self._item_similarity[movie_id].loc[
                rated_movies.index.intersection(self._item_similarity.index)
            ]
            weights = sims[sims > 0]
            if weights.empty:
                continue

            weighted_sum = sum(weights[m] * rated_movies[m] for m in weights.index)
            predictions[movie_id] = weighted_sum / weights.sum()
        return predictions
