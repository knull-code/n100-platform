import glob
import sqlite3
import pandas as pd

c = sqlite3.connect("output/nifty100.db")
print("IN DATABASE:")
print(pd.read_sql_query(
    "SELECT id, year, total_assets FROM balancesheet WHERE company_id='SBIN'", c))

f = glob.glob("data/*balancesheet*")[0]
r = pd.read_excel(f, header=1)
print("\nIN SOURCE FILE:")
print(r[r["company_id"].astype(str).str.upper().str.contains("SBIN")]
      [["id", "company_id", "year", "total_assets"]])