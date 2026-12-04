"""
Simple Book Store Management App
--------------------------------
A command-line app to maintain book records, stock and sales.
Data is stored in a local SQLite database (bookstore.db).

Run:  python bookstore.py
"""

import sqlite3
from datetime import datetime

DB_FILE = "bookstore.db"


# ---------- Database setup ----------

def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                title    TEXT NOT NULL,
                author   TEXT NOT NULL,
                price    REAL NOT NULL CHECK (price >= 0),
                quantity INTEGER NOT NULL CHECK (quantity >= 0)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id   INTEGER NOT NULL,
                quantity  INTEGER NOT NULL,
                amount    REAL NOT NULL,
                sold_at   TEXT NOT NULL,
                FOREIGN KEY (book_id) REFERENCES books (id)
            )
        """)


# ---------- Input helpers ----------

def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  Value cannot be empty.")


def ask_number(prompt, cast=float, minimum=0):
    while True:
        try:
            value = cast(input(prompt).strip())
            if value < minimum:
                print(f"  Must be at least {minimum}.")
                continue
            return value
        except ValueError:
            print("  Please enter a valid number.")


def print_books(rows):
    if not rows:
        print("\n  No books found.")
        return
    print(f"\n  {'ID':<4} {'Title':<30} {'Author':<20} {'Price':>8} {'Qty':>5}")
    print("  " + "-" * 71)
    for b in rows:
        print(f"  {b['id']:<4} {b['title'][:30]:<30} {b['author'][:20]:<20} "
              f"{b['price']:>8.2f} {b['quantity']:>5}")


def get_book(book_id):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()


# ---------- Features ----------

def add_book():
    print("\n--- Add Book ---")
    title = ask_text("Title: ")
    author = ask_text("Author: ")
    price = ask_number("Price: ")
    quantity = ask_number("Quantity: ", cast=int)
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO books (title, author, price, quantity) VALUES (?, ?, ?, ?)",
            (title, author, price, quantity),
        )
    print(f"  '{title}' added.")


def list_books():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM books ORDER BY title").fetchall()
    print_books(rows)


def search_books():
    term = ask_text("\nSearch by title or author: ")
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ? ORDER BY title",
            (f"%{term}%", f"%{term}%"),
        ).fetchall()
    print_books(rows)


def update_book():
    book_id = ask_number("\nBook ID to update: ", cast=int, minimum=1)
    book = get_book(book_id)
    if not book:
        print("  Book not found.")
        return
    print("  Press Enter to keep the current value.")
    title = input(f"  Title [{book['title']}]: ").strip() or book["title"]
    author = input(f"  Author [{book['author']}]: ").strip() or book["author"]
    price_in = input(f"  Price [{book['price']}]: ").strip()
    qty_in = input(f"  Quantity [{book['quantity']}]: ").strip()
    try:
        price = float(price_in) if price_in else book["price"]
        quantity = int(qty_in) if qty_in else book["quantity"]
        if price < 0 or quantity < 0:
            raise ValueError
    except ValueError:
        print("  Invalid price or quantity. Update cancelled.")
        return
    with get_connection() as conn:
        conn.execute(
            "UPDATE books SET title = ?, author = ?, price = ?, quantity = ? WHERE id = ?",
            (title, author, price, quantity, book_id),
        )
    print("  Book updated.")


def delete_book():
    book_id = ask_number("\nBook ID to delete: ", cast=int, minimum=1)
    book = get_book(book_id)
    if not book:
        print("  Book not found.")
        return
    confirm = input(f"  Delete '{book['title']}'? (y/n): ").strip().lower()
    if confirm == "y":
        with get_connection() as conn:
            conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
        print("  Book deleted.")
    else:
        print("  Cancelled.")


def sell_book():
    book_id = ask_number("\nBook ID to sell: ", cast=int, minimum=1)
    book = get_book(book_id)
    if not book:
        print("  Book not found.")
        return
    quantity = ask_number(f"  Quantity (in stock: {book['quantity']}): ", cast=int, minimum=1)
    if quantity > book["quantity"]:
        print("  Not enough stock.")
        return
    amount = round(quantity * book["price"], 2)
    with get_connection() as conn:
        conn.execute("UPDATE books SET quantity = quantity - ? WHERE id = ?",
                     (quantity, book_id))
        conn.execute(
            "INSERT INTO sales (book_id, quantity, amount, sold_at) VALUES (?, ?, ?, ?)",
            (book_id, quantity, amount, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
    print(f"  Sold {quantity} x '{book['title']}'. Amount: {amount:.2f}")


def sales_report():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT s.sold_at, COALESCE(b.title, '(deleted book)') AS title,
                   s.quantity, s.amount
            FROM sales s LEFT JOIN books b ON b.id = s.book_id
            ORDER BY s.sold_at
        """).fetchall()
        stock_value = conn.execute(
            "SELECT COALESCE(SUM(price * quantity), 0) FROM books"
        ).fetchone()[0]

    print("\n--- Sales Report ---")
    if not rows:
        print("  No sales yet.")
    else:
        print(f"  {'Date':<17} {'Title':<30} {'Qty':>5} {'Amount':>10}")
        print("  " + "-" * 65)
        for r in rows:
            print(f"  {r['sold_at']:<17} {r['title'][:30]:<30} "
                  f"{r['quantity']:>5} {r['amount']:>10.2f}")
        total = sum(r["amount"] for r in rows)
        print("  " + "-" * 65)
        print(f"  {'Total sales:':<54} {total:>10.2f}")
    print(f"  Current stock value: {stock_value:.2f}")


# ---------- Main menu ----------

MENU = {
    "1": ("Add book", add_book),
    "2": ("List all books", list_books),
    "3": ("Search books", search_books),
    "4": ("Update book", update_book),
    "5": ("Delete book", delete_book),
    "6": ("Sell book", sell_book),
    "7": ("Sales report", sales_report),
}


def main():
    init_db()
    while True:
        print("\n===== Book Store =====")
        for key, (label, _) in MENU.items():
            print(f"  {key}. {label}")
        print("  0. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        if choice in MENU:
            MENU[choice][1]()
        else:
            print("  Invalid choice.")


if __name__ == "__main__":
    main()
