from app.ml.assistant import parse_query


def test_parse_genre_and_runtime():
    parsed = parse_query("Suggest a comedy under 2 hours")
    assert "Comedy" in parsed.genres
    assert parsed.max_runtime_minutes == 120


def test_parse_rating_phrase():
    parsed = parse_query("Show highly rated thrillers")
    assert "Thriller" in parsed.genres
    assert parsed.min_rating == 8.0


def test_parse_mood_maps_to_genre():
    parsed = parse_query("I want something scary and spooky")
    assert "Horror" in parsed.genres
    assert parsed.matched_mood in ("scary", "spooky")


def test_parse_similar_to_extracts_title():
    parsed = parse_query("Recommend a movie similar to Orbit Fracture")
    assert parsed.similar_to_title == "Orbit Fracture"


def test_parse_year():
    parsed = parse_query("movies from 2024")
    assert parsed.year == 2024


def test_parse_recent():
    parsed = parse_query("show me the latest sci-fi movies")
    assert parsed.recent is True
    assert "Sci-Fi" in parsed.genres


def test_assistant_endpoint_genre_and_runtime(client, seed_catalog):
    resp = client.post("/api/v1/assistant/ask", json={"message": "Suggest a comedy under 100 minutes"})
    assert resp.status_code == 200
    body = resp.json()
    titles = [m["title"] for m in body["results"]]
    assert "Laugh Track" in titles


def test_assistant_endpoint_similar_to(client, seed_catalog):
    resp = client.post(
        "/api/v1/assistant/ask", json={"message": "something like Orbit Fracture"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["understood"]["matched_movie"] == "Orbit Fracture"
    titles = [m["title"] for m in body["results"]]
    assert "Second Orbit" in titles


def test_assistant_endpoint_unmatched_title(client):
    resp = client.post(
        "/api/v1/assistant/ask", json={"message": "something like Totally Fake Movie Title Xyz"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["results"] == []
    assert body["understood"]["matched"] is False


def test_assistant_endpoint_empty_message_rejected(client):
    resp = client.post("/api/v1/assistant/ask", json={"message": ""})
    assert resp.status_code == 422
