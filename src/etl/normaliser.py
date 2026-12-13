import re
import pandas as pd


def _is_blank(value):
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def normalize_year(value):
    """'2023-24' -> 2024, 'FY23' -> 2023, 'Mar 2023' -> 2023, bad -> None."""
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