from datetime import datetime, timedelta, timezone

from .conftest import register_and_login


# ---------- Basic shortening ----------

def test_create_short_url_anonymous(client):
    resp = client.post("/urls", json={"original_url": "https://example.com/very/long/path"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["original_url"].startswith("https://example.com")
    assert len(data["short_code"]) == 6
    assert data["visit_count"] == 0
    assert data["is_custom_alias"] is False


def test_invalid_url_rejected(client):
    resp = client.post("/urls", json={"original_url": "not-a-valid-url"})
    assert resp.status_code == 422


def test_missing_url_rejected(client):
    resp = client.post("/urls", json={})
    assert resp.status_code == 422


def test_redirect_works_and_counts_visits(client):
    create = client.post("/urls", json={"original_url": "https://example.com/page"})
    short_code = create.json()["short_code"]

    resp = client.get(f"/{short_code}", follow_redirects=False)
    assert resp.status_code in (302, 307)
    assert resp.headers["location"] == "https://example.com/page"

    # Visit again and check the counter via stats (need to be the owner to
    # check stats, so create it as a logged-in user instead).
    headers = register_and_login(client, username="dana")
    create2 = client.post(
        "/urls", json={"original_url": "https://example.com/page2"}, headers=headers
    )
    code2 = create2.json()["short_code"]
    client.get(f"/{code2}", follow_redirects=False)
    client.get(f"/{code2}", follow_redirects=False)

    stats = client.get(f"/urls/{code2}/stats", headers=headers)
    assert stats.json()["visit_count"] == 2


def test_redirect_unknown_code_404(client):
    resp = client.get("/xxxxxx", follow_redirects=False)
    assert resp.status_code == 404


# ---------- Custom aliases ----------

def test_create_url_with_custom_alias(client):
    headers = register_and_login(client, username="erin")
    resp = client.post(
        "/urls",
        json={"original_url": "https://example.com", "custom_alias": "my-link"},
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["short_code"] == "my-link"
    assert data["is_custom_alias"] is True


def test_custom_alias_must_be_unique(client):
    headers = register_and_login(client, username="frank")
    client.post(
        "/urls",
        json={"original_url": "https://example.com/a", "custom_alias": "taken"},
        headers=headers,
    )
    resp = client.post(
        "/urls",
        json={"original_url": "https://example.com/b", "custom_alias": "taken"},
        headers=headers,
    )
    assert resp.status_code == 409


def test_custom_alias_invalid_characters_rejected(client):
    headers = register_and_login(client, username="george")
    resp = client.post(
        "/urls",
        json={"original_url": "https://example.com", "custom_alias": "bad alias!"},
        headers=headers,
    )
    assert resp.status_code == 422


# ---------- Ownership / authorization ----------

def test_list_urls_requires_auth(client):
    resp = client.get("/urls")
    assert resp.status_code == 401


def test_user_only_sees_own_urls(client):
    headers_a = register_and_login(client, username="alice2")
    headers_b = register_and_login(client, username="bob2")

    client.post("/urls", json={"original_url": "https://a.com"}, headers=headers_a)
    client.post("/urls", json={"original_url": "https://b.com"}, headers=headers_b)

    resp_a = client.get("/urls", headers=headers_a)
    urls_a = resp_a.json()
    assert len(urls_a) == 1
    assert urls_a[0]["original_url"].startswith("https://a.com")


def test_user_cannot_delete_others_url(client):
    headers_a = register_and_login(client, username="alice3")
    headers_b = register_and_login(client, username="bob3")

    create = client.post(
        "/urls", json={"original_url": "https://a.com"}, headers=headers_a
    )
    short_code = create.json()["short_code"]

    resp = client.delete(f"/urls/{short_code}", headers=headers_b)
    assert resp.status_code == 403


def test_owner_can_delete_own_url(client):
    headers = register_and_login(client, username="henry")
    create = client.post(
        "/urls", json={"original_url": "https://a.com"}, headers=headers
    )
    short_code = create.json()["short_code"]

    resp = client.delete(f"/urls/{short_code}", headers=headers)
    assert resp.status_code == 204

    # It should really be gone now.
    resp2 = client.get(f"/{short_code}", follow_redirects=False)
    assert resp2.status_code == 404


def test_user_cannot_view_stats_of_others_url(client):
    headers_a = register_and_login(client, username="alice4")
    headers_b = register_and_login(client, username="bob4")

    create = client.post(
        "/urls", json={"original_url": "https://a.com"}, headers=headers_a
    )
    short_code = create.json()["short_code"]

    resp = client.get(f"/urls/{short_code}/stats", headers=headers_b)
    assert resp.status_code == 403


# ---------- Expiration ----------

def test_expired_url_returns_410(client):
    headers = register_and_login(client, username="ivy")
    past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    create = client.post(
        "/urls",
        json={"original_url": "https://example.com", "expires_at": past},
        headers=headers,
    )
    short_code = create.json()["short_code"]

    resp = client.get(f"/{short_code}", follow_redirects=False)
    assert resp.status_code == 410


def test_future_expiry_still_redirects(client):
    headers = register_and_login(client, username="jack")
    future = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    create = client.post(
        "/urls",
        json={"original_url": "https://example.com", "expires_at": future},
        headers=headers,
    )
    short_code = create.json()["short_code"]

    resp = client.get(f"/{short_code}", follow_redirects=False)
    assert resp.status_code in (302, 307)
