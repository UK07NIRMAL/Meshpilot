from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_me_requires_auth_header() -> None:
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 403  # HTTPBearer with auto_error rejects a missing header


def test_me_rejects_garbage_token() -> None:
    response = client.get(
        "/api/v1/auth/me", headers={"Authorization": "Bearer not-a-real-jwt"}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "authentication_error"


def test_google_login_fails_cleanly_when_unconfigured() -> None:
    # In test/local envs without real Google OAuth credentials configured,
    # this should be a clean 401 with a helpful message, not a 500.
    response = client.get("/api/v1/auth/google/login")
    assert response.status_code in (200, 401)
    if response.status_code == 401:
        assert response.json()["error"]["code"] == "authentication_error"


def test_login_with_malformed_email_returns_422() -> None:
    response = client.post(
        "/api/v1/auth/login", json={"email": "not-an-email", "password": "whatever"}
    )
    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert "message" in body["error"]
