"""Label CRUD: per-user scope, uniqueness, 404/403."""

from fastapi.testclient import TestClient


def _register_and_token(client: TestClient, email: str) -> tuple[int, str]:
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "hunter2secret"},
    )
    assert r.status_code == 201
    uid = r.json()["id"]
    r = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "hunter2secret"},
    )
    assert r.status_code == 200
    return uid, r.json()["access_token"]


def test_labels_crud_flow(client: TestClient) -> None:
    _, token = _register_and_token(client, "labels@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    r = client.post(
        "/api/v1/labels",
        headers=headers,
        json={"name": "Food", "color": "#ff0000"},
    )
    assert r.status_code == 201
    lid = r.json()["id"]
    assert r.json()["name"] == "Food"
    assert r.json()["color"] == "#ff0000"

    r = client.get("/api/v1/labels", headers=headers)
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["name"] == "Food"

    r = client.get(f"/api/v1/labels/{lid}", headers=headers)
    assert r.status_code == 200
    assert r.json()["id"] == lid

    r = client.patch(
        f"/api/v1/labels/{lid}",
        headers=headers,
        json={"name": "Groceries"},
    )
    assert r.status_code == 200
    assert r.json()["name"] == "Groceries"

    r = client.delete(f"/api/v1/labels/{lid}", headers=headers)
    assert r.status_code == 204

    r = client.get(f"/api/v1/labels/{lid}", headers=headers)
    assert r.status_code == 404


def test_label_duplicate_name_conflict(client: TestClient) -> None:
    _, token = _register_and_token(client, "dup@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/api/v1/labels", headers=headers, json={"name": "A"})
    r = client.post("/api/v1/labels", headers=headers, json={"name": "A"})
    assert r.status_code == 409


def test_label_other_user_forbidden(client: TestClient) -> None:
    _, token_a = _register_and_token(client, "a@example.com")
    _, token_b = _register_and_token(client, "b@example.com")
    r = client.post(
        "/api/v1/labels",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"name": "Secret"},
    )
    other_label_id = r.json()["id"]

    r = client.get(
        f"/api/v1/labels/{other_label_id}",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert r.status_code == 403


def test_label_not_found(client: TestClient) -> None:
    _, token = _register_and_token(client, "nf@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    r = client.get("/api/v1/labels/99999", headers=headers)
    assert r.status_code == 404
