"""Consistent error JSON for validation and HTTPException paths."""

from fastapi.testclient import TestClient


def test_validation_error_shape(client: TestClient) -> None:
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "password": "short"},
    )
    assert r.status_code == 422
    body = r.json()
    assert "error" in body
    assert body["error"]["code"] == "validation_error"
    assert body["error"]["message"] == "Invalid request"
    assert isinstance(body["error"]["details"], list)
    assert len(body["error"]["details"]) >= 1


def test_http_error_shape_duplicate_email(client: TestClient) -> None:
    payload = {"email": "e@example.com", "password": "hunter2secret"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    r = client.post("/api/v1/auth/register", json=payload)
    assert r.status_code == 409
    err = r.json()["error"]
    assert err["code"] == "conflict"
    assert err["message"] == "Email already registered"


def test_unauthorized_error_shape(client: TestClient) -> None:
    client.post(
        "/api/v1/auth/register",
        json={"email": "u@example.com", "password": "hunter2secret"},
    )
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "u@example.com", "password": "wrong"},
    )
    assert r.status_code == 401
    err = r.json()["error"]
    assert err["code"] == "unauthorized"
    assert err["message"] == "Incorrect email or password"
