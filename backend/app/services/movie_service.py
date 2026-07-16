from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.movie import CrewJob
from app.repositories.movie_repository import MovieRepository
from app.repositories.rating_repository import RatingRepository
from app.repositories.watchlist_repository import WatchlistRepository
from app.ml.recommender_cache import get_content_recommender
from app.core.cache import ttl_cache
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

    def get_detail(self, movie_id: int, user_id: int | None = None) -> MovieDetail:
        movie = self.movies.get_by_id(movie_id)
        if not movie:
            raise MovieNotFoundError(movie_id)

        similar = self._similar_movies(movie_id, limit=8)

        in_watchlist = None
        user_rating = None
        if user_id is not None:
            in_watchlist = WatchlistRepository(self.db).is_saved(user_id, movie_id)
            existing_rating = next(
                (r for r in RatingRepository(self.db).get_for_user(user_id) if r.movie_id == movie_id),
                None,
            )
            user_rating = existing_rating.value if existing_rating else None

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
            similar=similar,
            in_watchlist=in_watchlist,
            user_rating=user_rating,
        )

    def _similar_movies(self, movie_id: int, limit: int = 8) -> list[MovieSummary]:
        """Content-based (TF-IDF + cosine similarity). Falls back to the
        genre-overlap heuristic if the corpus can't be fitted (e.g. empty
        content_soup for every row)."""
        recommender = get_content_recommender(self.db)
        ranked = recommender.similar_to(movie_id, top_n=limit)

        if not ranked:
            movie = self.movies.get_by_id(movie_id)
            return [MovieSummary.model_validate(m) for m in self.movies.find_similar(movie, limit)]

        ids_in_order = [mid for mid, _ in ranked]
        movies_by_id = {m.id: m for m in self.movies.get_by_ids(ids_in_order)}
        return [
            MovieSummary.model_validate(movies_by_id[mid])
            for mid in ids_in_order
            if mid in movies_by_id
        ]

    @ttl_cache(seconds=30)
    def trending(self, limit: int = 20) -> list[MovieSummary]:
        return [MovieSummary.model_validate(m) for m in self.movies.list_trending(limit)]

    @ttl_cache(seconds=30)
    def top_rated(self, limit: int = 20) -> list[MovieSummary]:
        return [MovieSummary.model_validate(m) for m in self.movies.list_top_rated(limit)]
