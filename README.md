# Book Store Management App

A simple command-line app written in Python to manage a small book store's inventory and sales.

## Features

- Add, update, delete and list books
- Search books by title or author
- Sell books (stock is reduced automatically and the sale amount is recorded)
- Sales report with total sales and current stock value
- Data saved in a local SQLite database, so records persist between runs

## Tech Used

- Python 3
- SQLite (built-in `sqlite3` module, no extra installs needed)

## How to Run

```bash
git clone https://github.com/hazfatima/bookstore-app.git
cd bookstore-app
python bookstore.py
```

## Example

```
===== Book Store =====
  1. Add book
  2. List all books
  3. Search books
  4. Update book
  5. Delete book
  6. Sell book
  7. Sales report
  0. Exit
Choose an option: 2

  ID   Title                          Author                  Price   Qty
  -----------------------------------------------------------------------
  1    Clean Code                     Robert C. Martin       450.00    10
  2    Python Crash Course            Eric Matthes           599.00     5
```

## Database Tables

| Table   | Columns                                      |
|---------|----------------------------------------------|
| `books` | id, title, author, price, quantity           |
| `sales` | id, book_id, quantity, amount, sold_at       |

## Possible Improvements

- Add a GUI (Tkinter) or web interface (Flask)
- Export reports to CSV
- Add customer records and invoices
