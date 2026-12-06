Personal Expense Tracker with CSV

A persistent personal expense tracking application built with Python 3.12 and standard library modules (csv, datetime, collections, http.server, json, os). Developed for InternCircle Online Internship — Project 03 (Python Programming).

The application provides both a clean Web Dashboard (app.py + index.html) and a Command-Line Interface (expense_tracker.py), both reading from and writing to the same expenses.csv ledger.

Features

Persistent CSV Storage (expenses.csv): Automatically creates expenses.csv with the header date,category,description,amount if missing, preserving all entries across restarts.

Input Validation:

Enforces strict YYYY-MM-DD date validation using datetime.strptime.

Validates predefined categories (Food, Travel, Study, Bills, Fun).

Validates positive numeric amounts (float() > 0) and formats values to two decimal places.

View & Filter Records:

Displays expenses in a structured table.

Filters entries dynamically by Category or by Month (YYYY-MM).

Summary Statistics:

Computes spending totals per category, the overall Grand Total, and highlights the Biggest Single Expense.

Project Structure

EXP-TRACKER/
├── app.py               # Python HTTP server & CSV REST API (/api/expenses)
├── index.html           # Minimal Slate & Teal web dashboard UI
├── expense_tracker.py   # Standalone interactive CLI menu application
├── expenses.csv         # Persistent CSV dataset (10+ multi-month records)
└── README.md            # Project documentation


Prerequisites

Python 3.10 or newer (tested on Python 3.12)

Zero external third-party packages required—uses only the Python Standard Library.

How to Run

Option 1: Web Dashboard (Recommended)

Open a terminal (PowerShell, Command Prompt, or Bash) inside the project directory:

cd "B:\project workshop\EXPENSE TRACKER"


Start the Python server:

python app.py


Open your browser and navigate to:

http://127.0.0.1:8000


Use the Add Expense form to record new entries, filter by category or month (YYYY-MM), and inspect live category breakdown bars. Press Ctrl + C in the terminal to stop the server.

Option 2: Command-Line Interface (CLI)

Run the terminal menu script:

python expense_tracker.py


Follow the interactive prompts:

1 — Add Expense

2 — View All Expenses

3 — Filter Expenses (by Category or YYYY-MM Month)

4 — Summary (Category totals, Grand Total, Biggest Single Expense)

5 — Quit

CSV File Structure (expenses.csv)

Every record is stored with four comma-separated fields:

date,category,description,amount
2026-10-02,Food,Lunch at campus canteen,140.00
2026-10-05,Travel,Metro card recharge,300.00
2026-10-09,Study,Python reference book,550.00
2026-10-14,Bills,Mobile data pack,299.00
2026-10-21,Fun,Weekend movie ticket,380.00


Problem Fixed During Development

CSV Append Line-Concatenation & Windows Newline Handling: When expenses.csv did not end with a trailing newline character (\n), appending a new expense via csv.DictWriter concatenated the new row directly onto the end of the previous row (210.002026-12-06), triggering a ValueError during float() conversion. This was fixed by checking the last byte of expenses.csv before appending—writing \n if missing—and opening all CSV files with newline="" and encoding="utf-8" to prevent blank rows on Windows.
