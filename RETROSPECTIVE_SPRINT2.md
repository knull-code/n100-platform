# Sprint 2 Retrospective: Financial Ratio Engine

**Project:** N100 Financial Intelligence Platform
**Epic:** 02 Financial Ratio Engine (42 SP), Days 08-14
**Sprint goal:** 50+ KPIs for all 92 companies across all years, financial_ratios fully populated, edge cases handled and logged, all KPI unit tests passing.

## Delivered
- `src/analytics/ratios.py`: profitability, leverage, efficiency and per-share ratios
- `src/analytics/cagr.py`: CAGR engine with all 6 edge-case flags
- `src/analytics/cashflow_kpis.py`: FCF, CFO quality, CapEx intensity, FCF conversion, 8-pattern capital allocation
- `build_ratios.py`: runs the engine and writes `financial_ratios`, `output/capital_allocation.csv`, `output/ratio_edge_cases.log`
- `tests/kpi/`: 26 formula unit tests (8 profitability, 8 leverage, 10 CAGR)
- `day14_checks.py`: exit-criteria checks, screener preview, 5-company demo

## Final numbers
| Item | Result |
|---|---|
| financial_ratios rows | 1,073 (need >= 1,100) |
| KPI columns null-only | 0 |
| KPI unit tests | 26 passed, 0 failed |
| Edge-case log entries | 362 (all with category + explanation) |
| Screener ROE > 15% and D/E < 1 | 38 companies (need 15-50) |
| Financials carve-out | 23 companies (task spec says 19; sectors table tags 23 - to confirm with team lead) |
| Manual spot-check (3 companies) | ROE and 5-yr revenue CAGR within 0.1% |

## Formula decisions (team knowledge base)
| KPI | Formula | Edge-case rule |
|---|---|---|
| Net profit margin | net_profit / sales x 100 | NULL if sales = 0 |
| Operating margin | operating_profit / sales x 100 | logged if > 1 point from opm_percentage |
| ROE | net_profit / (equity_capital + reserves) x 100 | NULL if equity <= 0 (logged as NEGATIVE_EQUITY) |
| ROCE | EBIT / (equity + reserves + borrowings) x 100, EBIT = PBT + interest | Financials judged vs sector median (`roce_vs_sector_pp`) |
| ROA | net_profit / total_assets x 100 | NULL if total_assets = 0 |
| Debt-to-equity | borrowings / (equity + reserves) | 0 (not NULL) when debt-free |
| High leverage flag | D/E > 5 | suppressed for Financials (banks, NBFCs, insurance) |
| Interest coverage | (operating_profit + other_income) / interest | NULL if interest = 0, `icr_label` = "Debt Free"; warning flag if < 1.5 |
| Net debt | borrowings - investments | investments used as liquid-asset proxy |
| Asset turnover | sales / total_assets | NULL if total_assets = 0 |
| Book value per share | (equity + reserves) / (net_profit / EPS) | NULL if shares cannot be derived |
| CAGR (3/5/10 yr) | ((end/start)^(1/n) - 1) x 100, start = value exactly n years earlier | flags: TURNAROUND, DECLINE_TO_LOSS, BOTH_NEGATIVE, ZERO_BASE, INSUFFICIENT |
| Free cash flow | CFO + CFI | negative allowed |
| CFO quality | average CFO / PAT over last 5 years | > 1 High Quality, 0.5-1 Moderate, < 0.5 Accrual Risk |
| CapEx intensity | abs(CFI) / sales x 100 | < 3 Asset Light, 3-8 Moderate, > 8 Capital Intensive |
| Composite quality score | 4 x 25 points: ROE, D/E, CFO quality, 5-yr revenue CAGR | Financials get a neutral 12.5 for D/E |

## Edge-case resolutions
- Source `roe_percentage` values that look like ratios rather than percentages (e.g. TCS 0.52) are logged as **data source issue**. The engine value is used for analytics and the source value is kept for display only.
- ROCE / ROE gaps caused by average-vs-year-end capital are logged as **version difference**.
- Bank ROCE gaps are logged as **formula discrepancy**, because capital employed isn't comparable for lenders.

## What went well
- Pure functions with no database access made the 26 unit tests simple and fast.

## What was difficult
- Source files had rows with no year (TTM / blank rows) that crashed the engine; now skipped and logged as data source issue.
- Source roe_percentage / roce_percentage values differ from engine values (average vs year-end capital, some corrupt values like TCS 0.52).

## Action items for Sprint 3
- Confirm the Financials list (19 vs 23) with the team lead.
- Add a Makefile `ratios` target: python build_ratios.py && python day14_checks.py
