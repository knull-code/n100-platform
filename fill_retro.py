import sqlite3
from pathlib import Path
import pandas as pd

con = sqlite3.connect("output/nifty100.db")
fr = pd.read_sql("SELECT * FROM financial_ratios", con)
fin = con.execute("SELECT COUNT(*) FROM sectors WHERE broad_sector='Financials'").fetchone()[0]
con.close()

rows = len(fr)
log = Path("output/ratio_edge_cases.log").read_text(encoding="utf-8").splitlines()
entries = len([l for l in log if l and not l.startswith("#")])
latest = fr.sort_values("year").groupby("company_id").tail(1)
screener = len(latest[(latest["return_on_equity_pct"] > 15) & (latest["debt_to_equity"] < 1)])

p = Path("RETROSPECTIVE_SPRINT2.md")
t = p.read_text(encoding="utf-8")
t = t.replace("| ____ (need >= 1,100) |", f"| {rows:,} (need >= 1,100) |")
t = t.replace("| ____ (all with category + explanation) |", f"| {entries:,} (all with category + explanation) |")
t = t.replace("| ____ companies (need 15-50) |", f"| {screener} companies (need 15-50) |")
t = t.replace("| Financials carve-out | 19 companies |",
              f"| Financials carve-out | {fin} companies (task spec says 19; sectors table tags {fin} - to confirm with team lead) |")
t = t.replace("## What was difficult\n- (add your own)",
              "## What was difficult\n- Source files had rows with no year (TTM / blank rows) that crashed the engine; now skipped and logged as data source issue.\n- Source roe_percentage / roce_percentage values differ from engine values (average vs year-end capital, some corrupt values like TCS 0.52).")
t = t.replace("## Action items for Sprint 3\n- (add your own)",
              "## Action items for Sprint 3\n- Confirm the Financials list (19 vs 23) with the team lead.\n- Add a Makefile `ratios` target: python build_ratios.py && python day14_checks.py")
p.write_text(t, encoding="utf-8")
print(f"rows={rows}  log_entries={entries}  screener={screener}  financials={fin}")
print("RETROSPECTIVE_SPRINT2.md updated")
