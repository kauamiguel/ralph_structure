"""Expense CRUD: filters, pagination, tenancy."""

from datetime import date, datetime, timezone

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


def test_expenses_crud_flow(client: TestClient) -> None:
    _, token = _register_and_token(client, "exp@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    r = client.post("/api/v1/labels", headers=headers, json={"name": "Food"})
    assert r.status_code == 201
    label_id = r.json()["id"]

    occurred = datetime(2026, 3, 15, 12, 0, 0, tzinfo=timezone.utc)
    r = client.post(
        "/api/v1/expenses",
        headers=headers,
        json={
            "amount_minor": 1999,
            "currency": "USD",
            "occurred_at": occurred.isoformat(),
            "title": "Lunch",
            "notes": "café",
            "label_id": label_id,
        },
    )
    assert r.status_code == 201
    eid = r.json()["id"]
    assert r.json()["amount_minor"] == 1999
    assert r.json()["currency"] == "USD"
    assert r.json()["label_id"] == label_id

    r = client.get("/api/v1/expenses", headers=headers)
    assert r.status_code == 200
    assert len(r.json()) == 1

    r = client.get(f"/api/v1/expenses/{eid}", headers=headers)
    assert r.status_code == 200
    assert r.json()["title"] == "Lunch"

    r = client.patch(
        f"/api/v1/expenses/{eid}",
        headers=headers,
        json={"title": "Brunch", "label_id": None},
    )
    assert r.status_code == 200
    assert r.json()["title"] == "Brunch"
    assert r.json()["label_id"] is None

    r = client.delete(f"/api/v1/expenses/{eid}", headers=headers)
    assert r.status_code == 204

    r = client.get(f"/api/v1/expenses/{eid}", headers=headers)
    assert r.status_code == 404


def test_expense_list_filters_and_pagination(client: TestClient) -> None:
    _, token = _register_and_token(client, "filt@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    r = client.post("/api/v1/labels", headers=headers, json={"name": "A"})
    assert r.status_code == 201
    label_a = r.json()["id"]
    r = client.post("/api/v1/labels", headers=headers, json={"name": "B"})
    assert r.status_code == 201
    label_b = r.json()["id"]

    def post_exp(title: str, day: int, label: int | None) -> None:
        occurred = datetime(2026, 6, day, 10, 0, 0, tzinfo=timezone.utc)
        body = {
            "amount_minor": 100,
            "currency": "EUR",
            "occurred_at": occurred.isoformat(),
            "title": title,
        }
        if label is not None:
            body["label_id"] = label
        r = client.post("/api/v1/expenses", headers=headers, json=body)
        assert r.status_code == 201

    post_exp("e1", 1, label_a)
    post_exp("e2", 5, label_b)
    post_exp("e3", 10, None)

    r = client.get(
        "/api/v1/expenses",
        headers=headers,
        params={"from": "2026-06-01", "to": "2026-06-07"},
    )
    assert r.status_code == 200
    assert len(r.json()) == 2

    r = client.get(
        "/api/v1/expenses",
        headers=headers,
        params={"label_id": label_a},
    )
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["title"] == "e1"

    r = client.get("/api/v1/expenses", headers=headers, params={"skip": 0, "limit": 2})
    assert r.status_code == 200
    assert len(r.json()) == 2

    r = client.get("/api/v1/expenses", headers=headers, params={"skip": 2, "limit": 2})
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_expense_other_user_forbidden(client: TestClient) -> None:
    _, token_a = _register_and_token(client, "ea@example.com")
    _, token_b = _register_and_token(client, "eb@example.com")
    occurred = datetime(2026, 1, 1, tzinfo=timezone.utc)
    r = client.post(
        "/api/v1/expenses",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "amount_minor": 50,
            "currency": "USD",
            "occurred_at": occurred.isoformat(),
            "title": "Mine",
        },
    )
    eid = r.json()["id"]

    r = client.get(
        f"/api/v1/expenses/{eid}",
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert r.status_code == 403


def test_expense_invalid_label(client: TestClient) -> None:
    _, token_a = _register_and_token(client, "owner@example.com")
    _, token_b = _register_and_token(client, "other@example.com")
    r = client.post(
        "/api/v1/labels",
        headers={"Authorization": f"Bearer {token_b}"},
        json={"name": "Theirs"},
    )
    foreign_label = r.json()["id"]

    occurred = datetime(2026, 1, 1, tzinfo=timezone.utc)
    r = client.post(
        "/api/v1/expenses",
        headers={"Authorization": f"Bearer {token_a}"},
        json={
            "amount_minor": 10,
            "currency": "USD",
            "occurred_at": occurred.isoformat(),
            "title": "x",
            "label_id": foreign_label,
        },
    )
    assert r.status_code == 400
