from .conftest import register_and_login


def test_register_new_user(client):
    resp = client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "supersecret"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "bob"
    assert data["email"] == "bob@example.com"
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate_username_fails(client):
    client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "supersecret"},
    )
    resp = client.post(
        "/auth/register",
        json={"username": "bob", "email": "other@example.com", "password": "supersecret"},
    )
    assert resp.status_code == 400


def test_register_duplicate_email_fails(client):
    client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "supersecret"},
    )
    resp = client.post(
        "/auth/register",
        json={"username": "someoneelse", "email": "bob@example.com", "password": "supersecret"},
    )
    assert resp.status_code == 400


def test_register_short_password_rejected(client):
    resp = client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "123"},
    )
    assert resp.status_code == 422


def test_register_invalid_email_rejected(client):
    resp = client.post(
        "/auth/register",
        json={"username": "bob", "email": "not-an-email", "password": "supersecret"},
    )
    assert resp.status_code == 422


def test_login_success(client):
    client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "supersecret"},
    )
    resp = client.post("/auth/login", json={"username": "bob", "password": "supersecret"})
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_login_wrong_password_fails(client):
    client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "supersecret"},
    )
    resp = client.post("/auth/login", json={"username": "bob", "password": "wrongpass"})
    assert resp.status_code == 401


def test_login_unknown_user_fails(client):
    resp = client.post("/auth/login", json={"username": "ghost", "password": "whatever"})
    assert resp.status_code == 401


def test_password_never_returned_in_api_responses(client):
    headers = register_and_login(client, username="carol", password="hunter2long")
    resp = client.get("/auth/me", headers=headers)
    assert resp.status_code == 200
    assert "password" not in resp.json()
    assert "hunter2long" not in resp.text


def test_protected_endpoint_requires_auth(client):
    resp = client.get("/auth/me")
    assert resp.status_code == 401


def test_protected_endpoint_rejects_bad_token(client):
    resp = client.get("/auth/me", headers={"Authorization": "Bearer not-a-real-token"})
    assert resp.status_code == 401
