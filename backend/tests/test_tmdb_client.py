"""
Tests the TMDb client's request/response handling against a fake transport
(httpx.MockTransport, built into httpx — no extra dependency, no live
network call). This verifies the client builds the right requests and
parses TMDb's documented response shape correctly; it does not verify
TMDb's real API still matches that shape today.
"""
import httpx

from app.services.tmdb_client import TMDbClient, find_official_trailer_key


def _client_with_handler(handler) -> TMDbClient:
    transport = httpx.MockTransport(handler)
    raw_client = httpx.Client(base_url="https://api.themoviedb.org/3", transport=transport)
    return TMDbClient(client=raw_client)


def test_trending_movies_parses_results():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/3/trending/movie/week"
        return httpx.Response(200, json={"results": [{"id": 1, "title": "Fake Movie"}]})

    with _client_with_handler(handler) as client:
        results = client.trending_movies()
        assert results == [{"id": 1, "title": "Fake Movie"}]


def test_movie_details_returns_raw_dict():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/3/movie/42"
        return httpx.Response(200, json={"id": 42, "title": "Answer", "runtime": 120})

    with _client_with_handler(handler) as client:
        details = client.movie_details(42)
        assert details["runtime"] == 120


def test_genre_list_builds_id_to_name_map():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"genres": [{"id": 28, "name": "Action"}, {"id": 35, "name": "Comedy"}]},
        )

    with _client_with_handler(handler) as client:
        genres = client.genre_list()
        assert genres == {28: "Action", 35: "Comedy"}


def test_auth_header_is_sent():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["auth"] = request.headers.get("authorization")
        return httpx.Response(200, json={"results": []})

    transport = httpx.MockTransport(handler)
    raw_client = httpx.Client(
        base_url="https://api.themoviedb.org/3",
        transport=transport,
        headers={"Authorization": "Bearer fake-token-for-test"},
    )
    with TMDbClient(client=raw_client) as client:
        client.popular_movies()

    # Confirms the auth header actually reaches the request — the real
    # token comes from settings.TMDB_READ_ACCESS_TOKEN in production.
    assert captured["auth"] == "Bearer fake-token-for-test"


def test_raises_on_http_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"status_message": "Invalid API key"})

    with _client_with_handler(handler) as client:
        try:
            client.popular_movies()
            assert False, "expected an HTTPStatusError"
        except httpx.HTTPStatusError as exc:
            assert exc.response.status_code == 401


def test_find_official_trailer_key_prefers_official():
    videos = [
        {"site": "YouTube", "type": "Trailer", "official": False, "key": "unofficial"},
        {"site": "YouTube", "type": "Trailer", "official": True, "key": "official"},
    ]
    assert find_official_trailer_key(videos) == "official"


def test_find_official_trailer_key_falls_back_to_teaser():
    videos = [{"site": "YouTube", "type": "Teaser", "key": "teaser-key"}]
    assert find_official_trailer_key(videos) == "teaser-key"


def test_find_official_trailer_key_returns_none_when_nothing_matches():
    assert find_official_trailer_key([]) is None
