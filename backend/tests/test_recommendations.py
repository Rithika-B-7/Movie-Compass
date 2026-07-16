def _auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_recommendations_require_auth(client):
    resp = client.get("/api/v1/recommendations/for-you")
    assert resp.status_code == 401


def test_cold_start_for_new_user(client, seed_catalog, registered_user):
    access_token, _ = registered_user
    resp = client.get("/api/v1/recommendations/for-you", headers=_auth_headers(access_token))
    assert resp.status_code == 200
    body = resp.json()
    assert body["reason"] == "cold_start"
    assert len(body["results"]) > 0


def test_content_based_after_setting_favorite_genre(client, seed_catalog, registered_user):
    access_token, _ = registered_user
    client.patch(
        "/api/v1/users/me",
        json={"favorite_genres": ["Comedy"]},
        headers=_auth_headers(access_token),
    )
    resp = client.get("/api/v1/recommendations/for-you", headers=_auth_headers(access_token))
    assert resp.status_code == 200
    body = resp.json()
    assert body["reason"] == "content_based"
    titles = [m["title"] for m in body["results"]]
    assert "Laugh Track" in titles


def test_collaborative_signal_after_rating(client, seed_catalog, registered_user):
    access_token, _ = registered_user
    movie_id = seed_catalog["sci_fi"].id
    rate_resp = client.put(
        f"/api/v1/movies/{movie_id}/rating",
        json={"value": 5.0},
        headers=_auth_headers(access_token),
    )
    assert rate_resp.status_code == 200

    resp = client.get("/api/v1/recommendations/for-you", headers=_auth_headers(access_token))
    assert resp.status_code == 200
    assert len(resp.json()["results"]) > 0


def test_rating_then_unrate(client, seed_catalog, registered_user):
    access_token, _ = registered_user
    movie_id = seed_catalog["comedy"].id

    put_resp = client.put(
        f"/api/v1/movies/{movie_id}/rating",
        json={"value": 4.0},
        headers=_auth_headers(access_token),
    )
    assert put_resp.status_code == 200
    assert put_resp.json()["value"] == 4.0

    delete_resp = client.delete(
        f"/api/v1/movies/{movie_id}/rating", headers=_auth_headers(access_token)
    )
    assert delete_resp.status_code == 204

    ratings_resp = client.get("/api/v1/users/me/ratings", headers=_auth_headers(access_token))
    assert all(r["movie"]["id"] != movie_id for r in ratings_resp.json())


def test_rating_invalid_value_rejected(client, seed_catalog, registered_user):
    access_token, _ = registered_user
    movie_id = seed_catalog["comedy"].id
    resp = client.put(
        f"/api/v1/movies/{movie_id}/rating",
        json={"value": 9.0},
        headers=_auth_headers(access_token),
    )
    assert resp.status_code == 422
