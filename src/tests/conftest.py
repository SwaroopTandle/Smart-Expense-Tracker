"""
Pytest configuration.

- Makes sure `backend/` is on sys.path so tests can `import main` / `import storage`
  no matter what directory pytest is invoked from.
- Provides an autouse fixture that points the shared `store` at a temporary file
  for the duration of each test, so tests never read or write the real
  data/expenses.json used by a running server.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import pytest
import storage


@pytest.fixture(autouse=True)
def isolated_store(tmp_path, monkeypatch):
    test_file = tmp_path / "expenses.json"
    monkeypatch.setattr(storage.store, "_path", test_file)
    storage.store._write({"next_id": 1, "expenses": []})
    yield


@pytest.fixture
def client():
    """A FastAPI TestClient, shared across all test modules."""
    from fastapi.testclient import TestClient
    from main import app
    return TestClient(app)


@pytest.fixture
def sample_expense():
    """A minimal valid expense payload, reused (and overridden per-field) across tests."""
    return {
        "title": "Groceries",
        "amount": 45.50,
        "category": "Food",
        "date": "2026-07-28",
    }
