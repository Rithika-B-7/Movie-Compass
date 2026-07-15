from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class GenreOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class PersonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    profile_path: str | None = None


class CastMemberOut(BaseModel):
    person: PersonOut
    character: str | None = None


class CrewMemberOut(BaseModel):
    person: PersonOut
    job: str


class MovieSummary(BaseModel):
    """Lightweight shape for search results and homepage rows."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    release_year: int | None
    vote_average: float
    poster_path: str | None
    genres: list[GenreOut] = []


class MovieDetail(BaseModel):
    """Full shape for the movie detail page."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    imdb_id: str | None
    tmdb_id: int | None
    title: str
    original_title: str | None
    tagline: str | None
    overview: str | None
    release_year: int | None
    runtime_minutes: int | None
    original_language: str | None
    vote_average: float
    vote_count: int
    popularity: float
    poster_path: str | None
    backdrop_path: str | None
    trailer_key: str | None
    genres: list[GenreOut] = []
    cast: list[CastMemberOut] = []
    crew: list[CrewMemberOut] = []
    similar: list[MovieSummary] = []

    # Populated only when the request is authenticated; null for anonymous
    # viewers rather than omitted, so the frontend has one consistent shape.
    in_watchlist: bool | None = None
    user_rating: float | None = None


class MovieSearchResult(BaseModel):
    total: int
    page: int
    page_size: int
    results: list[MovieSummary]
