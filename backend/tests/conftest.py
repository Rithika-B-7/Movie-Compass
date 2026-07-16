"""
Shared test fixtures.

Each test gets its own fresh in-memory SQLite database (function-scoped) so
tests are fully isolated from each other — no leftover rows from a previous
test can affect search results, recommendation rankings, or uniqueness
constraints (e.g. duplicate emails on register). StaticPool keeps the one
in-memory connection alive for the duration of a single test.
"""
import uuid

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.main import app
from app.db.session import Base, get_db
from app import models as _models  # noqa: F401  registers all models on Base.metadata
from app.models.movie import Movie, Genre, Person, MovieCast, MovieCrew, CrewJob
from app.ml.recommender_cache import (
    invalidate_content_recommender_cache,
    invalidate_collaborative_recommender_cache,
)
from app.core.cache import clear_cache as clear_ttl_cache


@pytest.fixture
def db_session():
    """A brand new in-memory DB, schema created fresh, for this test only."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # The content/collaborative recommenders are cached at module level
    # (see app/ml/recommender_cache.py) keyed on row counts — since every
    # test starts a fresh DB, a stale cache from a previous test could
    # otherwise report the wrong catalog size and skip refitting.
    invalidate_content_recommender_cache()
    invalidate_collaborative_recommender_cache()
    clear_ttl_cache()

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def client(db_session):
    return TestClient(app)


@pytest.fixture
def seed_catalog(db_session):
    """A small, deterministic catalog for movie/search/recommendation tests."""
    sci_fi = Genre(name="Sci-Fi")
    comedy = Genre(name="Comedy")
    thriller = Genre(name="Thriller")
    db_session.add_all([sci_fi, comedy, thriller])

    director = Person(name="Jordan Vale")
    actor_a = Person(name="Ren Osei")
    actor_b = Person(name="Lena Marsh")
    db_session.add_all([director, actor_a, actor_b])
    db_session.flush()

    movie1 = Movie(
        title="Orbit Fracture", original_title="Orbit Fracture",
        overview="A station crew loses contact with Earth.",
        release_year=2024, runtime_minutes=110, original_language="en",
        vote_average=8.5, vote_count=100, popularity=90.0,
        content_soup="A station crew loses contact with Earth. Sci-Fi Jordan Vale Ren Osei",
    )
    movie1.genres = [sci_fi]

    movie2 = Movie(
        title="Laugh Track", original_title="Laugh Track",
        overview="A comedian bombs his biggest show ever.",
        release_year=2023, runtime_minutes=95, original_language="en",
        vote_average=7.0, vote_count=50, popularity=40.0,
        content_soup="A comedian bombs his biggest show ever. Comedy Lena Marsh",
    )
    movie2.genres = [comedy]

    movie3 = Movie(
        title="Second Orbit", original_title="Second Orbit",
        overview="A rescue mission chases a station lost to time.",
        release_year=2025, runtime_minutes=125, original_language="en",
        vote_average=7.8, vote_count=70, popularity=60.0,
        content_soup="A rescue mission chases a station lost to time. Sci-Fi Jordan Vale",
    )
    movie3.genres = [sci_fi, thriller]

    db_session.add_all([movie1, movie2, movie3])
    db_session.flush()

    db_session.add(MovieCrew(movie_id=movie1.id, person_id=director.id, job=CrewJob.DIRECTOR))
    db_session.add(MovieCast(movie_id=movie1.id, person_id=actor_a.id, billing_order=0))
    db_session.add(MovieCrew(movie_id=movie2.id, person_id=director.id, job=CrewJob.DIRECTOR))
    db_session.add(MovieCast(movie_id=movie2.id, person_id=actor_b.id, billing_order=0))
    db_session.add(MovieCrew(movie_id=movie3.id, person_id=director.id, job=CrewJob.DIRECTOR))

    db_session.commit()
    invalidate_content_recommender_cache()

    return {"sci_fi": movie1, "comedy": movie2, "sci_fi_thriller": movie3}


@pytest.fixture
def registered_user(client):
    """Registers a fresh user with a unique email and returns
    (access_token, refresh_token)."""
    email = f"test.user.{uuid.uuid4().hex[:8]}@example.com"
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Test User", "password": "supersecret123"},
    )
    assert resp.status_code == 201, resp.text
    tokens = resp.json()
    return tokens["access_token"], tokens["refresh_token"]
