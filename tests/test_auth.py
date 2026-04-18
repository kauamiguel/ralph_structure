"""Auth endpoints: register, login, /me."""

from fastapi.testclient import TestClient


def test_register_login_me_flow(client: TestClient) -> None:
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "user@example.com", "password": "hunter2secret"},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "user@example.com"
    assert "id" in body

    r = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "hunter2secret"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]
    assert r.json()["token_type"] == "bearer"

    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json() == {"id": body["id"], "email": "user@example.com"}


def test_register_duplicate_email(client: TestClient) -> None:
    payload = {"email": "dup@example.com", "password": "hunter2secret"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    r = client.post("/api/v1/auth/register", json=payload)
    assert r.status_code == 409
    err = r.json()["error"]
    assert err["code"] == "conflict"
    assert err["message"] == "Email already registered"


def test_login_invalid_credentials(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={"email": "x@example.com", "password": "correcthorse"},
    )
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "x@example.com", "password": "wrongpassword"},
    )
    assert r.status_code == 401


def test_me_requires_bearer(client: TestClient) -> None:
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401


def test_me_rejects_bad_token(client: TestClient) -> None:
    r = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert r.status_code == 401
