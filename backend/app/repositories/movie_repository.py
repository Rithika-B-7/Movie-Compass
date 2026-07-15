from __future__ import annotations

from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session, selectinload

from app.models.movie import Movie, Genre, Person, MovieCast, MovieCrew, CrewJob


class MovieRepository:
    def __init__(self, db: Session):
        self.db = db

    def _detail_query(self):
        return select(Movie).options(
            selectinload(Movie.genres),
            selectinload(Movie.cast_links).selectinload(MovieCast.person),
            selectinload(Movie.crew_links).selectinload(MovieCrew.person),
        )

    def get_by_id(self, movie_id: int) -> Movie | None:
        stmt = self._detail_query().where(Movie.id == movie_id)
        return self.db.execute(stmt).unique().scalar_one_or_none()

    def get_by_ids(self, movie_ids: list[int]) -> list[Movie]:
        if not movie_ids:
            return []
        stmt = (
            select(Movie)
            .options(selectinload(Movie.genres))
            .where(Movie.id.in_(movie_ids))
        )
        return list(self.db.execute(stmt).unique().scalars().all())

    def list_all_ids(self) -> list[int]:
        return list(self.db.execute(select(Movie.id)).scalars().all())

    def popularity_map(self) -> dict[int, float]:
        rows = self.db.execute(select(Movie.id, Movie.popularity)).all()
        return {r.id: r.popularity for r in rows}

    def search(
        self,
        *,
        query: str | None = None,
        genre: str | None = None,
        actor: str | None = None,
        director: str | None = None,
        language: str | None = None,
        min_rating: float | None = None,
        max_runtime_minutes: int | None = None,
        year: int | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Movie], int]:
        stmt = select(Movie).options(selectinload(Movie.genres)).distinct()

        if query:
            like = f"%{query}%"
            stmt = stmt.where(
                or_(Movie.title.ilike(like), Movie.original_title.ilike(like))
            )

        if genre:
            stmt = stmt.join(Movie.genres).where(Genre.name.ilike(genre))

        if actor:
            stmt = stmt.join(MovieCast).join(Person, MovieCast.person_id == Person.id).where(
                Person.name.ilike(f"%{actor}%")
            )

        if director:
            stmt = (
                stmt.join(MovieCrew)
                .join(Person, MovieCrew.person_id == Person.id)
                .where(MovieCrew.job == CrewJob.DIRECTOR, Person.name.ilike(f"%{director}%"))
            )

        if language:
            stmt = stmt.where(Movie.original_language == language)

        if min_rating is not None:
            stmt = stmt.where(Movie.vote_average >= min_rating)

        if max_runtime_minutes is not None:
            stmt = stmt.where(Movie.runtime_minutes.is_not(None), Movie.runtime_minutes <= max_runtime_minutes)

        if year is not None:
            stmt = stmt.where(Movie.release_year == year)

        count_stmt = select(func.count()).select_from(stmt.with_only_columns(Movie.id).subquery())
        total = self.db.execute(count_stmt).scalar_one()

        stmt = (
            stmt.order_by(Movie.popularity.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        results = self.db.execute(stmt).unique().scalars().all()
        return list(results), total

    def find_similar(self, movie: Movie, limit: int = 8) -> list[Movie]:
        """
        Placeholder similarity heuristic (shared-genre overlap + rating) used
        until the Phase 5 content-based engine (TF-IDF + cosine similarity
        over `content_soup`) replaces it. Kept behind the same repository
        method so callers don't change when that lands.
        """
        genre_ids = [g.id for g in movie.genres]
        if not genre_ids:
            stmt = (
                select(Movie)
                .options(selectinload(Movie.genres))
                .where(Movie.id != movie.id)
                .order_by(Movie.popularity.desc())
                .limit(limit)
            )
            return list(self.db.execute(stmt).unique().scalars().all())

        stmt = (
            select(Movie)
            .options(selectinload(Movie.genres))
            .join(Movie.genres)
            .where(Genre.id.in_(genre_ids), Movie.id != movie.id)
            .group_by(Movie.id)
            .order_by(func.count(Genre.id).desc(), Movie.vote_average.desc())
            .limit(limit)
        )
        return list(self.db.execute(stmt).unique().scalars().all())

    def list_trending(self, limit: int = 20) -> list[Movie]:
        stmt = (
            select(Movie)
            .options(selectinload(Movie.genres))
            .order_by(Movie.popularity.desc())
            .limit(limit)
        )
        return list(self.db.execute(stmt).unique().scalars().all())

    def list_top_rated(self, limit: int = 20) -> list[Movie]:
        stmt = (
            select(Movie)
            .options(selectinload(Movie.genres))
            .where(Movie.vote_count >= 5)
            .order_by(Movie.vote_average.desc())
            .limit(limit)
        )
        return list(self.db.execute(stmt).unique().scalars().all())

    def list_latest(self, limit: int = 20) -> list[Movie]:
        stmt = (
            select(Movie)
            .options(selectinload(Movie.genres))
            .where(Movie.release_year.is_not(None))
            .order_by(Movie.release_year.desc(), Movie.id.desc())
            .limit(limit)
        )
        return list(self.db.execute(stmt).unique().scalars().all())
