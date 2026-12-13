"""src/analytics/cagr.py - CAGR engine with all 6 edge-case handlers.

cagr() returns (value, flag):
  Positive -> Positive : (CAGR %, "OK")
  Positive -> Negative : (None, "DECLINE_TO_LOSS")
  Negative -> Positive : (None, "TURNAROUND")
  Negative -> Negative : (None, "BOTH_NEGATIVE")
  Start = 0            : (None, "ZERO_BASE")
  Fewer than n years   : (None, "INSUFFICIENT")
"""
import math

OK = "OK"
DECLINE_TO_LOSS = "DECLINE_TO_LOSS"
TURNAROUND = "TURNAROUND"
BOTH_NEGATIVE = "BOTH_NEGATIVE"
ZERO_BASE = "ZERO_BASE"
INSUFFICIENT = "INSUFFICIENT"

WINDOWS = (3, 5, 10)


def _num(x):
    if x is None:
        return None
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) else x


def cagr(start, end, n):
    """((end / start) ^ (1/n) - 1) x 100 with edge-case flags."""
    start, end = _num(start), _num(end)
    if start is None or end is None or not n or n <= 0:
        return None, INSUFFICIENT
    if start == 0:
        return None, ZERO_BASE
    if start > 0 and end > 0:
        return ((end / start) ** (1 / n) - 1) * 100, OK
    if start > 0 and end <= 0:
        return None, DECLINE_TO_LOSS
    if start < 0 and end > 0:
        return None, TURNAROUND
    return None, BOTH_NEGATIVE          # start < 0 and end <= 0


def cagr_from_series(values, n):
    """values: list ordered oldest -> newest (one value per year).
    Uses the latest value as end and the value n years earlier as start."""
    if values is None or len(values) < n + 1:
        return None, INSUFFICIENT
    return cagr(values[-(n + 1)], values[-1], n)


def all_windows(values, prefix):
    """Returns {'<prefix>_cagr_3yr': v, '<prefix>_cagr_3yr_flag': f, ... 5yr, 10yr}."""
    out = {}
    for n in WINDOWS:
        v, f = cagr_from_series(values, n)
        out[f"{prefix}_cagr_{n}yr"] = v
        out[f"{prefix}_cagr_{n}yr_flag"] = f
    return out
