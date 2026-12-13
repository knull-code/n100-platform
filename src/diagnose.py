import os
import difflib
import pandas as pd
from loader import load_table, normalize_year


def raw(keyword):
    f = [x for x in os.listdir("data") if keyword in x.lower()][0]
    return pd.read_excel(os.path.join("data", f), header=1)


co = load_table("companies")
ids = set(co["id"])

for name in ["profit_loss", "balance_sheet", "cash_flow"]:
    df = load_table(name)
    bad = df[~df["company_id"].isin(ids)]["company_id"].value_counts()
    print("\nMISSING COMPANIES in", name)
    for t, n in bad.items():
        close = difflib.get_close_matches(str(t), list(ids), n=2, cutoff=0.5)
        print(" ", t, n, "rows | closest in companies:", close)

for name, kw, who in [("balance_sheet", "balancesheet", "ABB"),
                      ("profit_loss", "profitandloss", "ADANIPORTS"),
                      ("cash_flow", "cashflow", "TCS")]:
    r = raw(kw)
    sub = r[r["company_id"] == who][["id", "company_id", "year"]]
    print("\nRAW YEARS for", who, "in", name)
    print(sub.to_string(index=False))

r = raw("profitandloss")
print("\nYEAR VALUES THAT FAIL (profit_loss):")
print(r[r["year"].map(normalize_year).isna()]["year"].value_counts().head(5))
