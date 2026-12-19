from __future__ import annotations

import sqlite3
from typing import Any

from app.database.connection import get_connection
from app.models.expense import Expense
from app.utils.validators import validate_date_range, validate_expense_payload


_SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    category TEXT NOT NULL,
    date TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT ''
)
"""


def _prepare(connection: sqlite3.Connection) -> sqlite3.Connection:
    connection.row_factory = sqlite3.Row
    connection.execute(_SCHEMA)
    return connection


def _close(connection: sqlite3.Connection) -> None:
    connection.commit()
    connection.close()


def create_expense(payload: Any) -> dict[str, Any]:
    data = validate_expense_payload(payload)
    connection = _prepare(get_connection())
    try:
        cursor = connection.execute(
            "INSERT INTO expenses (title, amount, category, date, description) VALUES (?, ?, ?, ?, ?)",
            (data["title"], data["amount"], data["category"], data["date"], data.get("description", "")),
        )
        row = connection.execute("SELECT * FROM expenses WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return Expense.from_row(row).to_dict()
    finally:
        _close(connection)


def list_expenses(title: str | None = None, category: str | None = None,
                  start_date: str | None = None, end_date: str | None = None) -> list[dict[str, Any]]:
    validate_date_range(start_date, end_date)
    clauses, values = [], []
    if title:
        clauses.append("title LIKE ?")
        values.append(f"%{title}%")
    if category:
        clauses.append("category = ?")
        values.append(category)
    if start_date:
        clauses.append("date >= ?")
        values.append(start_date)
    if end_date:
        clauses.append("date <= ?")
        values.append(end_date)
    query = "SELECT * FROM expenses" + (" WHERE " + " AND ".join(clauses) if clauses else "") + " ORDER BY date DESC, id DESC"
    connection = _prepare(get_connection())
    try:
        return [Expense.from_row(row).to_dict() for row in connection.execute(query, values).fetchall()]
    finally:
        connection.close()


def get_expense(expense_id: int) -> dict[str, Any] | None:
    connection = _prepare(get_connection())
    try:
        row = connection.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        return Expense.from_row(row).to_dict() if row else None
    finally:
        connection.close()


def update_expense(expense_id: int, payload: Any) -> dict[str, Any] | None:
    data = validate_expense_payload(payload, partial=True)
    if not data:
        raise ValueError("At least one field is required")
    connection = _prepare(get_connection())
    try:
        assignments = ", ".join(f"{field} = ?" for field in data)
        cursor = connection.execute(f"UPDATE expenses SET {assignments} WHERE id = ?", (*data.values(), expense_id))
        if cursor.rowcount == 0:
            return None
        row = connection.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,)).fetchone()
        return Expense.from_row(row).to_dict()
    finally:
        _close(connection)


def delete_expense(expense_id: int) -> bool:
    connection = _prepare(get_connection())
    try:
        cursor = connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        return cursor.rowcount > 0
    finally:
        _close(connection)


def get_total_expenses(**filters: str | None) -> float:
    expenses = list_expenses(**filters)
    return round(sum(item["amount"] for item in expenses), 2)


def get_category_summary(**filters: str | None) -> list[dict[str, Any]]:
    expenses = list_expenses(**filters)
    totals: dict[str, float] = {}
    for expense in expenses:
        totals[expense["category"]] = totals.get(expense["category"], 0.0) + expense["amount"]
    return [{"category": category, "total": round(total, 2)} for category, total in sorted(totals.items())]
