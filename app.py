import csv
import json
import os
from collections import defaultdict
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

FILE_NAME = "expenses.csv"
FIELDS = ["date", "category", "description", "amount"]
CATEGORIES = ["Food", "Travel", "Study", "Bills", "Fun"]


def init_storage():
    """Create expenses.csv with the header row if missing."""
    if not os.path.exists(FILE_NAME) or os.path.getsize(FILE_NAME) == 0:
        with open(FILE_NAME, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()


def load_expenses():
    """Read all expenses from CSV using csv.DictReader."""
    init_storage()
    with open(FILE_NAME, mode="r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_expense(row):
    """Append a validated expense dictionary to CSV using csv.DictWriter."""
    init_storage()
    needs_newline = False
    if os.path.exists(FILE_NAME) and os.path.getsize(FILE_NAME) > 0:
        with open(FILE_NAME, mode="rb") as check_f:
            check_f.seek(-1, os.SEEK_END)
            if check_f.read(1) != b"\n":
                needs_newline = True

    with open(FILE_NAME, mode="a", newline="", encoding="utf-8") as f:
        if needs_newline:
            f.write("\n")
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writerow(row)


def compute_summary(rows):
    """Calculate category totals, grand total, and biggest single expense."""
    totals = defaultdict(float)
    grand_total = 0.0
    biggest = None
    max_amt = -1.0

    for r in rows:
        amt = float(r["amount"])
        totals[r["category"]] += amt
        grand_total += amt
        if amt > max_amt:
            max_amt = amt
            biggest = {
                "date": r["date"],
                "category": r["category"],
                "description": r["description"],
                "amount": round(amt, 2),
            }

    category_breakdown = {cat: round(totals[cat], 2) for cat in CATEGORIES}
    return {
        "category_totals": category_breakdown,
        "grand_total": round(grand_total, 2),
        "biggest_expense": biggest,
    }


class ExpenseRequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/":
            try:
                with open("index.html", "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(content)
            except FileNotFoundError:
                self.send_error(404, "index.html not found")
            return

        if parsed.path == "/api/expenses":
            params = parse_qs(parsed.query)
            category_filter = params.get("category", [""])[0].strip()
            month_filter = params.get("month", [""])[0].strip()

            all_rows = load_expenses()
            filtered = all_rows

            if category_filter and category_filter.lower() != "all":
                filtered = [
                    r for r in filtered if r["category"].lower() == category_filter.lower()
                ]
            if month_filter:
                filtered = [r for r in filtered if r["date"][:7] == month_filter]

            summary = compute_summary(all_rows)
            self._send_json(
                200,
                {
                    "expenses": list(reversed(filtered)),
                    "summary": summary,
                },
            )
            return

        self.send_error(404, "Route not found")

    def do_POST(self):
        if self.path == "/api/expenses":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length).decode("utf-8")

            try:
                data = json.loads(raw_body)
            except json.JSONDecodeError:
                self._send_json(400, {"error": "Invalid JSON payload."})
                return

            date_str = str(data.get("date", "")).strip()
            category = str(data.get("category", "")).strip().capitalize()
            description = str(data.get("description", "")).strip()
            amount_raw = data.get("amount", "")

            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                self._send_json(400, {"error": "Invalid date. Use YYYY-MM-DD format."})
                return

            if category not in CATEGORIES:
                self._send_json(400, {"error": f"Category must be one of: {', '.join(CATEGORIES)}"})
                return

            if not description:
                self._send_json(400, {"error": "Description cannot be empty."})
                return

            try:
                amount = float(amount_raw)
                if amount <= 0:
                    raise ValueError
            except (ValueError, TypeError):
                self._send_json(400, {"error": "Amount must be a positive number."})
                return

            row = {
                "date": date_str,
                "category": category,
                "description": description,
                "amount": f"{amount:.2f}",
            }
            save_expense(row)
            self._send_json(201, {"message": "Expense recorded.", "expense": row})
            return

        self.send_error(404, "Route not found")


if __name__ == "__main__":
    init_storage()
    server = HTTPServer(("127.0.0.1", 8000), ExpenseRequestHandler)
    print("Personal Expense Tracker running at http://127.0.0.1:8000")
    print("Press Ctrl+C to stop the server.")
    server.serve_forever()
