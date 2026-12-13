import sqlite3
import pandas as pd

conn = sqlite3.connect("output/nifty100.db")
with open("notebooks/exploratory_queries.sql", encoding="utf-8") as f:
    blocks = [b.strip() for b in f.read().split(";") if b.strip()]

for b in blocks:
    title = b.splitlines()[0]
    print("\n" + title)
    print(pd.read_sql_query(b, conn).to_string(index=False))
conn.close()