"""
Shared mixins for ORM models. Concrete models (Movie, Rating, Watchlist,
etc. beyond User) are introduced in Phase 4+ (Search & Movie Details) and
Phase 5+ (Recommendation Engine data).
"""
from datetime import datetime, timezone

from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
