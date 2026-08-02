"""
Tests for the expense CRUD endpoints: POST /expenses, GET /expenses,
GET /expenses/{id}, DELETE /expenses/{id}.

Run from the `backend` directory with:
    pytest
"""


# ---------------------------------------------------------------------------
# POST /expenses
# ---------------------------------------------------------------------------

def test_add_expense_returns_created_expense_with_id(client, sample_expense):
    res = client.post("/expenses", json=sample_expense)
    assert res.status_code == 201
    body = res.json()
    assert body["id"] == 1
    assert body["title"] == "Groceries"
    assert body["amount"] == 45.5
    assert body["category"] == "Food"
    assert body["date"] == "2026-07-28"


def test_add_expense_assigns_incrementing_ids(client, sample_expense):
    first = client.post("/expenses", json=sample_expense).json()
    second = client.post("/expenses", json={**sample_expense, "title": "Coffee"}).json()
    assert second["id"] == first["id"] + 1


def test_add_expense_rejects_negative_amount(client, sample_expense):
    res = client.post("/expenses", json={**sample_expense, "amount": -5})
    assert res.status_code == 422


def test_add_expense_rejects_zero_amount(client, sample_expense):
    res = client.post("/expenses", json={**sample_expense, "amount": 0})
    assert res.status_code == 422


def test_add_expense_rejects_blank_title(client, sample_expense):
    res = client.post("/expenses", json={**sample_expense, "title": "   "})
    assert res.status_code == 422


def test_add_expense_rejects_blank_category(client, sample_expense):
    res = client.post("/expenses", json={**sample_expense, "category": ""})
    assert res.status_code == 422


def test_add_expense_rejects_missing_field(client):
    incomplete = {"title": "Groceries", "amount": 10, "category": "Food"}  # no date
    res = client.post("/expenses", json=incomplete)
    assert res.status_code == 422


def test_add_expense_rejects_invalid_date_format(client, sample_expense):
    res = client.post("/expenses", json={**sample_expense, "date": "28-07-2026"})
    assert res.status_code == 422


def test_add_expense_trims_whitespace_from_title_and_category(client, sample_expense):
    res = client.post("/expenses", json={**sample_expense, "title": "  Coffee  ", "category": "  Food  "})
    assert res.status_code == 201
    body = res.json()
    assert body["title"] == "Coffee"
    assert body["category"] == "Food"


# ---------------------------------------------------------------------------
# GET /expenses
# ---------------------------------------------------------------------------

def test_list_expenses_empty_by_default(client):
    res = client.get("/expenses")
    assert res.status_code == 200
    assert res.json() == []


def test_list_expenses_returns_all_added_expenses(client, sample_expense):
    client.post("/expenses", json=sample_expense)
    client.post("/expenses", json={**sample_expense, "title": "Coffee", "category": "Drinks"})
    res = client.get("/expenses")
    assert res.status_code == 200
    assert len(res.json()) == 2


def test_list_expenses_filters_by_category_case_insensitive(client, sample_expense):
    client.post("/expenses", json={**sample_expense, "category": "Food"})
    client.post("/expenses", json={**sample_expense, "title": "Bus ticket", "category": "Transport"})

    res = client.get("/expenses", params={"category": "food"})  # lowercase on purpose
    assert res.status_code == 200
    results = res.json()
    assert len(results) == 1
    assert results[0]["category"] == "Food"


def test_list_expenses_unknown_category_returns_empty_list(client, sample_expense):
    client.post("/expenses", json=sample_expense)
    res = client.get("/expenses", params={"category": "Nonexistent"})
    assert res.status_code == 200
    assert res.json() == []


# ---------------------------------------------------------------------------
# GET /expenses/{id}
# ---------------------------------------------------------------------------

def test_get_single_expense_by_id(client, sample_expense):
    created = client.post("/expenses", json=sample_expense).json()
    res = client.get(f"/expenses/{created['id']}")
    assert res.status_code == 200
    assert res.json()["title"] == "Groceries"


def test_get_nonexistent_expense_returns_404(client):
    res = client.get("/expenses/999")
    assert res.status_code == 404


# ---------------------------------------------------------------------------
# DELETE /expenses/{id}
# ---------------------------------------------------------------------------

def test_delete_expense_removes_it(client, sample_expense):
    created = client.post("/expenses", json=sample_expense).json()
    res = client.delete(f"/expenses/{created['id']}")
    assert res.status_code == 200
    assert res.json() == {"id": created["id"], "deleted": True}

    follow_up = client.get(f"/expenses/{created['id']}")
    assert follow_up.status_code == 404


def test_delete_nonexistent_expense_returns_404(client):
    res = client.delete("/expenses/999")
    assert res.status_code == 404


def test_delete_does_not_affect_other_expenses(client, sample_expense):
    a = client.post("/expenses", json=sample_expense).json()
    b = client.post("/expenses", json={**sample_expense, "title": "Coffee"}).json()

    client.delete(f"/expenses/{a['id']}")

    res = client.get("/expenses")
    ids = [e["id"] for e in res.json()]
    assert a["id"] not in ids
    assert b["id"] in ids
