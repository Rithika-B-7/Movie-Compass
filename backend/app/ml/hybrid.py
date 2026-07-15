"""
Hybrid recommendation blending: weighted combination of content-based,
collaborative, and popularity scores, per the spec's default 40/40/20 split
(configurable via REC_WEIGHT_* in settings).

Each component is min-max normalized to [0, 1] before blending so a
component with a naturally larger numeric range (e.g. raw popularity vs a
cosine similarity) doesn't dominate just from scale.
"""
from __future__ import annotations


def _normalize(scores: dict[int, float]) -> dict[int, float]:
    if not scores:
        return {}
    values = list(scores.values())
    lo, hi = min(values), max(values)
    if hi - lo < 1e-9:
        return {k: 0.0 for k in scores}
    return {k: (v - lo) / (hi - lo) for k, v in scores.items()}


def blend_scores(
    *,
    content_scores: dict[int, float],
    collaborative_scores: dict[int, float],
    popularity_scores: dict[int, float],
    weight_content: float,
    weight_collaborative: float,
    weight_popularity: float,
) -> dict[int, float]:
    """All three score dicts should be keyed by the same candidate movie ids
    (missing keys are treated as 0 after normalization)."""
    content_norm = _normalize(content_scores)
    collaborative_norm = _normalize(collaborative_scores)
    popularity_norm = _normalize(popularity_scores)

    all_ids = set(content_scores) | set(collaborative_scores) | set(popularity_scores)

    blended = {}
    for movie_id in all_ids:
        blended[movie_id] = (
            weight_content * content_norm.get(movie_id, 0.0)
            + weight_collaborative * collaborative_norm.get(movie_id, 0.0)
            + weight_popularity * popularity_norm.get(movie_id, 0.0)
        )
    return blended
