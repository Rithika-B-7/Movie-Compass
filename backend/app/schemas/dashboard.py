from __future__ import annotations

from pydantic import BaseModel

from app.schemas.movie import MovieSummary


class RatedMovie(BaseModel):
    movie: MovieSummary
    value: float


class GenreInsight(BaseModel):
    genre: str
    average_rating: float
    count: int


class DashboardResponse(BaseModel):
    watchlist_count: int
    ratings_count: int
    favorite_genres: list[str]
    favorite_actors: list[str]
    favorite_directors: list[str]
    top_rated_genres: list[GenreInsight]
    recent_ratings: list[RatedMovie]
    watchlist_preview: list[MovieSummary]
