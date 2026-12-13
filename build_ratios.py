"""build_ratios.py - Sprint 2, Days 11-13.

Runs the ratio engine for every company-year and writes:
  * financial_ratios table in output/nifty100.db (old rows replaced, new KPI columns added)
  * output/capital_allocation.csv   (8-pattern label for every company-year)
  * output/ratio_edge_cases.log     (every anomaly with category + explanation)
  * output/spot_check_inputs.csv    (3 companies, open in Excel for the manual check)

Run from the project root:  python build_ratios.py
"""
import csv
import logging
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.analytics import ratios as R                      # noqa: E402
from src.analytics import cashflow_kpis as CF              # noqa: E402
from src.analytics.cagr import cagr, OK, INSUFFICIENT      # noqa: E402

DB = ROOT / "output" / "nifty100.db"
OUT = ROOT / "output"
CROSS_CHECK_TOL = 5.0          # Day 13: log ROCE / ROE differences above 5 points
SPOT_CHECK = ["TCS", "INFY", "ITC"]

logging.getLogger("ratio_engine").setLevel(logging.ERROR)   # we write our own log
edge_cases = []


def log_case(category, check, company_id, year, detail, explanation):
    edge_cases.append([category, check, company_id, year, detail, explanation])


def clamp01(x):
    return max(0.0, min(1.0, x))


def composite_quality_score(roe, de, cfo_q, rev_cagr5, is_financial):
    """0-100 score, four equal parts of 25:
    ROE (20%+ = full), D/E (0 = full, 2+ = zero; Financials get a neutral 12.5),
    CFO quality (1.2+ = full), 5-yr revenue CAGR (15%+ = full). Missing part = 0."""
    s = 0.0
    if roe is not None:
        s += clamp01(roe / 20) * 25
    if is_financial:
        s += 12.5
    elif de is not None:
        s += clamp01((2 - de) / 2) * 25
    if cfo_q is not None:
        s += clamp01(cfo_q / 1.2) * 25
    if rev_cagr5 is not None:
        s += clamp01(rev_cagr5 / 15) * 25
    return round(s, 1)


