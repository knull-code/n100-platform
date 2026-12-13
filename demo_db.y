import sqlite3
from pathlib import Path

DB = Path("output") / "nifty100.db"

if not DB.exists():
    raise SystemExit(f"Database not found at {DB.resolve()}")

con = sqlite3.connect(DB)
con.execute("PRAGMA foreign_keys = ON")
cur = con.cursor()

tables = [r[0] for r in cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table' "
    "AND name NOT LIKE 'sqlite_%' ORDER BY name")]

print(f"\n=== {DB} : {len(tables)} tables ===\n")
for t in tables:
    n = cur.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
    print(f"{t:<20} {n:>6} rows")

fk = cur.execute("PRAGMA foreign_key_check").fetchall()
print(f"\nForeign-key violations: {len(fk)}")
print("Integrity check:", cur.execute("PRAGMA integrity_check").fetchone()[0])
print("Tables expected 10 ->", "OK" if len(tables) == 10 else "CHECK")
con.close()
