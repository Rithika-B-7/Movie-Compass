"""
Content-based recommendation engine: TF-IDF over each movie's "content soup"
(overview + genres + director + cast), scored by cosine similarity.

This is intentionally a thin, stateless-per-request wrapper around
scikit-learn rather than a persisted model — at catalog sizes in the
thousands (IMDb-scale, once Phase 5's real import runs) rebuilding the
TF-IDF matrix per request would be too slow, so this is the seam where
Phase 9 (performance) adds a cache invalidated on catalog changes. The
interface (`fit` / `similar_to` / `recommend_for_profile`) stays the same
either way.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class ContentCorpusEntry:
    movie_id: int
    text: str


class ContentBasedRecommender:
    def __init__(self):
        self._vectorizer: TfidfVectorizer | None = None
        self._matrix = None
        self._movie_ids: list[int] = []
        self._id_to_row: dict[int, int] = {}

    def fit(self, entries: list[ContentCorpusEntry]) -> None:
        self._movie_ids = [e.movie_id for e in entries]
        self._id_to_row = {mid: i for i, mid in enumerate(self._movie_ids)}

        texts = [e.text or "" for e in entries]
        self._vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=20_000,
            ngram_range=(1, 2),
        )
        self._matrix = self._vectorizer.fit_transform(texts)

    @property
    def is_fitted(self) -> bool:
        return self._matrix is not None and self._matrix.shape[0] > 0

    def similar_to(self, movie_id: int, top_n: int = 8) -> list[tuple[int, float]]:
        """Returns [(movie_id, score), ...] most similar to the given movie,
        excluding the movie itself."""
        if not self.is_fitted or movie_id not in self._id_to_row:
            return []

        row = self._id_to_row[movie_id]
        sims = cosine_similarity(self._matrix[row], self._matrix).flatten()
        ranked = np.argsort(-sims)

        results = []
        for idx in ranked:
            candidate_id = self._movie_ids[idx]
            if candidate_id == movie_id:
                continue
            if sims[idx] <= 0:
                continue
            results.append((candidate_id, float(sims[idx])))
            if len(results) >= top_n:
                break
        return results

    def recommend_for_profile(
        self, profile_text: str, exclude_ids: set[int] | None = None, top_n: int = 20
    ) -> list[tuple[int, float]]:
        """Scores every movie in the corpus against a synthetic 'profile
        document' built from a user's favorite genres/actors/directors."""
        if not self.is_fitted or not profile_text.strip():
            return []

        exclude_ids = exclude_ids or set()
        profile_vec = self._vectorizer.transform([profile_text])
        sims = cosine_similarity(profile_vec, self._matrix).flatten()
        ranked = np.argsort(-sims)

        results = []
        for idx in ranked:
            candidate_id = self._movie_ids[idx]
            if candidate_id in exclude_ids:
                continue
            if sims[idx] <= 0:
                continue
            results.append((candidate_id, float(sims[idx])))
            if len(results) >= top_n:
                break
        return results

    def score_profile(self, profile_text: str) -> dict[int, float]:
        """Like recommend_for_profile, but returns a score for every movie
        in the catalog (including zeros) — used by the hybrid blender,
        which needs a full, consistently-shaped score vector to normalize
        against collaborative and popularity scores."""
        if not self.is_fitted or not profile_text.strip():
            return {mid: 0.0 for mid in self._movie_ids}

        profile_vec = self._vectorizer.transform([profile_text])
        sims = cosine_similarity(profile_vec, self._matrix).flatten()
        return {mid: float(sims[i]) for i, mid in enumerate(self._movie_ids)}
