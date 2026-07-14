from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.movie import CrewJob
from app.repositories.movie_repository import MovieRepository
from app.schemas.movie import (
    MovieDetail,
    MovieSummary,
    MovieSearchResult,
    CastMemberOut,
    CrewMemberOut,
    PersonOut,
)


class MovieNotFoundError(AppError):
    pass


class MovieService:
    def __init__(self, db: Session):
        self.db = db
        self.movies = MovieRepository(db)

    def search(self, **filters) -> MovieSearchResult:
        page = filters.pop("page", 1)
        page_size = filters.pop("page_size", 20)
        results, total = self.movies.search(page=page, page_size=page_size, **filters)
        return MovieSearchResult(
            total=total,
            page=page,
            page_size=page_size,
            results=[MovieSummary.model_validate(m) for m in results],
        )

    def get_detail(self, movie_id: int) -> MovieDetail:
        movie = self.movies.get_by_id(movie_id)
        if not movie:
            raise MovieNotFoundError(movie_id)

        similar = self.movies.find_similar(movie)

        return MovieDetail(
            **{
                k: getattr(movie, k)
                for k in (
                    "id", "imdb_id", "tmdb_id", "title", "original_title",
                    "tagline", "overview", "release_year", "runtime_minutes",
                    "original_language", "vote_average", "vote_count",
                    "popularity", "poster_path", "backdrop_path", "trailer_key",
                )
            },
            genres=movie.genres,
            cast=[
                CastMemberOut(person=PersonOut.model_validate(c.person), character=c.character)
                for c in movie.cast_links
            ],
            crew=[
                CrewMemberOut(person=PersonOut.model_validate(c.person), job=c.job.value)
                for c in movie.crew_links
                if c.job == CrewJob.DIRECTOR
            ],
            similar=[MovieSummary.model_validate(m) for m in similar],
        )

    def trending(self, limit: int = 20) -> list[MovieSummary]:
        return [MovieSummary.model_validate(m) for m in self.movies.list_trending(limit)]

    def top_rated(self, limit: int = 20) -> list[MovieSummary]:
        return [MovieSummary.model_validate(m) for m in self.movies.list_top_rated(limit)]
