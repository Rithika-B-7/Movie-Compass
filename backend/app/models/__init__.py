"""
Import all ORM models here so a single `from app.db.session import Base` +
`import app.models` gives Alembic (and `Base.metadata.create_all`) the full
picture of the schema.
"""
from app.models.user import User  # noqa: F401
from app.models.movie import (  # noqa: F401
    Movie,
    Genre,
    Person,
    MovieCast,
    MovieCrew,
)
from app.models.rating import Rating  # noqa: F401
from app.models.watchlist import WatchlistItem  # noqa: F401
