"""
Smart Expense Tracker API
--------------------------
A simple REST API for managing personal expenses.

Storage: local JSON file (data/expenses.json). No database required.

Run:
    uvicorn main:app --reload --port 8000

See README.md at the project root for full setup and usage instructions.
"""

from __future__ import annotations

import json
import uuid
from datetime import date, datetime
from pathlib import Path
from threading import Lock
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

# ---------------------------------------------------------------------------
# Storage setup
# ---------------------------------------------------------------------------

DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "expenses.json"
BUDGET_FILE = DATA_DIR / "budget.json"
DEFAULT_MONTHLY_BUDGET = 20000.0
DATA_DIR.mkdir(exist_ok=True)

_lock = Lock()  # guards read/modify/write of the JSON file

VALID_CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Entertainment",
    "Bills",
    "Health",
    "Education",
    "Travel",
    "Groceries",
    "Other",
]


def _load() -> List[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def _save(expenses: List[dict]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(expenses, f, indent=2, default=str)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class ExpenseIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    amount: float = Field(..., gt=0, description="Must be a positive number")
    category: str = Field(..., description="One of the supported categories")
    date: date
    notes: Optional[str] = Field(default="", max_length=500)

    @field_validator("category")
    @classmethod
    def category_must_be_known(cls, v: str) -> str:
        if v not in VALID_CATEGORIES:
            raise ValueError(
                f"category must be one of {VALID_CATEGORIES}"
            )
        return v

    @field_validator("title")
    @classmethod
    def title_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title cannot be blank")
        return v.strip()


class ExpenseUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    amount: Optional[float] = Field(default=None, gt=0)
    category: Optional[str] = None
    date: Optional[date] = None
    notes: Optional[str] = Field(default=None, max_length=500)

    @field_validator("category")
    @classmethod
    def category_must_be_known(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_CATEGORIES:
            raise ValueError(f"category must be one of {VALID_CATEGORIES}")
        return v


class Expense(ExpenseIn):
    id: str
    created_at: datetime


class TotalsResponse(BaseModel):
    overall_total: float
    by_category: dict
    count: int


class BudgetUpdate(BaseModel):
    amount: float = Field(..., gt=0, description="Must be a positive number")


class BudgetResponse(BaseModel):
    amount: float


# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Smart Expense Tracker API",
    description="A REST API for tracking personal expenses.",
    version="1.0.0",
)

# Allow the frontend (served from any origin/port during local dev) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api", tags=["Meta"])
def root():
    return {
        "name": "Smart Expense Tracker API",
        "docs": "/docs",
        "categories": VALID_CATEGORIES,
    }


@app.get("/api/categories", tags=["Meta"])

def get_categories():
    """Return the list of valid expense categories (used to populate dropdowns)."""
    return VALID_CATEGORIES


@app.get("/api/budget", response_model=BudgetResponse, tags=["Budget"])
def get_budget():
    """Return the saved monthly budget, or the application default."""
    with _lock:
        if not BUDGET_FILE.exists():
            return {"amount": DEFAULT_MONTHLY_BUDGET}
        try:
            with open(BUDGET_FILE, "r", encoding="utf-8") as f:
                amount = float(json.load(f)["amount"])
        except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError):
            amount = DEFAULT_MONTHLY_BUDGET
    return {"amount": amount}


@app.put("/api/budget", response_model=BudgetResponse, tags=["Budget"])
def update_budget(payload: BudgetUpdate):
    """Save the monthly budget."""
    with _lock:
        with open(BUDGET_FILE, "w", encoding="utf-8") as f:
            json.dump({"amount": round(payload.amount, 2)}, f, indent=2)
    return {"amount": round(payload.amount, 2)}


# ---------------------------------------------------------------------------
# CRUD endpoints
# ---------------------------------------------------------------------------

@app.get("/api/expenses", response_model=List[Expense], tags=["Expenses"])
def list_expenses(
    category: Optional[str] = Query(default=None, description="Filter by category"),
    start_date: Optional[date] = Query(default=None, description="Filter: from this date (inclusive)"),
    end_date: Optional[date] = Query(default=None, description="Filter: up to this date (inclusive)"),
    search: Optional[str] = Query(default=None, description="Search in title/notes"),
    sort_by: Optional[str] = Query(default="date", description="date | amount | category"),
    order: Optional[str] = Query(default="desc", description="asc | desc"),
):
    """View all expenses, with optional filtering by category / date range / search, and sorting."""
    with _lock:
        expenses = _load()

    if category:
        expenses = [e for e in expenses if e["category"].lower() == category.lower()]

    if start_date:
        expenses = [e for e in expenses if date.fromisoformat(e["date"]) >= start_date]

    if end_date:
        expenses = [e for e in expenses if date.fromisoformat(e["date"]) <= end_date]

    if search:
        s = search.lower()
        expenses = [
            e for e in expenses
            if s in e["title"].lower() or s in (e.get("notes") or "").lower()
        ]

    reverse = order == "desc"
    if sort_by == "amount":
        expenses.sort(key=lambda e: e["amount"], reverse=reverse)
    elif sort_by == "category":
        expenses.sort(key=lambda e: e["category"].lower(), reverse=reverse)
    else:  # date
        expenses.sort(key=lambda e: e["date"], reverse=reverse)

    return expenses


@app.get("/api/expenses/{expense_id}", response_model=Expense, tags=["Expenses"])
def get_expense(expense_id: str):
    with _lock:
        expenses = _load()
    for e in expenses:
        if e["id"] == expense_id:
            return e
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")


@app.post("/api/expenses", response_model=Expense, status_code=status.HTTP_201_CREATED, tags=["Expenses"])
def add_expense(payload: ExpenseIn):
    """Add a new expense."""
    new_expense = {
        "id": str(uuid.uuid4()),
        "title": payload.title,
        "amount": round(payload.amount, 2),
        "category": payload.category,
        "date": payload.date.isoformat(),
        "notes": payload.notes or "",
        "created_at": datetime.utcnow().isoformat(),
    }
    with _lock:
        expenses = _load()
        expenses.append(new_expense)
        _save(expenses)
    return new_expense


@app.put("/api/expenses/{expense_id}", response_model=Expense, tags=["Expenses"])
def update_expense(expense_id: str, payload: ExpenseUpdate):
    """Edit/update an existing expense (partial update)."""
    with _lock:
        expenses = _load()
        for e in expenses:
            if e["id"] == expense_id:
                data = payload.model_dump(exclude_unset=True)
                if "date" in data and data["date"] is not None:
                    data["date"] = data["date"].isoformat()
                e.update(data)
                _save(expenses)
                return e
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")


@app.delete("/api/expenses/{expense_id}", status_code=status.HTTP_200_OK, tags=["Expenses"])
def delete_expense(expense_id: str):
    """Delete an expense by id."""
    with _lock:
        expenses = _load()
        filtered = [e for e in expenses if e["id"] != expense_id]
        if len(filtered) == len(expenses):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Expense not found")
        _save(filtered)
    return {"message": "Expense deleted", "id": expense_id}


# ---------------------------------------------------------------------------
# Totals / analytics endpoints
# ---------------------------------------------------------------------------

@app.get("/api/totals", response_model=TotalsResponse, tags=["Analytics"])
def get_totals(
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
):
    """Calculate overall total and per-category totals (optionally within a date range)."""
    with _lock:
        expenses = _load()

    if start_date:
        expenses = [e for e in expenses if date.fromisoformat(e["date"]) >= start_date]
    if end_date:
        expenses = [e for e in expenses if date.fromisoformat(e["date"]) <= end_date]

    by_category: dict = {}
    overall = 0.0
    for e in expenses:
        overall += e["amount"]
        by_category[e["category"]] = round(by_category.get(e["category"], 0) + e["amount"], 2)

    return {
        "overall_total": round(overall, 2),
        "by_category": by_category,
        "count": len(expenses),
    }


@app.get("/api/analytics/monthly", tags=["Analytics"])
def monthly_breakdown():
    """Total spend grouped by year-month, useful for the bar chart."""
    with _lock:
        expenses = _load()
    monthly: dict = {}
    for e in expenses:
        ym = e["date"][:7]  # YYYY-MM
        monthly[ym] = round(monthly.get(ym, 0) + e["amount"], 2)
    return dict(sorted(monthly.items()))


@app.get("/api/analytics/daily", tags=["Analytics"])
def daily_breakdown():
    """Total spend grouped by day, used to power the spending heatmap."""
    with _lock:
        expenses = _load()
    daily: dict = {}
    for e in expenses:
        d = e["date"]
        daily[d] = round(daily.get(d, 0) + e["amount"], 2)
    return daily


# ---------------------------------------------------------------------------
# Serve the frontend (optional convenience: `python main.py` serves everything
# from a single FastAPI process at http://localhost:8000)
# ---------------------------------------------------------------------------

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
