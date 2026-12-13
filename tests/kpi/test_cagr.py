"""Day 10 - 10 CAGR engine tests."""
import pytest
from src.analytics.cagr import (cagr, cagr_from_series, all_windows, OK, TURNAROUND,
                                DECLINE_TO_LOSS, BOTH_NEGATIVE, ZERO_BASE, INSUFFICIENT)


def test_normal_cagr():
    v, f = cagr(100, 200, 5)
    assert f == OK
    assert v == pytest.approx(14.8698, rel=1e-4)


def test_no_growth_is_zero():
    v, f = cagr(100, 100, 3)
    assert f == OK and v == pytest.approx(0.0)


def test_turnaround_flag():
    assert cagr(-50, 100, 5) == (None, TURNAROUND)


def test_decline_to_loss_flag():
    assert cagr(100, -20, 5) == (None, DECLINE_TO_LOSS)


def test_both_negative_flag():
    assert cagr(-100, -20, 5) == (None, BOTH_NEGATIVE)


def test_zero_base_flag():
    assert cagr(0, 100, 5) == (None, ZERO_BASE)


def test_insufficient_data_flag():
    assert cagr_from_series([100, 110, 120], 5) == (None, INSUFFICIENT)


def test_series_uses_correct_window():
    values = [50, 60, 100, 120, 150, 200]         # 6 years -> 5yr uses 50 -> 200
    v, f = cagr_from_series(values, 5)
    assert f == OK and v == pytest.approx(31.9508, rel=1e-4)


def test_missing_value_is_insufficient():
    assert cagr(None, 100, 5) == (None, INSUFFICIENT)


def test_all_windows_keys_and_flags():
    out = all_windows([100] * 6, "revenue")
    assert out["revenue_cagr_5yr_flag"] == OK
    assert out["revenue_cagr_10yr_flag"] == INSUFFICIENT
    assert "revenue_cagr_3yr" in out
