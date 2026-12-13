"""Command-line menu. Only input/output here; logic is in services.py."""
import db
import services


def show_expenses(rows):
    if not rows:
        print("  (no expenses yet)")
        return
    print(f"  {'ID':<4}{'Date':<12}{'Category':<15}{'Amount':>10}  Description")
    for r in rows:
        print(f"  {r['id']:<4}{r['expense_date']:<12}{r['category']:<15}"
              f"{r['amount']:>10.2f}  {r['description'] or ''}")


def ask_int(prompt):
    try:
        return int(input(prompt))
    except ValueError:
        raise ValueError("Please enter a whole number.")


def add_flow(conn):
    print("Categories:", ", ".join(c["name"] for c in db.list_categories(conn)))
    amount = input("Amount: ")
    category = input("Category: ")
    description = input("Description: ")
    date_text = input("Date (YYYY-MM-DD): ")
    new_id = services.add_expense(conn, amount, category, description, date_text)
    print(f"Saved expense #{new_id}.")


def edit_flow(conn):
    expense_id = ask_int("Expense id to edit: ")
    amount = input("New amount: ")
    category = input("New category: ")
    description = input("New description: ")
    date_text = input("New date (YYYY-MM-DD): ")
    services.edit_expense(conn, expense_id, amount, category, description, date_text)
    print("Updated.")


def delete_flow(conn):
    services.remove_expense(conn, ask_int("Expense id to delete: "))
    print("Deleted.")


def reports_flow(conn):
    print("\nMonthly totals")
    for month, total, count in services.monthly_report(conn):
        print(f"  {month}  {total:>10.2f}  ({count} expenses)")

    print("\nSpending by category")
    for r in db.category_totals(conn):
        print(f"  {r['category']:<15}{r['total']:>10.2f}")

    top = services.top_category(conn)
    if top:
        print(f"\nTop category: {top[0]} ({top[1]:.2f})")

    print("\nHighest single expense")
    show_expenses(db.highest_expense(conn))


def over_limit_flow(conn):
    try:
        limit = float(input("Show categories with total above: "))
    except ValueError:
        raise ValueError("Limit must be a number.")
    rows = db.categories_over(conn, limit)
    if not rows:
        print("  No category is above that limit.")
    for r in rows:
        print(f"  {r['category']:<15}{r['total']:>10.2f}")


def category_flow(conn):
    services.create_category(conn, input("New category name: "))
    print("Category added.")


MENU = """
===== EXPENSE TRACKER =====
1. Add expense        5. Reports
2. View all           6. Categories over a limit
3. Edit expense       7. Add category
4. Delete expense     0. Exit
"""


def main():
    conn = db.get_connection()
    actions = {
        "1": add_flow,
        "2": lambda c: show_expenses(db.fetch_all(c)),
        "3": edit_flow,
        "4": delete_flow,
        "5": reports_flow,
        "6": over_limit_flow,
        "7": category_flow,
    }
    while True:
        print(MENU)
        choice = input("Choose: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid option.")
            continue
        try:
            action(conn)
        except ValueError as err:
            print(f"Error: {err}")
    conn.close()


if __name__ == "__main__":
    main()
