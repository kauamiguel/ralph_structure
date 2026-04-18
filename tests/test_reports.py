"""Spend-by-label report: sums and percentages within date window."""

from datetime import datetime, timezone

from fastapi.testclient import TestClient


def _register_and_token(client: TestClient, email: str) -> str:
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "hunter2secret"},
    )
    assert r.status_code == 201
    r = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "hunter2secret"},
    )
    assert r.status_code == 200
    return r.json()["access_token"]


def test_report_by_label_sums_and_percentages(client: TestClient) -> None:
    token = _register_and_token(client, "rep@example.com")
    headers = {"Authorization": f"Bearer {token}"}

    r = client.post("/api/v1/labels", headers=headers, json={"name": "Food", "color": "#f00"})
    assert r.status_code == 201
    food_id = r.json()["id"]
    r = client.post("/api/v1/labels", headers=headers, json={"name": "Rent"})
    assert r.status_code == 201
    rent_id = r.json()["id"]

    def post_minor(
        *,
        day: int,
        amount: int,
        label_id: int | None,
        title: str,
    ) -> None:
        occurred = datetime(2026, 4, day, 12, 0, 0, tzinfo=timezone.utc)
        body: dict = {
            "amount_minor": amount,
            "currency": "USD",
            "occurred_at": occurred.isoformat(),
            "title": title,
        }
        if label_id is not None:
            body["label_id"] = label_id
        r = client.post("/api/v1/expenses", headers=headers, json=body)
        assert r.status_code == 201

    # In window 2026-04-01 .. 2026-04-30 (totals 10_000 USD for clean percentages)
    post_minor(day=5, amount=3_000, label_id=food_id, title="a")
    post_minor(day=6, amount=6_000, label_id=rent_id, title="b")
    post_minor(day=7, amount=1_000, label_id=None, title="c")

    # Outside window — should not affect report
    post_minor(day=1, amount=99_000, label_id=food_id, title="out")

    r = client.get(
        "/api/v1/reports/by-label",
        headers=headers,
        params={"from": "2026-04-02", "to": "2026-04-30"},
    )
    assert r.status_code == 200
    rows = r.json()
    assert len(rows) == 3

    by_label = {(x["label_id"], x["label_name"]): x for x in rows}
    assert by_label[(food_id, "Food")]["total_minor"] == 3000
    assert by_label[(food_id, "Food")]["percent_of_period"] == 30.0
    assert by_label[(food_id, "Food")]["color"] == "#f00"

    assert by_label[(rent_id, "Rent")]["total_minor"] == 6000
    assert by_label[(rent_id, "Rent")]["percent_of_period"] == 60.0

    assert by_label[(None, None)]["total_minor"] == 1000
    assert by_label[(None, None)]["percent_of_period"] == 10.0


def test_report_by_label_invalid_range(client: TestClient) -> None:
    token = _register_and_token(client, "rep2@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    r = client.get(
        "/api/v1/reports/by-label",
        headers=headers,
        params={"from": "2026-06-10", "to": "2026-06-01"},
    )
    assert r.status_code == 400
