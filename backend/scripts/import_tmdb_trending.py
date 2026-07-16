"""
Imports real movies from TMDb (trending, popular, top-rated) into the local
catalog — populating real posters, backdrops, trailers, cast, and crew.

This requires network access to api.themoviedb.org, so it can't run inside
Claude's sandbox (only package registries are reachable there). Run it
yourself, locally, with a real TMDB_READ_ACCESS_TOKEN set in backend/.env:

    cd backend
    source .venv/bin/activate
    alembic upgrade head
    python -m scripts.import_tmdb_trending

Safe to re-run: movies are matched and upserted by tmdb_id, so running it
again just refreshes ratings/popularity rather than creating duplicates.
"""
from __future__ import annotations

import sys
import time

from app.db.session import SessionLocal, Base, engine
from app.core.config import settings
from app.services.tmdb_client import TMDbClient, find_official_trailer_key
from app.ml.recommender_cache import invalidate_content_recommender_cache
from app.models.movie import Movie, Genre, Person, MovieCast, MovieCrew, CrewJob
import app.models  # noqa: F401  registers all models on Base.metadata

REQUEST_DELAY_SECONDS = 0.05
MAX_CAST_PER_MOVIE = 5


def _get_or_create_genre(db, name: str, cache: dict[str, Genre]) -> Genre:
    if name in cache:
        return cache[name]
    genre = db.query(Genre).filter(Genre.name == name).one_or_none()
    if not genre:
        genre = Genre(name=name)
        db.add(genre)
        db.flush()
    cache[name] = genre
    return genre


def _get_or_create_person(db, tmdb_person_id: int, name: str, cache: dict[int, Person]) -> Person:
    if tmdb_person_id in cache:
        return cache[tmdb_person_id]
    person = db.query(Person).filter(Person.tmdb_id == tmdb_person_id).one_or_none()
    if not person:
        person = Person(name=name, tmdb_id=tmdb_person_id)
        db.add(person)
        db.flush()
    cache[tmdb_person_id] = person
    return person


def import_movies(limit: int = 30):
    if not settings.TMDB_READ_ACCESS_TOKEN or settings.TMDB_READ_ACCESS_TOKEN.startswith("YOUR_"):
        print("TMDB_READ_ACCESS_TOKEN is not set in backend/.env — nothing to do.")
        sys.exit(1)

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    genre_cache: dict[str, Genre] = {}
    person_cache: dict[int, Person] = {}

    try:
        with TMDbClient() as tmdb:
            print("Fetching genre list...")
            genre_map = tmdb.genre_list()

            print("Fetching trending, popular, and top-rated movies...")
            candidates = {}
            for fetch in (tmdb.trending_movies, tmdb.popular_movies, tmdb.top_rated_movies):
                for raw in fetch():
                    candidates[raw["id"]] = raw
                time.sleep(REQUEST_DELAY_SECONDS)

            candidates = list(candidates.values())[:limit]
            print(f"Importing {len(candidates)} movies...")

            imported = 0
            for raw in candidates:
                tmdb_id = raw["id"]
                time.sleep(REQUEST_DELAY_SECONDS)
                details = tmdb.movie_details(tmdb_id)
                time.sleep(REQUEST_DELAY_SECONDS)
                credits = tmdb.movie_credits(tmdb_id)
                time.sleep(REQUEST_DELAY_SECONDS)
                videos = tmdb.movie_videos(tmdb_id)

                movie = db.query(Movie).filter(Movie.tmdb_id == tmdb_id).one_or_none()
                is_new = movie is None
                if is_new:
                    movie = Movie(tmdb_id=tmdb_id)
                    db.add(movie)

                release_date = details.get("release_date") or ""
                movie.title = details.get("title", "Untitled")
                movie.original_title = details.get("original_title")
                movie.tagline = details.get("tagline") or None
                movie.overview = details.get("overview")
                movie.release_year = int(release_date[:4]) if release_date[:4].isdigit() else None
                movie.runtime_minutes = details.get("runtime")
                movie.original_language = details.get("original_language")
                movie.vote_average = details.get("vote_average", 0.0)
                movie.vote_count = details.get("vote_count", 0)
                movie.popularity = details.get("popularity", 0.0)
                movie.poster_path = details.get("poster_path")
                movie.backdrop_path = details.get("backdrop_path")
                movie.trailer_key = find_official_trailer_key(videos)

                genre_names = [genre_map[g["id"]] for g in details.get("genres", []) if g["id"] in genre_map]
                movie.genres = [_get_or_create_genre(db, name, genre_cache) for name in genre_names]

                director_names = [
                    c["name"] for c in credits.get("crew", []) if c.get("job") == "Director"
                ]
                cast_names = [c["name"] for c in credits.get("cast", [])[:MAX_CAST_PER_MOVIE]]
                movie.content_soup = " ".join(
                    [movie.overview or "", *genre_names, *director_names, *cast_names]
                )

                db.flush()

                if not is_new:
                    db.query(MovieCast).filter(MovieCast.movie_id == movie.id).delete()
                    db.query(MovieCrew).filter(MovieCrew.movie_id == movie.id).delete()

                for director in credits.get("crew", []):
                    if director.get("job") != "Director":
                        continue
                    person = _get_or_create_person(db, director["id"], director["name"], person_cache)
                    db.add(MovieCrew(movie_id=movie.id, person_id=person.id, job=CrewJob.DIRECTOR))

                for order, cast_member in enumerate(credits.get("cast", [])[:MAX_CAST_PER_MOVIE]):
                    person = _get_or_create_person(
                        db, cast_member["id"], cast_member["name"], person_cache
                    )
                    db.add(
                        MovieCast(
                            movie_id=movie.id,
                            person_id=person.id,
                            character=cast_member.get("character"),
                            billing_order=order,
                        )
                    )

                db.commit()
                imported += 1
                print(f"  [{imported}/{len(candidates)}] {movie.title} ({movie.release_year})")

        print(f"\nDone — imported/updated {imported} movies with real TMDb data.")
        invalidate_content_recommender_cache()
    finally:
        db.close()


if __name__ == "__main__":
    import_movies()
