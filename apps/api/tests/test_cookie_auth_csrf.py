"""
HttpOnly cookie sessions + double-submit CSRF (app/api/csrf.py).

Covers: login sets both cookies (access HttpOnly), cookie-only GET /me
authenticates, cookie-authenticated mutations require the CSRF header,
Bearer mutations are exempt, logout revokes + clears cookies.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.persistence.mongodb import Collections
from app.security.security import hash_password

USER_ID = "64ee39d09c6292376e191981"


def _user_doc():
    return {
        "_id": USER_ID,
        "email": "test@example.com",
        "hashed_password": hash_password("StrongPass123!"),
        "full_name": "Test User",
        "is_active": True,
        "created_at": "2026-08-27T10:00:00Z",
    }


def _mock_collections():
    users = MagicMock()
    users.find_one = AsyncMock(return_value=_user_doc())
    failed = MagicMock()
    failed.find_one = AsyncMock(return_value=None)
    failed.update_one = AsyncMock()
    failed.delete_one = AsyncMock()
    failed.create_index = AsyncMock()
    revoked = MagicMock()
    revoked.find_one = AsyncMock(return_value=None)
    revoked.insert_one = AsyncMock()
    mapping = {
        Collections.USERS: users,
        "failed_logins": failed,
        Collections.REVOKED_TOKENS: revoked,
    }
    return lambda name: mapping.get(name, users)


@pytest.fixture
def cookie_client(monkeypatch):
    # The shared slowapi login bucket (5/min per client) is consumed by
    # earlier auth tests in a full-suite run; disable it for cookie setup.
    from app.api.v1 import auth as auth_module

    monkeypatch.setattr(auth_module._auth_limiter, "enabled", False)
    client = TestClient(app)
    with (
        patch("app.persistence.mongodb.connect_db"),
        patch("app.persistence.mongodb.create_indexes"),
        patch("app.persistence.mongodb.health_check", return_value=True),
        patch("app.services.auth_service.get_collection", side_effect=_mock_collections()),
        patch("app.api.deps.get_collection", side_effect=_mock_collections()),
    ):
        response = client.post(
            "/api/v1/auth/login", json={"email": "test@example.com", "password": "StrongPass123!"}
        )
        assert response.status_code == 200, response.text
        yield client, response


def test_login_sets_httponly_access_and_csrf_cookies(cookie_client):
    client, response = cookie_client
    set_cookie = "; ".join(response.headers.get_list("set-cookie"))
    assert "citelatch_access=" in set_cookie
    assert "citelatch_csrf=" in set_cookie
    access = response.cookies.get("citelatch_access")
    assert access and access == response.json()["access_token"]
    # Access cookie must be HttpOnly (JS cannot read it); CSRF cookie must
    # NOT be HttpOnly (JS reads it to echo the header).
    access_line = next(
        line
        for line in response.headers.get_list("set-cookie")
        if line.startswith("citelatch_access=")
    )
    csrf_line = next(
        line
        for line in response.headers.get_list("set-cookie")
        if line.startswith("citelatch_csrf=")
    )
    assert "HttpOnly" in access_line
    assert "HttpOnly" not in csrf_line
    assert client.cookies.get("citelatch_access") == access


def test_me_authenticates_via_cookie_without_bearer(cookie_client):
    client, _ = cookie_client
    response = client.get("/api/v1/auth/me")  # no Authorization header
    assert response.status_code == 200, response.text
    assert response.json()["email"] == "test@example.com"


def test_cookie_mutation_without_csrf_header_is_403(cookie_client):
    client, _ = cookie_client
    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "CSRF_FAILED"


def test_cookie_mutation_with_csrf_header_succeeds_and_clears_cookies(cookie_client):
    client, _ = cookie_client
    csrf = client.cookies.get("citelatch_csrf")
    assert csrf
    response = client.post("/api/v1/auth/logout", headers={"x-csrf-token": csrf})
    assert response.status_code == 204, response.text
    set_cookie = "; ".join(response.headers.get_list("set-cookie"))
    assert "citelatch_access=" in set_cookie


def test_bearer_mutation_is_csrf_exempt(cookie_client):
    _client, login_response = cookie_client
    token = login_response.json()["access_token"]
    fresh = TestClient(app)
    # No cookies at all on this client — pure Bearer, no CSRF header.
    with (
        patch("app.services.auth_service.get_collection", side_effect=_mock_collections()),
        patch("app.api.deps.get_collection", side_effect=_mock_collections()),
    ):
        response = fresh.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 204, response.text
