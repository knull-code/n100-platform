"""day14_checks.py - Sprint 2 exit criteria and demo.
Run from the project root:  python day14_checks.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DB = ROOT / "output" / "nifty100.db"
LOG = ROOT / "output" / "ratio_edge_cases.log"

KPI_COLS = ["net_profit_margin_pct", "operating_profit_margin_pct", "return_on_equity_pct",
            "debt_to_equity", "interest_coverage", "asset_turnover", "free_cash_flow_cr",
            "capex_cr", "earnings_per_share", "book_value_per_share", "dividend_payout_ratio_pct",
            "total_debt_cr", "cash_from_operations_cr", "revenue_cagr_5yr", "pat_cagr_5yr",
            "eps_cagr_5yr", "composite_quality_score"]

pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 30)

con = sqlite3.connect(DB)
fr = pd.read_sql("SELECT * FROM financial_ratios", con)
names = pd.read_sql("SELECT id AS company_id, company_name FROM companies", con)

# 1. row count
n = len(fr)
print(f"1. Row count: {n}  ->  {'PASS' if n >= 1100 else 'FAIL'} (need >= 1100)")

# 2. no null-only KPI columns
missing = [c for c in KPI_COLS if c not in fr.columns]
empty = [c for c in KPI_COLS if c in fr.columns and fr[c].notna().sum() == 0]
print(f"2. KPI columns: {len(KPI_COLS) - len(missing)} present, null-only: {empty or 'none'}"
      f"  ->  {'PASS' if not missing and not empty else 'FAIL ' + str(missing)}")

# 3. edge-case log: every entry has an explanation
lines = [l for l in LOG.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
bad = [l for l in lines if len(l.split(" | ")) < 6 or not l.split(" | ")[5].strip()]
print(f"3. ratio_edge_cases.log: {len(lines)} entries, without explanation: {len(bad)}"
      f"  ->  {'PASS' if not bad else 'FAIL'}")

# 4. screener preview: latest year, ROE > 15 and D/E < 1
fy = fr[fr["period"] == "FY"] if "period" in fr.columns else fr
latest = fy.sort_values("year").groupby("company_id").tail(1).merge(names, on="company_id")
scr = latest[(latest["return_on_equity_pct"] > 15) & (latest["debt_to_equity"] < 1)]
print(f"4. Screener ROE > 15% and D/E < 1: {len(scr)} companies"
      f"  ->  {'PASS' if 15 <= len(scr) <= 50 else 'CHECK'} (need 15-50)")
print(scr[["company_id", "company_name", "year", "return_on_equity_pct", "debt_to_equity"]]
      .sort_values("return_on_equity_pct", ascending=False).round(2).to_string(index=False))

# 5. demo: 5 companies with all computed KPIs (latest year)
demo_ids = [c for c in ["TCS", "INFY", "HDFCBANK", "RELIANCE", "ITC"] if c in set(fr["company_id"])]
demo_ids += [c for c in latest["company_id"] if c not in demo_ids][: 5 - len(demo_ids)]
demo = latest[latest["company_id"].isin(demo_ids)][["company_id", "year"] + KPI_COLS].round(2)
demo.to_csv(ROOT / "output" / "demo_5_companies.csv", index=False)
print("\n5. Demo - 5 companies, all KPIs (saved to output/demo_5_companies.csv):")
print(demo.set_index("company_id").T.to_string())
con.close()
