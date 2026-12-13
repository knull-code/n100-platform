"""src/analytics/cashflow_kpis.py - Day 11: cash flow KPIs and capital allocation."""
import math


def _num(x):
    if x is None:
        return None
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) else x


def free_cash_flow(operating_activity, investing_activity):
    """FCF = CFO + CFI. Negative values are allowed."""
    cfo, cfi = _num(operating_activity), _num(investing_activity)
    if cfo is None or cfi is None:
        return None
    return cfo + cfi


def cfo_quality_score(cfo_values, pat_values, years=5):
    """Average CFO / PAT over the last `years` years (pairs with PAT = 0 skipped).
    Returns (score, label): >1.0 High Quality, 0.5-1.0 Moderate, <0.5 Accrual Risk.
    (None, None) if no usable year."""
    pairs = list(zip(cfo_values, pat_values))[-years:]
    ratios = []
    for cfo, pat in pairs:
        cfo, pat = _num(cfo), _num(pat)
        if cfo is None or not pat:
            continue
        ratios.append(cfo / pat)
    if not ratios:
        return None, None
    score = sum(ratios) / len(ratios)
    if score > 1.0:
        label = "High Quality"
    elif score >= 0.5:
        label = "Moderate"
    else:
        label = "Accrual Risk"
    return score, label


def capex_intensity(investing_activity, sales):
    """abs(CFI) / sales x 100. Returns (value, label):
    <3% Asset Light, 3-8% Moderate, >8% Capital Intensive."""
    cfi, sales = _num(investing_activity), _num(sales)
    if cfi is None or not sales:
        return None, None
    value = abs(cfi) / sales * 100
    if value < 3:
        label = "Asset Light"
    elif value <= 8:
        label = "Moderate"
    else:
        label = "Capital Intensive"
    return value, label


def fcf_conversion(fcf, operating_profit):
    """FCF / operating_profit x 100. None if operating_profit = 0."""
    fcf, operating_profit = _num(fcf), _num(operating_profit)
    if fcf is None or not operating_profit:
        return None
    return fcf / operating_profit * 100


def _sign(x):
    return "+" if x >= 0 else "-"


PATTERNS = {
    ("+", "-", "-"): "Reinvestor",
    ("+", "+", "-"): "Liquidating Assets",
    ("-", "+", "+"): "Distress Signal",
    ("-", "-", "+"): "Growth Funded by Debt",
    ("+", "+", "+"): "Cash Accumulator",
    ("-", "-", "-"): "Pre-Revenue",
    ("+", "-", "+"): "Mixed",
}


def capital_allocation_pattern(cfo, cfi, cff, cfo_pat_ratio=None):
    """Classify by sign of (CFO, CFI, CFF). Returns (cfo_sign, cfi_sign, cff_sign, label).
    (+,-,-) with CFO/PAT > 1 is 'Shareholder Returns'; any unlisted combination is 'Mixed'."""
    cfo, cfi, cff = _num(cfo), _num(cfi), _num(cff)
    if cfo is None or cfi is None or cff is None:
        return None, None, None, None
    signs = (_sign(cfo), _sign(cfi), _sign(cff))
    label = PATTERNS.get(signs, "Mixed")
    if signs == ("+", "-", "-") and _num(cfo_pat_ratio) is not None and cfo_pat_ratio > 1.0:
        label = "Shareholder Returns"
    return (*signs, label)
