"""Day 08 - 8 profitability ratio tests."""
import pytest
from src.analytics.ratios import (net_profit_margin, operating_profit_margin, opm_mismatch,
                                  return_on_equity, return_on_capital_employed, ebit,
                                  return_on_assets)


def test_net_profit_margin_normal():
    assert net_profit_margin(20, 200) == pytest.approx(10.0)


def test_net_profit_margin_zero_sales_returns_none():
    assert net_profit_margin(20, 0) is None


def test_roe_normal():
    assert return_on_equity(30, 50, 150) == pytest.approx(15.0)


def test_roe_negative_equity_returns_none():
    assert return_on_equity(30, 50, -100) is None


def test_roce_normal():
    e = ebit(80, 20)                      # PBT 80 + interest 20 = 100
    assert return_on_capital_employed(e, 100, 300, 100) == pytest.approx(20.0)


def test_roa_zero_assets_returns_none():
    assert return_on_assets(10, 0) is None


def test_opm_crosscheck_within_tolerance():
    opm = operating_profit_margin(25, 100)        # 25.0
    assert opm_mismatch(opm, 25.5) is False


def test_opm_crosscheck_mismatch_flagged():
    opm = operating_profit_margin(25, 100)        # 25.0
    assert opm_mismatch(opm, 28.0, "TEST", 2024) is True
