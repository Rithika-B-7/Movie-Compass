import pytest

from app.core.config import settings
from scripts.import_tmdb_trending import import_movies


def test_import_movies_exits_cleanly_without_real_token(monkeypatch):
    monkeypatch.setattr(settings, "TMDB_READ_ACCESS_TOKEN", "YOUR_TMDB_READ_ACCESS_TOKEN")
    with pytest.raises(SystemExit) as exc_info:
        import_movies()
    assert exc_info.value.code == 1
