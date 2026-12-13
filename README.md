# Expense Tracker (Python + SQL)

A command-line app that stores expenses in SQLite and produces reports with SQL queries.

## Features
- Add, view, edit and delete expenses
- Categories (preloaded, and you can add your own)
- Reports: monthly totals, spending by category, top category, highest single expense
- Find categories whose total is above a limit
- Input validation (amount, date format, unknown category)

## SQL used
| Need | Technique |
|---|---|
| Expenses with category names | `JOIN` |
| Monthly totals | `GROUP BY strftime('%Y-%m', date)` |
| Category totals, largest first | `JOIN` + `GROUP BY` + `ORDER BY` |
| Categories above a limit | `HAVING SUM(amount) > ?` |
| Highest expense | subquery with `MAX(amount)` |

All queries use `?` placeholders, so user input is never joined into SQL text.

## Structure
```
app.py        menu and input/output
services.py   validation and report logic
db.py         all SQL statements
schema.sql    tables, index, starter categories
tests/        pytest tests
```

## Run it
```bash
python app.py
```

## Run the tests
```bash
pip install -r requirements.txt
pytest
```

## Database design
- `categories(id, name UNIQUE)`
- `expenses(id, amount CHECK > 0, category_id FK, description, expense_date)`
- Index on `expense_date` for faster month reports
