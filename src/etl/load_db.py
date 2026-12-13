import os
import sqlite3
import pandas as pd
import loader
from loader import load_table

ORDER = [
    ("companies", "companies"), ("profit_loss", "profitandloss"),
    ("balance_sheet", "balancesheet"), ("cash_flow", "cashflow"),
    ("analysis", "analysis"), ("documents", "documents"),
    ("pros_cons", "prosandcons"), ("sectors", "sectors"),
    ("stock_prices", "stock_prices"), ("financial_ratios", "financial_ratios"),
    ("peer_groups", "peer_groups"),
]


def main():
    os.makedirs("output", exist_ok=True)
    path = "output/nifty100.db"
    if os.path.exists(path):
        os.remove(path)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    with open("db/schema.sql", encoding="utf-8") as f:
        conn.executescript(f.read())

    audit = []
    for src_name, table in ORDER:
        df = load_table(src_name)
        if src_name == "stock_prices":
            df["date"] = df["date"].astype(str)
        df.to_sql(table, conn, if_exists="append", index=False)
        conn.commit()
        loaded = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        audit.append({
            "table": table,
            "rows_in_source": loader.RAW_COUNT[src_name],
            "rejected_no_company": loader.REJECTED.get((src_name, "company not in companies"), 0),
            "rejected_duplicates": loader.REJECTED.get((src_name, "duplicate company+year"), 0),
            "rows_loaded": loaded,
        })

    out = pd.DataFrame(audit)
    out.to_csv("output/load_audit.csv", index=False)
    print(out.to_string(index=False))
    fk = conn.execute("PRAGMA foreign_key_check").fetchall()
    print("\nForeign key check rows:", len(fk))
    print("Companies:", conn.execute("SELECT COUNT(*) FROM companies").fetchone()[0])
    conn.close()


if __name__ == "__main__":
    main()
    