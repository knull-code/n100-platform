import os
import sqlite3

os.makedirs("output", exist_ok=True)
path = "output/nifty100.db"
if os.path.exists(path):
    os.remove(path)

conn = sqlite3.connect(path)
conn.execute("PRAGMA foreign_keys = ON")
with open("db/schema.sql", encoding="utf-8") as f:
    conn.executescript(f.read())

rows = conn.execute("SELECT name FROM sqlite_master "
                    "WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
print(len(rows), "tables created:")
for r in rows:
    print(" ", r[0])
conn.close()