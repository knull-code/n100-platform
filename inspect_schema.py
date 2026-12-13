"""inspect_schema.py - prints what the Sprint 2 ratio builder needs to know.
Run from the project root:  python inspect_schema.py
"""
import sqlite3
from pathlib import Path

DB = Path("output") / "nifty100.db"
con = sqlite3.connect(DB)
cur = con.cursor()

for t in ["companies", "sectors", "profitandloss", "balancesheet", "cashflow",
          "financial_ratios"]:
    try:
        cols = [c[1] for c in cur.execute(f'PRAGMA table_info("{t}")')]
        n = cur.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        row = cur.execute(f'SELECT * FROM "{t}" LIMIT 1').fetchone()
        print(f"\n== {t} ({n} rows)\n   cols: {cols}\n   row1: {row}")
    except Exception as e:
        print(f"\n== {t}: ERROR {e}")

try:
    print("\nsector values:", cur.execute(
        "SELECT * FROM sectors LIMIT 3").fetchall())
except Exception as e:
    print("sectors:", e)
con.close()
