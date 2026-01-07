import csv
import sqlite3
from pathlib import Path

CSV_PATH = Path("demo_data/demo_transactions.csv")          # <-- your csv
DB_PATH  = Path("demo_data/expenses_demo.db")               # <-- output db

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# Create tables compatible with your app.py models
cur.execute("""
CREATE TABLE IF NOT EXISTS categories (
  id   INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS transactions (
  id        INTEGER PRIMARY KEY,
  date      TEXT NOT NULL,
  category  TEXT NOT NULL,
  name      TEXT NOT NULL,
  amount_kd NUMERIC NOT NULL,
  UNIQUE(date, name, amount_kd)
)
""")

def upsert_category(name: str):
    cur.execute("INSERT OR IGNORE INTO categories(name) VALUES (?)", (name,))

with open(CSV_PATH, newline="", encoding="utf-8") as f:
    r = csv.DictReader(f)
    required = {"id", "date", "category", "name", "amount_kd"}
    missing = required - set(r.fieldnames or [])
    if missing:
        raise SystemExit(f"CSV missing columns: {sorted(missing)}")

    for row in r:
        cat = row["category"].strip() or "Uncategorized"
        upsert_category(cat)

        # Keep 3 decimals in DB (your app expects Numeric(10,3))
        amt = float(row["amount_kd"])
        amt_str = f"{amt:.3f}"

        cur.execute("""
            INSERT OR IGNORE INTO transactions (id, date, category, name, amount_kd)
            VALUES (?, ?, ?, ?, ?)
        """, (
            int(row["id"]),
            row["date"].strip(),
            cat,
            row["name"].strip(),
            amt_str,
        ))

conn.commit()
conn.close()

print(f"✅ Wrote {DB_PATH} from {CSV_PATH}")