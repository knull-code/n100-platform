import sqlite3
import pandas as pd

conn = sqlite3.connect("output/nifty100.db")


def q(sql, params=()):
    return pd.read_sql_query(sql, conn, params=params)


print("=== 1. FIVE RANDOM COMPANIES (latest 3 years) ===")
sample = q("SELECT id, company_name FROM companies ORDER BY RANDOM() LIMIT 5")
for _, c in sample.iterrows():
    print("\n", c["id"], "-", c["company_name"])
    print(q("SELECT year, sales, net_profit, opm_percentage FROM profitandloss "
            "WHERE company_id=? AND year IS NOT NULL ORDER BY year DESC LIMIT 3",
            (c["id"],)).to_string(index=False))
    print(q("SELECT year, total_assets, total_liabilities FROM balancesheet "
            "WHERE company_id=? ORDER BY year DESC LIMIT 2",
            (c["id"],)).to_string(index=False))

print("\n=== 2. YEAR COVERAGE ===")
cov = q("""SELECT c.id,
  (SELECT COUNT(DISTINCT year) FROM profitandloss WHERE company_id=c.id) AS pl_years,
  (SELECT COUNT(DISTINCT year) FROM balancesheet WHERE company_id=c.id) AS bs_years,
  (SELECT COUNT(DISTINCT year) FROM cashflow WHERE company_id=c.id) AS cf_years
  FROM companies c""")
cov.to_csv("output/year_coverage.csv", index=False)
short = cov[(cov.pl_years < 5) | (cov.bs_years < 5) | (cov.cf_years < 5)]
print(len(short), "companies with fewer than 5 years in at least one table")
print(short.to_string(index=False))

print("\n=== 3. BALANCE SHEET BALANCE (DQ-04, must be within 1%) ===")
bad = q("""SELECT COUNT(*) AS n FROM balancesheet
           WHERE total_assets > 0
           AND ABS(total_assets - total_liabilities) * 1.0 / total_assets > 0.01""")
print("Rows off by more than 1%:", int(bad["n"][0]))
conn.close()