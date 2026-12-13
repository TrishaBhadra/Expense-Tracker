-- Expense Tracker schema (SQLite)

CREATE TABLE IF NOT EXISTS categories (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS expenses (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    amount       REAL    NOT NULL CHECK (amount > 0),
    category_id  INTEGER NOT NULL,
    description  TEXT,
    expense_date TEXT    NOT NULL,            -- stored as YYYY-MM-DD
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses(expense_date);

INSERT OR IGNORE INTO categories (name) VALUES
    ('Food'), ('Travel'), ('Books'), ('Rent'), ('Entertainment'), ('Other');
