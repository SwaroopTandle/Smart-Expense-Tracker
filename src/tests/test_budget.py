"""
Tests for the budget/summary endpoints: GET /totals and GET /categories.
These cover the "calculate total expenses (overall and by category)" part
of the assignment.

Run from the `backend` directory with:
    pytest
"""


# ---------------------------------------------------------------------------
# GET /totals
# ---------------------------------------------------------------------------

def test_totals_with_no_expenses(client):
    res = client.get("/totals")
    assert res.status_code == 200
    assert res.json() == {"overall_total": 0, "expense_count": 0, "by_category": []}


def test_totals_overall_and_by_category(client):
    client.post("/expenses", json={"title": "Groceries", "amount": 45.50, "category": "Food", "date": "2026-07-28"})
    client.post("/expenses", json={"title": "Lunch", "amount": 12.50, "category": "Food", "date": "2026-07-29"})
    client.post("/expenses", json={"title": "Bus ticket", "amount": 20.00, "category": "Transport", "date": "2026-07-27"})

    res = client.get("/totals")
    assert res.status_code == 200
    body = res.json()

    assert body["overall_total"] == 78.0
    assert body["expense_count"] == 3

    by_category = {c["category"]: c for c in body["by_category"]}
    assert by_category["Food"]["total"] == 58.0
    assert by_category["Food"]["count"] == 2
    assert by_category["Transport"]["total"] == 20.0
    assert by_category["Transport"]["count"] == 1


def test_totals_by_category_sorted_highest_first(client):
    client.post("/expenses", json={"title": "Coffee", "amount": 5, "category": "Small", "date": "2026-07-28"})
    client.post("/expenses", json={"title": "Rent", "amount": 15000, "category": "Big", "date": "2026-07-01"})
    client.post("/expenses", json={"title": "Snack", "amount": 50, "category": "Medium", "date": "2026-07-15"})

    res = client.get("/totals")
    categories_in_order = [c["category"] for c in res.json()["by_category"]]
    assert categories_in_order == ["Big", "Medium", "Small"]


def test_totals_reflects_deletion(client, sample_expense):
    a = client.post("/expenses", json=sample_expense).json()
    client.post("/expenses", json={**sample_expense, "title": "Coffee", "amount": 4.5})

    client.delete(f"/expenses/{a['id']}")

    res = client.get("/totals")
    assert res.json()["overall_total"] == 4.5
    assert res.json()["expense_count"] == 1


def test_totals_rounds_to_two_decimal_places(client):
    client.post("/expenses", json={"title": "A", "amount": 10.111, "category": "Misc", "date": "2026-07-01"})
    client.post("/expenses", json={"title": "B", "amount": 10.112, "category": "Misc", "date": "2026-07-02"})

    res = client.get("/totals")
    # 10.111 + 10.112 = 20.223 -> each amount is rounded to 2dp on save (10.11 + 10.11 = 20.22)
    assert res.json()["overall_total"] == 20.22


# ---------------------------------------------------------------------------
# GET /categories
# ---------------------------------------------------------------------------

def test_categories_empty_by_default(client):
    res = client.get("/categories")
    assert res.status_code == 200
    assert res.json() == []


def test_categories_are_distinct_and_sorted(client, sample_expense):
    client.post("/expenses", json={**sample_expense, "category": "Transport"})
    client.post("/expenses", json={**sample_expense, "category": "Food"})
    client.post("/expenses", json={**sample_expense, "category": "Food"})  # duplicate on purpose

    res = client.get("/categories")
    assert res.status_code == 200
    assert res.json() == ["Food", "Transport"]


def test_categories_updates_after_deleting_only_expense_in_a_category(client, sample_expense):
    a = client.post("/expenses", json={**sample_expense, "category": "OnlyOne"}).json()
    client.post("/expenses", json={**sample_expense, "category": "Food"})

    client.delete(f"/expenses/{a['id']}")

    res = client.get("/categories")
    assert res.json() == ["Food"]
