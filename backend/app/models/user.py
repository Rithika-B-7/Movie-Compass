"""
User model.

Favorite genres/actors/directors are stored as JSON arrays rather than
separate join tables for Phase 2 — this keeps profile editing a single
UPDATE and is plenty fast at this scale. If cross-referencing favorites
against the catalog becomes a hot query path later (e.g. for the
recommendation engine's cold-start logic in Phase 5+), these can be
normalized into proper many-to-many tables without touching the API surface.
"""
from __future__ import annotations

from sqlalchemy import String, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base
from app.models.base import TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    favorite_genres: Mapped[list] = mapped_column(JSON, default=list)
    favorite_actors: Mapped[list] = mapped_column(JSON, default=list)
    favorite_directors: Mapped[list] = mapped_column(JSON, default=list)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User id={self.id} email={self.email!r}>"
