# SQL Pipeline & Workforce BI Dashboard

A reproducible SQL ETL (SQLite) over a tech/startup layoffs dataset, ending in five reporting views that feed a
Power BI dashboard.

## Pipeline
`data/layoffs.csv` -> `layoffs_raw` -> **staging** (`01_staging.sql`) -> **clean** (`02_clean.sql`: trim & standardise
text, standardise countries, `ROW_NUMBER()` de-duplication, NULLs kept and flagged - never imputed) ->
**quality checks** (`03_quality_checks.sql`) -> **5 views** (`04_views.sql`) -> CSV exports in `exports/`.

| View | Purpose |
|---|---|
| `v1_kpi_summary` | events, distinct companies, reported layoffs per year |
| `v2_monthly_trend` | layoffs by month |
| `v3_top_companies` | company ranking per year |
| `v4_industry_breakdown` | by industry |
| `v5_geography_breakdown` | by country |

## Results for 2022 (default `--year`)
| | Rows / events | Distinct companies | Reported layoffs |
|---|---|---|---|
| Raw 2022 rows | 1,231 | 1,065 | 165,269 |
| After cleaning | **1,229** | **1,064** | **164,319** |

Cleaning removed 2 genuine duplicate rows (Beyond Meat, Cazoo - the same event added twice) and merged one company
spelled with different casing. 410 events have no reported headcount; they stay `NULL` and are counted in
`events_without_count`, so totals never contain invented numbers.
The whole file spans 2020-03 to 2026-11 (4,675 rows); use `--year` to pick another year.

## Run
```bash
pip install -r requirements.txt
python src/run_pipeline.py --year 2022          # writes layoffs.db and exports/*.csv
python -m unittest discover -s tests -v
```
SQL uses window functions (needs SQLite >= 3.25, included with modern Python).

## Power BI
Import the five CSVs in `exports/` (Get Data -> Text/CSV), add a `year` slicer shared across pages, and build one page
per view: KPI cards (v1), line chart (v2), top-N bar (v3), treemap (v4), map/bar (v5).
Suggested measures: `Total Layoffs = SUM(v1_kpi_summary[reported_layoffs])`,
`Events = SUM(v1_kpi_summary[layoff_events])`.

## Data
`data/layoffs.csv` - layoffs dataset from Kaggle (layoffs.fyi-based). Check the source's terms before republishing.

## Dataset
Source, size and download steps: [`data/README.md`](data/README.md).
