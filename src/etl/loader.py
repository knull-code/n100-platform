import os
import re
import pandas as pd


def read_file(path):
    """Read a CSV or Excel file into a DataFrame."""
    if str(path).lower().endswith(".csv"):
        return pd.read_csv(path)
    return pd.read_excel(path)


def _is_blank(value):
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def normalize_year(value):
    """Turn any year format into one integer (fiscal year end).
    '2023-24' -> 2024, 'FY23' -> 2023, 'Mar-2023' -> 2023,
    'Mar-23' -> 2023, 2023.0 -> 2023. Bad or blank -> None."""
    if _is_blank(value):
        return None
    s = str(value).strip().upper()
    if not s:
        return None

    m = re.match(r"^(\d{4})\s*[-/]\s*(\d{2,4})$", s)
    if m:
        start, end = m.group(1), m.group(2)
        return int(start[:2] + end) if len(end) == 2 else int(end)

    m = re.match(r"^FY\s*(\d{2,4})$", s)
    if m:
        y = int(m.group(1))
        return y + 2000 if y < 100 else y

    m = re.match(r"^[A-Z]{3}[-\s']?(\d{2})$", s)
    if m:
        return 2000 + int(m.group(1))

    m = re.search(r"(\d{4})", s)
    if m:
        return int(m.group(1))
    return None


def normalize_ticker(value):
    """'  reliance.ns ' -> 'RELIANCE'. Blank -> None."""
    if _is_blank(value):
        return None
    s = str(value).strip().upper()
    for suffix in (".NS", ".BO"):
        if s.endswith(suffix):
            s = s[: -len(suffix)]
    return s or None

    import os

FILES = {
    "companies": "companies", "profit_loss": "profitandloss",
    "balance_sheet": "balancesheet", "cash_flow": "cashflow",
    "analysis": "analysis", "documents": "documents",
    "pros_cons": "prosandcons", "financial_ratios": "financial_ratios",
    "market_cap": "market_cap", "peer_groups": "peer_groups",
    "sectors": "sectors", "stock_prices": "stock_prices",
}
BANNER = {"companies", "profit_loss", "balance_sheet", "cash_flow",
          "analysis", "documents", "pros_cons"}

TICKER_FIX = {"AGTL": "ATGL"}
DEDUPE_TABLES = ("profit_loss", "balance_sheet", "cash_flow")
RAW_COUNT = {}
REJECTED = {}


def load_table(name, data_dir="data"):
    """Read one source file, clean it, drop orphans and duplicates."""
    keyword = FILES[name]
    match = [f for f in os.listdir(data_dir)
             if keyword in f.lower() and f.lower().endswith((".xlsx", ".xls", ".csv"))]
    path = os.path.join(data_dir, match[0])
    df = pd.read_excel(path, header=1 if name in BANNER else 0)
    df.columns = [str(c).strip().lower() for c in df.columns]
    df = df.dropna(how="all")
    RAW_COUNT[name] = len(df)

    if name == "companies":
        df["id"] = df["id"].map(normalize_ticker)
    if "company_id" in df.columns:
        df["company_id"] = df["company_id"].map(normalize_ticker).replace(TICKER_FIX)
    if "year" in df.columns:
        df["year"] = df["year"].map(normalize_year)

    if name != "companies":
        ids = set(load_table("companies", data_dir)["id"])
        bad = ~df["company_id"].isin(ids)
        REJECTED[(name, "company not in companies")] = int(bad.sum())
        df = df[~bad]

    if name in DEDUPE_TABLES:
        before = len(df)
        df = df.drop_duplicates(subset=["company_id", "year"], keep="first")
        REJECTED[(name, "duplicate company+year")] = before - len(df)

    return df.reset_index(drop=True)