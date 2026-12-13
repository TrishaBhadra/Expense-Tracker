import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db        # noqa: E402
import services  # noqa: E402


@pytest.fixture
def conn():
    connection = db.get_connection(":memory:")
    yield connection
    connection.close()


def test_add_expense_saves_row(conn):
    new_id = services.add_expense(conn, "250", "Food", "Lunch", "2026-12-01")
    rows = db.fetch_all(conn)
    assert new_id == rows[0]["id"]
    assert rows[0]["amount"] == 250.0
    assert rows[0]["category"] == "Food"


@pytest.mark.parametrize("bad_amount", ["0", "-5", "abc", "nan", ""])
def test_rejects_bad_amount(conn, bad_amount):
    with pytest.raises(ValueError):
        services.add_expense(conn, bad_amount, "Food", "x", "2026-12-01")


def test_rejects_bad_date_and_unknown_category(conn):
    with pytest.raises(ValueError):
        services.add_expense(conn, "10", "Food", "x", "01-12-2026")
    with pytest.raises(ValueError):
        services.add_expense(conn, "10", "Pets", "x", "2026-12-01")


def test_monthly_report_and_top_category(conn):
    services.add_expense(conn, "100", "Food", "a", "2026-11-05")
    services.add_expense(conn, "300", "Travel", "b", "2026-11-20")
    services.add_expense(conn, "50", "Food", "c", "2026-12-02")
    assert services.monthly_report(conn) == [("2026-11", 400.0, 2), ("2026-12", 50.0, 1)]
    assert services.top_category(conn) == ("Travel", 300.0)


def test_edit_and_delete(conn):
    new_id = services.add_expense(conn, "100", "Food", "a", "2026-11-05")
    services.edit_expense(conn, new_id, "175", "Books", "b", "2026-11-06")
    row = db.fetch_all(conn)[0]
    assert (row["amount"], row["category"]) == (175.0, "Books")
    services.remove_expense(conn, new_id)
    assert db.fetch_all(conn) == []
    with pytest.raises(ValueError):
        services.remove_expense(conn, new_id)


def test_categories_over_limit_and_highest(conn):
    services.add_expense(conn, "500", "Rent", "r", "2026-12-01")
    services.add_expense(conn, "40", "Food", "f", "2026-12-02")
    over = db.categories_over(conn, 100)
    assert [r["category"] for r in over] == ["Rent"]
    assert db.highest_expense(conn)[0]["amount"] == 500.0
