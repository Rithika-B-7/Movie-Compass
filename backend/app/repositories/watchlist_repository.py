from __future__ import annotations

from sqlalchemy import select, delete
from sqlalchemy.orm import Session, selectinload

from app.models.watchlist import WatchlistItem
from app.models.movie import Movie


class WatchlistRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, user_id: int, movie_id: int) -> WatchlistItem:
        existing = self.db.execute(
            select(WatchlistItem).where(
                WatchlistItem.user_id == user_id, WatchlistItem.movie_id == movie_id
            )
        ).scalar_one_or_none()
        if existing:
            return existing

        item = WatchlistItem(user_id=user_id, movie_id=movie_id)
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def remove(self, user_id: int, movie_id: int) -> None:
        self.db.execute(
            delete(WatchlistItem).where(
                WatchlistItem.user_id == user_id, WatchlistItem.movie_id == movie_id
            )
        )
        self.db.commit()

    def is_saved(self, user_id: int, movie_id: int) -> bool:
        stmt = select(WatchlistItem.id).where(
            WatchlistItem.user_id == user_id, WatchlistItem.movie_id == movie_id
        )
        return self.db.execute(stmt).scalar_one_or_none() is not None

    def list_movie_ids(self, user_id: int) -> set[int]:
        stmt = select(WatchlistItem.movie_id).where(WatchlistItem.user_id == user_id)
        return set(self.db.execute(stmt).scalars().all())

    def list_movies(self, user_id: int) -> list[Movie]:
        stmt = (
            select(Movie)
            .join(WatchlistItem, WatchlistItem.movie_id == Movie.id)
            .options(selectinload(Movie.genres))
            .where(WatchlistItem.user_id == user_id)
            .order_by(WatchlistItem.created_at.desc())
        )
        return list(self.db.execute(stmt).unique().scalars().all())
