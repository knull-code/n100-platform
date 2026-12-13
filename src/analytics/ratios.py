"""src/analytics/ratios.py - profitability, leverage and efficiency ratios.

Every function takes plain numbers (or None / NaN) and returns a float or None.
None means "cannot be computed" (zero or negative denominator, missing input).
"""
import logging
import math

log = logging.getLogger("ratio_engine")

OPM_TOLERANCE_PCT = 1.0      # Day 08: log OPM mismatch above 1 percentage point
HIGH_LEVERAGE_DE = 5.0       # Day 09: D/E above this is high leverage (non-financials)
ICR_WARNING = 1.5            # Day 09: ICR below this is a warning


def _num(x):
    """Convert to float; None / NaN / text -> None."""
    if x is None:
        return None
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) else x


# ---------------- Day 08 - Profitability ----------------

def net_profit_margin(net_profit, sales):
    """net_profit / sales x 100. None if sales = 0."""
    net_profit, sales = _num(net_profit), _num(sales)
    if net_profit is None or not sales:
        return None
    return net_profit / sales * 100


def operating_profit_margin(operating_profit, sales):
    """operating_profit / sales x 100. None if sales = 0."""
    operating_profit, sales = _num(operating_profit), _num(sales)
    if operating_profit is None or not sales:
        return None
    return operating_profit / sales * 100


def opm_mismatch(computed_opm, reported_opm, company_id=None, year=None,
                 tolerance=OPM_TOLERANCE_PCT):
    """True (and logged) if computed OPM differs from the source opm_percentage by > 1%."""
    computed_opm, reported_opm = _num(computed_opm), _num(reported_opm)
    if computed_opm is None or reported_opm is None:
        return False
    if abs(computed_opm - reported_opm) > tolerance:
        log.warning("OPM_MISMATCH | %s | %s | computed=%.2f reported=%.2f",
                    company_id, year, computed_opm, reported_opm)
        return True
    return False


def return_on_equity(net_profit, equity_capital, reserves):
    """net_profit / (equity_capital + reserves) x 100. None if equity <= 0."""
    net_profit = _num(net_profit)
    equity = (_num(equity_capital) or 0) + (_num(reserves) or 0)
    if net_profit is None or equity <= 0:
        return None
    return net_profit / equity * 100


def ebit(profit_before_tax, interest):
    """EBIT = profit before tax + interest."""
    pbt = _num(profit_before_tax)
    if pbt is None:
        return None
    return pbt + (_num(interest) or 0)


def return_on_capital_employed(ebit_value, equity_capital, reserves, borrowings):
    """EBIT / (equity + reserves + borrowings) x 100. None if capital employed <= 0."""
    ebit_value = _num(ebit_value)
    capital = (_num(equity_capital) or 0) + (_num(reserves) or 0) + (_num(borrowings) or 0)
    if ebit_value is None or capital <= 0:
        return None
    return ebit_value / capital * 100


def roce_vs_sector(roce, sector_median_roce):
    """Financials: ROCE judged relative to the sector median, not an absolute threshold.
    Returns ROCE minus sector median (percentage points)."""
    roce, sector_median_roce = _num(roce), _num(sector_median_roce)
    if roce is None or sector_median_roce is None:
        return None
    return roce - sector_median_roce


def return_on_assets(net_profit, total_assets):
    """net_profit / total_assets x 100. None if total_assets = 0."""
    net_profit, total_assets = _num(net_profit), _num(total_assets)
    if net_profit is None or not total_assets:
        return None
    return net_profit / total_assets * 100


# ---------------- Day 09 - Leverage & Efficiency ----------------

def debt_to_equity(borrowings, equity_capital, reserves):
    """borrowings / (equity + reserves). Returns 0 (not None) if borrowings = 0.
    None if equity <= 0 and there is debt."""
    borrowings = _num(borrowings)
    if not borrowings:
        return 0.0
    equity = (_num(equity_capital) or 0) + (_num(reserves) or 0)
    if equity <= 0:
        return None
    return borrowings / equity


def high_leverage_flag(de, is_financial):
    """True if D/E > 5 and the company is NOT in the Financials sector."""
    de = _num(de)
    return bool(de is not None and de > HIGH_LEVERAGE_DE and not is_financial)


def interest_coverage(operating_profit, other_income, interest):
    """(operating_profit + other_income) / interest. None if interest = 0."""
    operating_profit, interest = _num(operating_profit), _num(interest)
    if operating_profit is None or not interest:
        return None
    return (operating_profit + (_num(other_income) or 0)) / interest


def icr_label(icr, interest):
    """Display label stored in icr_label: 'Debt Free' when interest = 0."""
    if not _num(interest):
        return "Debt Free"
    if _num(icr) is None:
        return None
    return "At Risk" if icr < ICR_WARNING else "Covered"


def icr_warning_flag(icr):
    """True if ICR < 1.5 (risk of not covering interest)."""
    icr = _num(icr)
    return bool(icr is not None and icr < ICR_WARNING)


def net_debt(borrowings, investments):
    """borrowings - investments (investments used as liquid-asset proxy)."""
    borrowings = _num(borrowings)
    if borrowings is None:
        return None
    return borrowings - (_num(investments) or 0)


def asset_turnover(sales, total_assets):
    """sales / total_assets. None if total_assets = 0."""
    sales, total_assets = _num(sales), _num(total_assets)
    if sales is None or not total_assets:
        return None
    return sales / total_assets


# ---------------- Per-share ----------------

def book_value_per_share(equity_capital, reserves, net_profit, eps):
    """Equity / shares outstanding, where shares = net_profit / eps."""
    equity = (_num(equity_capital) or 0) + (_num(reserves) or 0)
    net_profit, eps = _num(net_profit), _num(eps)
    if not net_profit or not eps:
        return None
    shares = net_profit / eps
    if shares <= 0:
        return None
    return equity / shares
