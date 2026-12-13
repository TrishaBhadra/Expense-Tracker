"""Business logic: validation and report helpers. No SQL and no print() here."""
import math
from datetime import datetime

import db


def parse_amount(text):
    try:
        amount = float(text)
    except (TypeError, ValueError):
        raise ValueError("Amount must be a number.")
    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    return round(amount, 2)


def parse_date(text):
    try:
        return datetime.strptime(text.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
    except (AttributeError, ValueError):
        raise ValueError("Date must be in YYYY-MM-DD format, e.g. 2026-12-10.")


def add_expense(conn, amount, category_name, description, date_text):
    amount = parse_amount(amount)
    date_value = parse_date(date_text)
    category_id = db.get_category_id(conn, category_name)
    if category_id is None:
        raise ValueError(f"Unknown category '{category_name}'. Add it first.")
    return db.insert_expense(conn, amount, category_id, description.strip(), date_value)


def edit_expense(conn, expense_id, amount, category_name, description, date_text):
    amount = parse_amount(amount)
    date_value = parse_date(date_text)
    category_id = db.get_category_id(conn, category_name)
    if category_id is None:
        raise ValueError(f"Unknown category '{category_name}'.")
    if not db.update_expense(conn, expense_id, amount, category_id,
                             description.strip(), date_value):
        raise ValueError(f"No expense with id {expense_id}.")


def remove_expense(conn, expense_id):
    if not db.delete_expense(conn, expense_id):
        raise ValueError(f"No expense with id {expense_id}.")


def create_category(conn, name):
    name = name.strip()
    if not name:
        raise ValueError("Category name cannot be empty.")
    if db.get_category_id(conn, name) is not None:
        raise ValueError(f"Category '{name}' already exists.")
    return db.add_category(conn, name)


def top_category(conn):
    """Return (name, total) of the highest-spending category, or None."""
    rows = db.category_totals(conn)
    return (rows[0]["category"], rows[0]["total"]) if rows else None


def monthly_report(conn):
    return [(r["month"], r["total"], r["count"]) for r in db.monthly_totals(conn)]
