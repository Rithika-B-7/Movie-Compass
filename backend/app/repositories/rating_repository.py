from __future__ import annotations

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.models.rating import Rating


class RatingRepository:
    def __init__(self, db: Session):
        self.db = db

    def upsert(self, user_id: int, movie_id: int, value: float) -> Rating:
        existing = self.db.execute(
            select(Rating).where(Rating.user_id == user_id, Rating.movie_id == movie_id)
        ).scalar_one_or_none()

        if existing:
            existing.value = value
            self.db.commit()
            self.db.refresh(existing)
            return existing

        rating = Rating(user_id=user_id, movie_id=movie_id, value=value)
        self.db.add(rating)
        self.db.commit()
        self.db.refresh(rating)
        return rating

    def remove(self, user_id: int, movie_id: int) -> None:
        self.db.execute(
            delete(Rating).where(Rating.user_id == user_id, Rating.movie_id == movie_id)
        )
        self.db.commit()

    def get_for_user(self, user_id: int) -> list[Rating]:
        stmt = select(Rating).where(Rating.user_id == user_id)
        return list(self.db.execute(stmt).scalars().all())

    def get_all(self) -> list[Rating]:
        """Every rating in the system — the raw matrix input for
        collaborative filtering."""
        stmt = select(Rating)
        return list(self.db.execute(stmt).scalars().all())
