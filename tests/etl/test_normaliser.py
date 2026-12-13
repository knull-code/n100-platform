import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from loader import normalize_year, normalize_ticker


@pytest.mark.parametrize("raw, expected", [
    ("2023", 2023), (2023, 2023), (2023.0, 2023),
    ("2023-24", 2024), ("2023-2024", 2024), ("2023/24", 2024),
    ("FY23", 2023), ("FY2023", 2023), ("fy 23", 2023),
    ("Mar-2023", 2023), ("Mar-23", 2023), ("MAR 2023", 2023),
    ("  2022  ", 2022), (None, None), ("", None),
    ("abc", None), (float("nan"), None),
    ("Dec-2021", 2021), ("FY24", 2024), ("2019-20", 2020),
    ("Jun-19", 2019), ("2025", 2025), (" FY22 ", 2022),
])
def test_normalize_year(raw, expected):
    assert normalize_year(raw) == expected


@pytest.mark.parametrize("raw, expected", [
    ("RELIANCE", "RELIANCE"), ("reliance", "RELIANCE"),
    ("  tcs ", "TCS"), ("INFY.NS", "INFY"), ("infy.bo", "INFY"),
    ("HDFCBANK.NS ", "HDFCBANK"), (None, None), ("", None),
    ("   ", None), (float("nan"), None),
    ("sbin.ns", "SBIN"), ("ITC", "ITC"), ("  wipro.bo", "WIPRO"),
])
def test_normalize_ticker(raw, expected):
    assert normalize_ticker(raw) == expected
