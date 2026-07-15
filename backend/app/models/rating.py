"""
User ratings on movies. This is the core signal collaborative filtering
runs on (Phase 6). Full ratings UI/history lands in Phase 7 (User
Dashboard) — this model and a minimal rate/unrate endpoint exist now
because the CF engine needs real data to work against.
"""
from __future__ import annotations

from sqlalchemy import Float, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base
from app.models.base import TimestampMixin


class Rating(Base, TimestampMixin):
    __tablename__ = "ratings"
    __table_args__ = (UniqueConstraint("user_id", "movie_id", name="uq_rating_user_movie"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"), index=True)
    value: Mapped[float] = mapped_column(Float)  # 0.5–5.0

    user = relationship("User")
    movie = relationship("Movie")
