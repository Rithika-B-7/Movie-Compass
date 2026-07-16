def test_register_returns_token_pair(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "alice@example.com", "full_name": "Alice", "password": "supersecret123"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"


def test_register_duplicate_email_rejected(client):
    payload = {"email": "dupe@example.com", "full_name": "Dupe", "password": "supersecret123"}
    first = client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 201

    second = client.post("/api/v1/auth/register", json=payload)
    assert second.status_code == 409


def test_login_wrong_password_rejected(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "bob@example.com", "full_name": "Bob", "password": "supersecret123"},
    )
    resp = client.post(
        "/api/v1/auth/login", json={"email": "bob@example.com", "password": "wrongpassword"}
    )
    assert resp.status_code == 401


def test_login_success(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "carol@example.com", "full_name": "Carol", "password": "supersecret123"},
    )
    resp = client.post(
        "/api/v1/auth/login", json={"email": "carol@example.com", "password": "supersecret123"}
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_me_requires_auth(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_me_returns_current_user(client, registered_user):
    access_token, _ = registered_user
    resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access_token}"})
    assert resp.status_code == 200
    assert resp.json()["full_name"] == "Test User"


def test_refresh_issues_new_token_pair(client, registered_user):
    _, refresh_token = registered_user
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert "refresh_token" in body


def test_refresh_rejects_garbage_token(client):
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": "not-a-real-token"})
    assert resp.status_code == 401


def test_profile_update_roundtrip(client, registered_user):
    access_token, _ = registered_user
    resp = client.patch(
        "/api/v1/users/me",
        json={"favorite_genres": ["Sci-Fi", "Thriller"]},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert resp.status_code == 200
    assert resp.json()["favorite_genres"] == ["Sci-Fi", "Thriller"]