def main():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")

    pl = pd.read_sql("SELECT * FROM profitandloss", con).drop(columns="id")
    bs = pd.read_sql("SELECT * FROM balancesheet", con).drop(columns="id")
    cf = pd.read_sql("SELECT * FROM cashflow", con).drop(columns="id")
    co = pd.read_sql("SELECT id, company_name, roce_percentage, roe_percentage FROM companies", con)
    sec = pd.read_sql("SELECT company_id, broad_sector FROM sectors", con)
    financials = set(sec.loc[sec["broad_sector"] == "Financials", "company_id"])
    print(f"Financials (bank carve-out): {len(financials)} companies")

    # Rows with no year are the TTM (trailing twelve months) column of the source files
    # (one per company). They are kept as their own period: period = 'TTM',
    # year = latest fiscal year + 1 so they sort last. CAGR is not computed for TTM.
    last_fy = pl.dropna(subset=["year"]).groupby("company_id")["year"].max()
    fixed = []
    for name, t in (("profitandloss", pl), ("balancesheet", bs), ("cashflow", cf)):
        t = t.dropna(subset=["company_id"]).copy()
        t["period"] = "FY"
        ttm = t["year"].isna()
        t.loc[ttm, "period"] = "TTM"
        t["year"] = t["year"].astype(float)
        if ttm.any():
            t.loc[ttm, "year"] = t.loc[ttm, "company_id"].map(last_fy) + 1
        clash = ttm & t.duplicated(subset=["company_id", "year"], keep=False)
        t = t[~(clash & (t["period"] == "TTM"))].dropna(subset=["year"])
        print(f"  {name}: {int(ttm.sum())} TTM rows kept as period='TTM'")
        fixed.append(t.astype({"year": int}))
    pl, bs, cf = fixed
    bs = bs.drop(columns="period")
    cf = cf.drop(columns="period")

    df = (pl.merge(bs, on=["company_id", "year"], how="left")
            .merge(cf, on=["company_id", "year"], how="left")
            .sort_values(["company_id", "year"]))

    rows = []
    for cid, g in df.groupby("company_id"):
        is_fin = cid in financials
        fy = g[g["period"] == "FY"]
        series = {"revenue": dict(zip(fy["year"], fy["sales"])),
                  "pat": dict(zip(fy["year"], fy["net_profit"])),
                  "eps": dict(zip(fy["year"], fy["eps"]))}
        cfo_hist, pat_hist = [], []

        for r in g.itertuples(index=False):
            y = int(r.year)
            # ---- Day 08 profitability
            npm = R.net_profit_margin(r.net_profit, r.sales)
            opm = R.operating_profit_margin(r.operating_profit, r.sales)
            if R.opm_mismatch(opm, r.opm_percentage, cid, y):
                diff = abs(opm - r.opm_percentage)
                if diff <= 5:
                    log_case("version difference", "OPM_MISMATCH", cid, y,
                             f"computed={opm:.2f} source={r.opm_percentage:.2f}",
                             "Source OPM is rounded to whole % / restated figures; small gap is rounding.")
                else:
                    log_case("data source issue", "OPM_MISMATCH", cid, y,
                             f"computed={opm:.2f} source={r.opm_percentage:.2f}",
                             "Large gap: source opm_percentage inconsistent with its own sales/operating_profit.")
            roe = R.return_on_equity(r.net_profit, r.equity_capital, r.reserves)
            equity = (R._num(r.equity_capital) or 0) + (R._num(r.reserves) or 0)
            if R._num(r.equity_capital) is not None and equity <= 0:
                log_case("formula discrepancy", "NEGATIVE_EQUITY", cid, y, f"equity={equity:.2f}",
                         "Equity + reserves <= 0, ROE and D/E undefined -> stored as NULL.")
            ebit = R.ebit(r.profit_before_tax, r.interest)
            roce = R.return_on_capital_employed(ebit, r.equity_capital, r.reserves, r.borrowings)
            roa = R.return_on_assets(r.net_profit, r.total_assets)

            # ---- Day 09 leverage & efficiency
            de = R.debt_to_equity(r.borrowings, r.equity_capital, r.reserves) \
                if R._num(r.borrowings) is not None else None
            icr = R.interest_coverage(r.operating_profit, r.other_income, r.interest)

            # ---- Day 11 cash flow
            fcf = CF.free_cash_flow(r.operating_activity, r.investing_activity)
            capex_pct, capex_label = CF.capex_intensity(r.investing_activity, r.sales)
            cfo_hist.append(r.operating_activity)
            pat_hist.append(r.net_profit)
            cfo_q, cfo_q_label = CF.cfo_quality_score(cfo_hist, pat_hist, years=5)

            row = {
                "company_id": cid, "year": y, "period": r.period,
                "net_profit_margin_pct": npm,
                "operating_profit_margin_pct": opm,
                "return_on_equity_pct": roe,
                "roce_pct": roce,
                "return_on_assets_pct": roa,
                "debt_to_equity": de,
                "high_leverage_flag": int(R.high_leverage_flag(de, is_fin)),
                "interest_coverage": icr,
                "icr_label": R.icr_label(icr, r.interest),
                "icr_warning_flag": int(R.icr_warning_flag(icr)),
                "net_debt_cr": R.net_debt(r.borrowings, r.investments),
                "asset_turnover": R.asset_turnover(r.sales, r.total_assets),
                "free_cash_flow_cr": fcf,
                "capex_cr": abs(r.investing_activity) if R._num(r.investing_activity) is not None else None,
                "capex_intensity_pct": capex_pct,
                "capex_intensity_label": capex_label,
                "fcf_conversion_pct": CF.fcf_conversion(fcf, r.operating_profit),
                "cfo_quality_score": cfo_q,
                "cfo_quality_label": cfo_q_label,
                "earnings_per_share": R._num(r.eps),
                "book_value_per_share": R.book_value_per_share(r.equity_capital, r.reserves,
                                                               r.net_profit, r.eps),
                "dividend_payout_ratio_pct": R._num(r.dividend_payout),
                "total_debt_cr": R._num(r.borrowings),
                "cash_from_operations_cr": R._num(r.operating_activity),
                "is_financial": int(is_fin),
            }
            # ---- Day 10 CAGR (as of this year, using the value exactly n years earlier)
            for metric, d in series.items():
                for n in (3, 5, 10):
                    start = d.get(y - n)
                    if r.period == "TTM":
                        v, f = None, "NOT_APPLICABLE_TTM"
                    else:
                        v, f = cagr(start, d.get(y), n) if start is not None else (None, INSUFFICIENT)
                    row[f"{metric}_cagr_{n}yr"] = v
                    row[f"{metric}_cagr_{n}yr_flag"] = f
            row["composite_quality_score"] = composite_quality_score(
                roe, de, cfo_q, row["revenue_cagr_5yr"], is_fin)
            rows.append(row)

    out = pd.DataFrame(rows)

    # ---- Day 13 bank carve-out: Financials ROCE judged vs sector median of the same year
    fin_med = out[out["is_financial"] == 1].groupby("year")["roce_pct"].median()  # TTM rows have their own year
    out["roce_vs_sector_pp"] = [
        R.roce_vs_sector(r.roce_pct, fin_med.get(r.year)) if r.is_financial else None
        for r in out.itertuples()]

    # ---- Day 13 cross-check vs companies.xlsx (latest year per company)
    latest = out[out["period"] == "FY"].sort_values("year").groupby("company_id").tail(1).merge(
        co, left_on="company_id", right_on="id", how="left")
    for r in latest.itertuples():
        if r.roce_pct is not None and pd.notna(r.roce_percentage) and \
                abs(r.roce_pct - r.roce_percentage) > CROSS_CHECK_TOL:
            if r.is_financial:
                cat, why = "formula discrepancy", ("Bank/NBFC: capital employed excludes deposits in source; "
                                                   "ROCE not comparable, use roce_vs_sector_pp.")
            else:
                cat, why = "version difference", ("Source ROCE uses average capital / different year; "
                                                  "engine uses year-end capital.")
            log_case(cat, "ROCE_MISMATCH", r.company_id, r.year,
                     f"engine={r.roce_pct:.2f} source={r.roce_percentage:.2f}", why)
        if r.return_on_equity_pct is not None and pd.notna(r.roe_percentage) and \
                abs(r.return_on_equity_pct - r.roe_percentage) > CROSS_CHECK_TOL:
            if r.roe_percentage < 2 and r.return_on_equity_pct > 10:
                cat, why = "data source issue", ("Source value looks like a ratio, not %, or is corrupt "
                                                 "(e.g. TCS 0.52). Engine value used for analytics.")
            else:
                cat, why = "version difference", ("Source ROE uses average equity / different year; "
                                                  "engine uses year-end equity. Source kept for display only.")
            log_case(cat, "ROE_MISMATCH", r.company_id, r.year,
                     f"engine={r.return_on_equity_pct:.2f} source={r.roe_percentage:.2f}", why)
        for metric in ("revenue", "pat", "eps"):
            flag = getattr(r, f"{metric}_cagr_5yr_flag")
            if flag != OK:
                log_case("edge case handled", f"{metric.upper()}_CAGR_5YR_{flag}", r.company_id, r.year,
                         "value stored as NULL",
                         {"TURNAROUND": "Loss -> profit; CAGR undefined for a negative base.",
                          "DECLINE_TO_LOSS": "Profit -> loss; CAGR undefined for a negative end value.",
                          "BOTH_NEGATIVE": "Loss in both years; CAGR not meaningful.",
                          "ZERO_BASE": "Start value is 0; division by zero.",
                          "INSUFFICIENT": "Fewer than 5 years of history for this company."}[flag])

    # ---- write financial_ratios
    existing = [c[1] for c in con.execute('PRAGMA table_info("financial_ratios")')]
    for col in out.columns:
        if col not in existing:
            is_text = out[col].map(lambda v: isinstance(v, str)).any()
            con.execute(f'ALTER TABLE financial_ratios ADD COLUMN "{col}" {"TEXT" if is_text else "REAL"}')
    con.execute("DELETE FROM financial_ratios")
    num_cols = out.select_dtypes("number").columns.drop(["year"])
    out[num_cols] = out[num_cols].round(4)
    out.to_sql("financial_ratios", con, if_exists="append", index=False)
    con.commit()
    print(f"financial_ratios rows written: {len(out)}")

    # ---- capital_allocation.csv (every cashflow company-year)
    cap = cf.merge(pl[["company_id", "year", "net_profit"]], on=["company_id", "year"], how="left")
    alloc = []
    for r in cap.itertuples():
        pat = R._num(r.net_profit)
        ratio = r.operating_activity / pat if pat else None
        s1, s2, s3, label = CF.capital_allocation_pattern(
            r.operating_activity, r.investing_activity, r.financing_activity, ratio)
        alloc.append([r.company_id, int(r.year), s1, s2, s3, label])
    with open(OUT / "capital_allocation.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["company_id", "year", "cfo_sign", "cfi_sign", "cff_sign", "pattern_label"])
        w.writerows(alloc)
    print(f"capital_allocation.csv rows: {len(alloc)}")

    # ---- ratio_edge_cases.log
    with open(OUT / "ratio_edge_cases.log", "w", encoding="utf-8") as f:
        f.write(f"# ratio_edge_cases.log - generated {datetime.now():%Y-%m-%d %H:%M}\n")
        f.write("# category | check | company_id | year | detail | explanation\n")
        counts = pd.Series([e[0] for e in edge_cases]).value_counts()
        for k, v in counts.items():
            f.write(f"# {k}: {v}\n")
        for e in edge_cases:
            f.write(" | ".join(str(x) for x in e) + "\n")
    print(f"ratio_edge_cases.log entries: {len(edge_cases)}")

    # ---- spot_check_inputs.csv (Excel computes the manual values from raw inputs)
    with open(OUT / "spot_check_inputs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["company_id", "year", "net_profit", "equity_capital", "reserves", "roe_engine",
                    "roe_manual", "roe_diff_pct", "sales_5yr_ago", "sales_latest",
                    "rev_cagr5_engine", "rev_cagr5_manual", "cagr_diff_pct"])
        picks = [c for c in SPOT_CHECK if c in set(df["company_id"])]
        picks += [c for c in df["company_id"].unique() if c not in picks and c not in financials]
        line = 2
        for cid in picks[:3]:
            g = df[(df["company_id"] == cid) & (df["period"] == "FY")].set_index("year")
            y = int(g.index.max())
            e = out[(out["company_id"] == cid) & (out["year"] == y)].iloc[0]
            s0 = g["sales"].get(y - 5)
            w.writerow([cid, y, g.at[y, "net_profit"], g.at[y, "equity_capital"], g.at[y, "reserves"],
                        e["return_on_equity_pct"],
                        f"=C{line}/(D{line}+E{line})*100", f"=ABS(G{line}-F{line})/ABS(F{line})*100",
                        s0, g.at[y, "sales"], e["revenue_cagr_5yr"],
                        f"=((J{line}/I{line})^(1/5)-1)*100", f"=ABS(L{line}-K{line})/ABS(K{line})*100"])
            line += 1
    print("spot_check_inputs.csv written (open it in Excel)")
    con.close()


if __name__ == "__main__":
    main()
