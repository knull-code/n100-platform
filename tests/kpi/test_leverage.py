"""Day 09 - 8 leverage & efficiency tests."""
import pytest
from src.analytics.ratios import (debt_to_equity, high_leverage_flag, interest_coverage,
                                  icr_label, icr_warning_flag, net_debt, asset_turnover)


def test_de_debt_free_returns_zero_not_none():
    assert debt_to_equity(0, 100, 200) == 0.0


def test_de_normal():
    assert debt_to_equity(150, 100, 200) == pytest.approx(0.5)


def test_icr_zero_interest_returns_none():
    assert interest_coverage(100, 10, 0) is None


def test_icr_label_debt_free():
    assert icr_label(None, 0) == "Debt Free"


def test_high_de_flag_non_financial():
    assert high_leverage_flag(6.2, is_financial=False) is True


def test_high_de_flag_suppressed_for_financials():
    assert high_leverage_flag(9.0, is_financial=True) is False


def test_icr_warning_below_1_5():
    icr = interest_coverage(12, 0, 10)            # 1.2
    assert icr_warning_flag(icr) is True


def test_net_debt_and_asset_turnover():
    assert net_debt(500, 200) == 300
    assert asset_turnover(300, 0) is None
