def _auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_watchlist_requires_auth(client):
    resp = client.get("/api/v1/watchlist")
    assert resp.status_code == 401


def test_add_list_remove_watchlist(client, seed_catalog, registered_user):
    access_token, _ = registered_user
    movie_id = seed_catalog["sci_fi"].id

    add_resp = client.put(f"/api/v1/watchlist/{movie_id}", headers=_auth_headers(access_token))
    assert add_resp.status_code == 204

    list_resp = client.get("/api/v1/watchlist", headers=_auth_headers(access_token))
    assert list_resp.status_code == 200
    assert any(m["id"] == movie_id for m in list_resp.json())

    detail_resp = client.get(f"/api/v1/movies/{movie_id}", headers=_auth_headers(access_token))
    assert detail_resp.json()["in_watchlist"] is True

    remove_resp = client.delete(f"/api/v1/watchlist/{movie_id}", headers=_auth_headers(access_token))
    assert remove_resp.status_code == 204

    list_after = client.get("/api/v1/watchlist", headers=_auth_headers(access_token))
    assert all(m["id"] != movie_id for m in list_after.json())


def test_add_to_watchlist_is_idempotent(client, seed_catalog, registered_user):
    access_token, _ = registered_user
    movie_id = seed_catalog["comedy"].id

    first = client.put(f"/api/v1/watchlist/{movie_id}", headers=_auth_headers(access_token))
    second = client.put(f"/api/v1/watchlist/{movie_id}", headers=_auth_headers(access_token))
    assert first.status_code == 204
    assert second.status_code == 204

    list_resp = client.get("/api/v1/watchlist", headers=_auth_headers(access_token))
    matching = [m for m in list_resp.json() if m["id"] == movie_id]
    assert len(matching) == 1


def test_watchlist_nonexistent_movie_404(client, registered_user):
    access_token, _ = registered_user
    resp = client.put("/api/v1/watchlist/999999", headers=_auth_headers(access_token))
    assert resp.status_code == 404


def test_dashboard_reflects_watchlist_and_ratings(client, seed_catalog, registered_user):
    access_token, _ = registered_user
    movie_id = seed_catalog["sci_fi"].id

    client.put(f"/api/v1/watchlist/{movie_id}", headers=_auth_headers(access_token))
    client.put(
        f"/api/v1/movies/{movie_id}/rating",
        json={"value": 4.5},
        headers=_auth_headers(access_token),
    )

    resp = client.get("/api/v1/users/me/dashboard", headers=_auth_headers(access_token))
    assert resp.status_code == 200
    body = resp.json()
    assert body["watchlist_count"] == 1
    assert body["ratings_count"] == 1
    assert any(g["genre"] == "Sci-Fi" for g in body["top_rated_genres"])
