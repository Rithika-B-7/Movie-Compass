def test_search_by_title(client, seed_catalog):
    resp = client.get("/api/v1/movies", params={"q": "Orbit Fracture"})
    assert resp.status_code == 200
    titles = [m["title"] for m in resp.json()["results"]]
    assert "Orbit Fracture" in titles


def test_search_by_genre(client, seed_catalog):
    resp = client.get("/api/v1/movies", params={"genre": "Comedy"})
    assert resp.status_code == 200
    titles = [m["title"] for m in resp.json()["results"]]
    assert "Laugh Track" in titles
    assert "Orbit Fracture" not in titles


def test_search_by_actor(client, seed_catalog):
    resp = client.get("/api/v1/movies", params={"actor": "Ren Osei"})
    assert resp.status_code == 200
    titles = [m["title"] for m in resp.json()["results"]]
    assert "Orbit Fracture" in titles
    assert "Laugh Track" not in titles


def test_search_by_director(client, seed_catalog):
    resp = client.get("/api/v1/movies", params={"director": "Jordan Vale"})
    assert resp.status_code == 200
    titles = [m["title"] for m in resp.json()["results"]]
    assert "Orbit Fracture" in titles
    assert "Laugh Track" in titles
    assert "Second Orbit" in titles


def test_search_min_rating_filter(client, seed_catalog):
    resp = client.get("/api/v1/movies", params={"min_rating": 8.0})
    assert resp.status_code == 200
    titles = [m["title"] for m in resp.json()["results"]]
    assert "Orbit Fracture" in titles
    assert "Laugh Track" not in titles


def test_search_max_runtime_filter(client, seed_catalog):
    resp = client.get("/api/v1/movies", params={"max_runtime_minutes": 100})
    assert resp.status_code == 200
    titles = [m["title"] for m in resp.json()["results"]]
    assert "Laugh Track" in titles
    assert "Second Orbit" not in titles


def test_movie_detail_includes_cast_crew_and_similar(client, seed_catalog):
    movie_id = seed_catalog["sci_fi"].id
    resp = client.get(f"/api/v1/movies/{movie_id}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["title"] == "Orbit Fracture"
    assert any(c["job"] == "director" for c in body["crew"])
    assert len(body["cast"]) >= 1
    similar_titles = [m["title"] for m in body["similar"]]
    assert "Second Orbit" in similar_titles


def test_movie_detail_404_for_missing_movie(client):
    resp = client.get("/api/v1/movies/999999")
    assert resp.status_code == 404


def test_movie_detail_anonymous_has_null_personalization(client, seed_catalog):
    movie_id = seed_catalog["sci_fi"].id
    resp = client.get(f"/api/v1/movies/{movie_id}")
    body = resp.json()
    assert body["in_watchlist"] is None
    assert body["user_rating"] is None
