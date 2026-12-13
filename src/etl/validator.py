import os
import pandas as pd
from loader import load_table

failures = []


def fail(rule, severity, table, key, detail):
    failures.append({"rule_id": rule, "severity": severity,
                     "table": table, "key": key, "detail": detail})


def check_unique(df, cols, rule, table):
    dup = df[df.duplicated(subset=cols, keep=False)]
    for _, r in dup.iterrows():
        key = "|".join(str(r[c]) for c in cols)
        fail(rule, "CRITICAL", table, key, f"duplicate {cols}")


def check_fk(df, companies, rule, table):
    valid = set(companies["id"])
    bad = df[~df["company_id"].isin(valid)]
    for _, r in bad.iterrows():
        fail(rule, "CRITICAL", table, str(r["id"]),
             f"company_id {r['company_id']} not in companies")


def run():
    co = load_table("companies")
    pl = load_table("profit_loss")
    bs = load_table("balance_sheet")
    cf = load_table("cash_flow")
    sp = load_table("stock_prices")

    # CRITICAL: primary keys
    nulls = co[co["id"].isna()]
    for i in nulls.index:
        fail("DQ-01", "CRITICAL", "companies", str(i), "null company id")
    check_unique(co, ["id"], "DQ-01", "companies")
    check_unique(pl, ["id"], "DQ-02", "profit_loss")
    check_unique(bs, ["id"], "DQ-03", "balance_sheet")
    check_unique(cf, ["id"], "DQ-04", "cash_flow")
    check_unique(pl, ["company_id", "year"], "DQ-05", "profit_loss")
    check_unique(bs, ["company_id", "year"], "DQ-06", "balance_sheet")
    check_unique(cf, ["company_id", "year"], "DQ-07", "cash_flow")
    check_unique(sp, ["company_id", "date"], "DQ-08", "stock_prices")

    # CRITICAL: foreign keys
    check_fk(pl, co, "DQ-09", "profit_loss")
    check_fk(bs, co, "DQ-10", "balance_sheet")
    check_fk(cf, co, "DQ-11", "cash_flow")
    check_fk(sp, co, "DQ-12", "stock_prices")

    # WARNING rules
    opm = pd.to_numeric(pl["opm_percentage"], errors="coerce")
    for i in pl[(opm < -100) | (opm > 100)].index:
        fail("DQ-13", "WARNING", "profit_loss", str(pl.loc[i, "id"]),
             f"OPM {opm[i]} outside -100..100")

    ta = pd.to_numeric(bs["total_assets"], errors="coerce")
    tl = pd.to_numeric(bs["total_liabilities"], errors="coerce")
    for i in bs[(ta - tl).abs() > 1].index:
        fail("DQ-14", "WARNING", "balance_sheet", str(bs.loc[i, "id"]),
             f"assets {ta[i]} != liabilities {tl[i]}")

    sales = pd.to_numeric(pl["sales"], errors="coerce")
    for i in pl[sales < 0].index:
        fail("DQ-15", "WARNING", "profit_loss", str(pl.loc[i, "id"]),
             f"negative sales {sales[i]}")

    for name, df in [("profit_loss", pl), ("balance_sheet", bs), ("cash_flow", cf)]:
        bad = df[df["year"].isna() | (df["year"] < 2000) | (df["year"] > 2030)]
        for _, r in bad.iterrows():
            fail("DQ-16", "WARNING", name, str(r["id"]), f"bad year {r['year']}")

    os.makedirs("output", exist_ok=True)
    cols = ["rule_id", "severity", "table", "key", "detail"]
    out = pd.DataFrame(failures, columns=cols)
    out.to_csv("output/validation_failures.csv", index=False)

    print("Total failures:", len(out))
    if len(out):
        print(out.groupby(["rule_id", "severity"]).size())
    else:
        print("All 16 rules passed")


if __name__ == "__main__":
    run()
    