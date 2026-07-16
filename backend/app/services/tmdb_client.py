"""
TMDb API client.

Uses the v4 Read Access Token (Bearer auth). Every method returns plain
dicts (TMDb's raw JSON shape) rather than our own schemas — mapping into
our ORM models is the caller's job (see scripts/import_tmdb_trending.py),
keeping this client a thin, reusable HTTP layer with no knowledge of our
database.
"""
from __future__ import annotations

import httpx

from app.core.config import settings


class TMDbClient:
    def __init__(self, client: httpx.Client | None = None):
        self._owns_client = client is None
        self.client = client or httpx.Client(
            base_url=settings.TMDB_BASE_URL,
            headers={
                "Authorization": f"Bearer {settings.TMDB_READ_ACCESS_TOKEN}",
                "accept": "application/json",
            },
            timeout=15.0,
        )

    def close(self):
        if self._owns_client:
            self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def _get(self, path: str, params: dict | None = None) -> dict:
        resp = self.client.get(path, params=params or {})
        resp.raise_for_status()
        return resp.json()

    # --- Discovery lists ---
    def trending_movies(self, time_window: str = "week", page: int = 1) -> list[dict]:
        data = self._get(f"/trending/movie/{time_window}", {"page": page})
        return data.get("results", [])

    def popular_movies(self, page: int = 1) -> list[dict]:
        return self._get("/movie/popular", {"page": page}).get("results", [])

    def top_rated_movies(self, page: int = 1) -> list[dict]:
        return self._get("/movie/top_rated", {"page": page}).get("results", [])

    def now_playing_movies(self, page: int = 1) -> list[dict]:
        return self._get("/movie/now_playing", {"page": page}).get("results", [])

    def upcoming_movies(self, page: int = 1) -> list[dict]:
        return self._get("/movie/upcoming", {"page": page}).get("results", [])

    # --- Per-movie detail ---
    def movie_details(self, tmdb_id: int) -> dict:
        return self._get(f"/movie/{tmdb_id}")

    def movie_credits(self, tmdb_id: int) -> dict:
        return self._get(f"/movie/{tmdb_id}/credits")

    def movie_videos(self, tmdb_id: int) -> list[dict]:
        return self._get(f"/movie/{tmdb_id}/videos").get("results", [])

    def genre_list(self) -> dict[int, str]:
        data = self._get("/genre/movie/list")
        return {g["id"]: g["name"] for g in data.get("genres", [])}


def find_official_trailer_key(videos: list[dict]) -> str | None:
    """Prefers an official YouTube trailer; falls back to any YouTube teaser."""
    trailers = [v for v in videos if v.get("site") == "YouTube" and v.get("type") == "Trailer"]
    official = [v for v in trailers if v.get("official")]
    if official:
        return official[0]["key"]
    if trailers:
        return trailers[0]["key"]
    teasers = [v for v in videos if v.get("site") == "YouTube" and v.get("type") == "Teaser"]
    return teasers[0]["key"] if teasers else None
