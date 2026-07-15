from __future__ import annotations

from collections import defaultdict

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.movie_repository import MovieRepository
from app.repositories.rating_repository import RatingRepository
from app.repositories.watchlist_repository import WatchlistRepository
from app.schemas.dashboard import DashboardResponse, RatedMovie, GenreInsight
from app.schemas.movie import MovieSummary


class DashboardService:
    def __init__(self, db: Session):
        self.db = db
        self.movies = MovieRepository(db)
        self.ratings = RatingRepository(db)
        self.watchlist = WatchlistRepository(db)

    def build(self, user: User, recent_limit: int = 10) -> DashboardResponse:
        ratings = self.ratings.get_for_user(user.id)
        watchlist_movies = self.watchlist.list_movies(user.id)

        rated_movie_ids = [r.movie_id for r in ratings]
        movies_by_id = {m.id: m for m in self.movies.get_by_ids(rated_movie_ids)}

        recent_ratings = sorted(ratings, key=lambda r: r.updated_at, reverse=True)[:recent_limit]
        recent_ratings_out = [
            RatedMovie(movie=MovieSummary.model_validate(movies_by_id[r.movie_id]), value=r.value)
            for r in recent_ratings
            if r.movie_id in movies_by_id
        ]

        top_genres = self._genre_insights(ratings, movies_by_id)

        return DashboardResponse(
            watchlist_count=len(watchlist_movies),
            ratings_count=len(ratings),
            favorite_genres=list(user.favorite_genres),
            favorite_actors=list(user.favorite_actors),
            favorite_directors=list(user.favorite_directors),
            top_rated_genres=top_genres,
            recent_ratings=recent_ratings_out,
            watchlist_preview=[MovieSummary.model_validate(m) for m in watchlist_movies[:10]],
        )

    def _genre_insights(self, ratings, movies_by_id) -> list[GenreInsight]:
        """Average rating and count per genre, across everything the user
        has rated — surfaces the genres a user's own ratings say they like,
        which may differ from their stated `favorite_genres`."""
        totals: dict[str, float] = defaultdict(float)
        counts: dict[str, int] = defaultdict(int)

        for rating in ratings:
            movie = movies_by_id.get(rating.movie_id)
            if not movie:
                continue
            for genre in movie.genres:
                totals[genre.name] += rating.value
                counts[genre.name] += 1

        insights = [
            GenreInsight(genre=name, average_rating=round(totals[name] / counts[name], 2), count=counts[name])
            for name in totals
        ]
        insights.sort(key=lambda g: (g.average_rating, g.count), reverse=True)
        return insights[:5]
