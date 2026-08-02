"""
Pydantic models used for request validation and response shaping.
"""
import datetime as dt
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class ExpenseCreate(BaseModel):
    """Payload for creating a new expense. `id` is assigned by the server."""

    title: str = Field(..., min_length=1, max_length=120, examples=["Groceries"])
    amount: float = Field(..., gt=0, description="Must be a positive number", examples=[42.50])
    category: str = Field(..., min_length=1, max_length=50, examples=["Food"])
    date: dt.date = Field(..., description="Date the expense occurred (YYYY-MM-DD)", examples=["2026-07-31"])

    @field_validator("title", "category")
    @classmethod
    def strip_and_require_nonblank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("must not be blank")
        return v


class Expense(ExpenseCreate):
    """A stored expense, including its server-assigned id."""

    id: int


class CategoryTotal(BaseModel):
    category: str
    total: float
    count: int


class TotalsResponse(BaseModel):
    overall_total: float
    expense_count: int
    by_category: list[CategoryTotal]


class DeleteResponse(BaseModel):
    id: int
    deleted: bool
