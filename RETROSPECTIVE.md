# Sprint 1 Retrospective: Data Foundation

**Project:** N100 Financial Intelligence Platform
**Epic:** 01 Data Ingestion & ETL (34 SP)
**Sprint goal:** nifty100.db loaded and validated: 10 tables from 12 source files, 16 DQ rules run, CRITICAL failures resolved.

## Delivered
- Day 1: Environment setup (dirs, venv, libraries, .env, Makefile)
- Day 2: loader.py with normalize_year() and normalize_ticker(), unit tests
- Day 3: Validator with 16 DQ rules, validation_failures.csv
- Day 4: schema.sql, 10 tables with PK/FK, PRAGMA foreign_keys = ON
- Day 5: Full load of all 12 files (7 core + 5 supplementary), load_audit.csv, FK check 0
- Day 6: Manual DQ review (5 random companies, year coverage, companies with < 5 years), loader fixes, re-run
- Day 7: exploratory_queries.sql, unit tests 0 failures, demo of output/nifty100.db

## Final numbers
| Item | Result |
|---|---|
| Tables | 10 |
| companies | 92 |
| profitandloss | ~1276 |
| balancesheet | ~1312 |
| cashflow | ~1187 |
| stock_prices | 5520 |
| FK violations | 0 |
| Unit tests | 36 passed, 0 failed |
| CRITICAL DQ failures open | 0 |

## What went well
- Normaliser functions and unit tests caught year and ticker format issues early.
- Running the DQ rules before loading made the foreign-key load clean.

## What was difficult
- 7 source files had a title banner row, so the real headers were on row 2 and the loader had to skip it.
- Reorganising files into src/etl and tests/etl broke imports, which we fixed with __init__.py and conftest.py.

## Action items for Sprint 2
- Keep tracking WARNING-level DQ items (OPM, balance, sales) in validation_failures.csv.
- Add a Makefile target to rebuild the database and run all tests in one command.