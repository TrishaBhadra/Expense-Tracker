"""Database layer: every SQL statement in the project lives here."""
import sqlite3
from pathlib import Path

SCHEMA_FILE = Path(__file__).parent / "schema.sql"


def get_connection(path="expenses.db"):
    """Open a connection and make sure the tables exist."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA_FILE.read_text())
    return conn


# ---------- categories ----------
def list_categories(conn):
    return conn.execute("SELECT id, name FROM categories ORDER BY name").fetchall()


def get_category_id(conn, name):
    row = conn.execute(
        "SELECT id FROM categories WHERE LOWER(name) = LOWER(?)", (name,)
    ).fetchone()
    return row["id"] if row else None


def add_category(conn, name):
    cur = conn.execute("INSERT INTO categories (name) VALUES (?)", (name,))
    conn.commit()
    return cur.lastrowid


# ---------- CRUD on expenses (always parameterized: ? placeholders) ----------
def insert_expense(conn, amount, category_id, description, expense_date):
    cur = conn.execute(
        "INSERT INTO expenses (amount, category_id, description, expense_date) "
        "VALUES (?, ?, ?, ?)",
        (amount, category_id, description, expense_date),
    )
    conn.commit()
    return cur.lastrowid


def update_expense(conn, expense_id, amount, category_id, description, expense_date):
    cur = conn.execute(
        "UPDATE expenses SET amount = ?, category_id = ?, description = ?, "
        "expense_date = ? WHERE id = ?",
        (amount, category_id, description, expense_date, expense_id),
    )
    conn.commit()
    return cur.rowcount > 0


def delete_expense(conn, expense_id):
    cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    return cur.rowcount > 0


def fetch_all(conn):
    """JOIN: expense rows together with their category name."""
    return conn.execute(
        "SELECT e.id, e.expense_date, c.name AS category, e.amount, e.description "
        "FROM expenses e "
        "JOIN categories c ON c.id = e.category_id "
        "ORDER BY e.expense_date DESC, e.id DESC"
    ).fetchall()


# ---------- reports (the SQL practice) ----------
def monthly_totals(conn):
    """GROUP BY month."""
    return conn.execute(
        "SELECT strftime('%Y-%m', expense_date) AS month, "
        "       SUM(amount) AS total, COUNT(*) AS count "
        "FROM expenses "
        "GROUP BY month "
        "ORDER BY month"
    ).fetchall()


def category_totals(conn, month=None):
    """JOIN + GROUP BY + ORDER BY, optionally filtered by month (YYYY-MM)."""
    sql = (
        "SELECT c.name AS category, SUM(e.amount) AS total, COUNT(*) AS count "
        "FROM expenses e JOIN categories c ON c.id = e.category_id "
    )
    params = []
    if month:
        sql += "WHERE strftime('%Y-%m', e.expense_date) = ? "
        params.append(month)
    sql += "GROUP BY c.name ORDER BY total DESC"
    return conn.execute(sql, params).fetchall()


def categories_over(conn, limit):
    """HAVING: categories whose total is above a limit."""
    return conn.execute(
        "SELECT c.name AS category, SUM(e.amount) AS total "
        "FROM expenses e JOIN categories c ON c.id = e.category_id "
        "GROUP BY c.name "
        "HAVING SUM(e.amount) > ? "
        "ORDER BY total DESC",
        (limit,),
    ).fetchall()


def highest_expense(conn):
    """Subquery: the row(s) with the maximum amount."""
    return conn.execute(
        "SELECT e.id, e.expense_date, c.name AS category, e.amount, e.description "
        "FROM expenses e JOIN categories c ON c.id = e.category_id "
        "WHERE e.amount = (SELECT MAX(amount) FROM expenses)"
    ).fetchall()
