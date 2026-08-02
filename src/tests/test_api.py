"""
General, app-level tests: things that aren't specific to expenses or budget
calculations, but confirm the API is wired up correctly as a whole.

Run from the `backend` directory with:
    pytest
"""


def test_root_serves_the_frontend(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]


def test_swagger_docs_available(client):
    res = client.get("/docs")
    assert res.status_code == 200


def test_redoc_available(client):
    res = client.get("/redoc")
    assert res.status_code == 200


def test_openapi_schema_is_valid_json(client):
    res = client.get("/openapi.json")
    assert res.status_code == 200
    schema = res.json()
    assert schema["info"]["title"] == "Smart Expense Tracker API"


def test_openapi_schema_lists_all_required_routes(client):
    schema = client.get("/openapi.json").json()
    paths = schema["paths"]
    assert "/expenses" in paths
    assert "/expenses/{expense_id}" in paths
    assert "/totals" in paths
    assert "/categories" in paths


def test_unknown_route_returns_404(client):
    res = client.get("/this-route-does-not-exist")
    assert res.status_code == 404


def test_wrong_http_method_returns_405(client):
    # /expenses supports GET and POST, not PUT
    res = client.put("/expenses")
    assert res.status_code == 405


def test_cors_headers_present_on_api_response(client):
    res = client.get("/expenses", headers={"Origin": "http://example.com"})
    assert res.headers.get("access-control-allow-origin") == "*"
