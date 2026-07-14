"""
Movie catalog models.

Shaped to match what IMDb (title.basics/ratings/principals/crew) + TMDb
(posters, backdrops, trailers, taglines) will eventually populate — so the
Phase 5+ import pipeline can fill these tables without changing the API or
recommendation-engine code that reads from them.
"""
from __future__ import annotations

from sqlalchemy import String, Float, Integer, Text, ForeignKey, Table, Column, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.base import TimestampMixin
import enum


class CrewJob(str, enum.Enum):
    DIRECTOR = "director"
    WRITER = "writer"


movie_genres = Table(
    "movie_genres",
    Base.metadata,
    Column("movie_id", ForeignKey("movies.id"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id"), primary_key=True),
)


class Genre(Base):
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True)

    movies: Mapped[list["Movie"]] = relationship(
        secondary=movie_genres, back_populates="genres"
    )


class Person(Base):
    __tablename__ = "people"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    imdb_id: Mapped[str | None] = mapped_column(String(20), nullable=True, unique=True)
    tmdb_id: Mapped[int | None] = mapped_column(nullable=True, unique=True)
    profile_path: Mapped[str | None] = mapped_column(String(300), nullable=True)


class MovieCast(Base):
    """Join table for a person's acting role in a movie (billing order kept
    so cast lists render in the credited order)."""

    __tablename__ = "movie_cast"

    id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"), index=True)
    person_id: Mapped[int] = mapped_column(ForeignKey("people.id"), index=True)
    character: Mapped[str | None] = mapped_column(String(200), nullable=True)
    billing_order: Mapped[int] = mapped_column(default=0)

    movie: Mapped["Movie"] = relationship(back_populates="cast_links")
    person: Mapped[Person] = relationship()


class MovieCrew(Base):
    """Join table for a person's non-acting role (director, writer)."""

    __tablename__ = "movie_crew"

    id: Mapped[int] = mapped_column(primary_key=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"), index=True)
    person_id: Mapped[int] = mapped_column(ForeignKey("people.id"), index=True)
    job: Mapped[CrewJob] = mapped_column(Enum(CrewJob), index=True)

    movie: Mapped["Movie"] = relationship(back_populates="crew_links")
    person: Mapped[Person] = relationship()


class Movie(Base, TimestampMixin):
    __tablename__ = "movies"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # External IDs — populated once the IMDb/TMDb import pipeline runs (Phase 5+).
    imdb_id: Mapped[str | None] = mapped_column(String(20), nullable=True, unique=True, index=True)
    tmdb_id: Mapped[int | None] = mapped_column(nullable=True, unique=True, index=True)

    title: Mapped[str] = mapped_column(String(300), index=True)
    original_title: Mapped[str | None] = mapped_column(String(300), nullable=True)
    tagline: Mapped[str | None] = mapped_column(String(500), nullable=True)
    overview: Mapped[str | None] = mapped_column(Text, nullable=True)

    release_year: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    runtime_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    original_language: Mapped[str | None] = mapped_column(String(10), nullable=True)

    vote_average: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    vote_count: Mapped[int] = mapped_column(Integer, default=0)
    popularity: Mapped[float] = mapped_column(Float, default=0.0, index=True)

    poster_path: Mapped[str | None] = mapped_column(String(300), nullable=True)
    backdrop_path: Mapped[str | None] = mapped_column(String(300), nullable=True)
    trailer_key: Mapped[str | None] = mapped_column(String(50), nullable=True)

    # TF-IDF corpus text (overview + keywords + cast + director), built by
    # the Phase 5 content-based recommender. Kept nullable here so Phase 4
    # doesn't depend on Phase 5 being done yet.
    content_soup: Mapped[str | None] = mapped_column(Text, nullable=True)

    genres: Mapped[list[Genre]] = relationship(secondary=movie_genres, back_populates="movies")
    cast_links: Mapped[list[MovieCast]] = relationship(
        back_populates="movie", order_by="MovieCast.billing_order", cascade="all, delete-orphan"
    )
    crew_links: Mapped[list[MovieCrew]] = relationship(
        back_populates="movie", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Movie id={self.id} title={self.title!r}>"
