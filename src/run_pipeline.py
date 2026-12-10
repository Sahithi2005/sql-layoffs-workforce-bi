"""Run the layoffs SQL pipeline end to end.

    python src/run_pipeline.py --csv data/layoffs.csv --year 2022

Steps: ingest CSV -> staging -> clean/dedupe -> quality checks -> views -> export CSVs for Power BI.
"""
import argparse
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql"
VIEWS = ["v1_kpi_summary", "v2_monthly_trend", "v3_top_companies",
         "v4_industry_breakdown", "v5_geography_breakdown"]


def run_script(con, name):
    con.executescript((SQL_DIR / name).read_text())


def ingest(con, csv_path):
    df = pd.read_csv(csv_path)
    # Source dates are m/d/yyyy; store ISO strings so SQL can use SUBSTR/ORDER BY safely.
    for col in ("date", "date_added"):
        df[col] = pd.to_datetime(df[col], format="%m/%d/%Y", errors="coerce").dt.strftime("%Y-%m-%d")
    df.to_sql("layoffs_raw", con, if_exists="replace", index=False)
    return len(df)


def run(csv_path, db_path, year, export_dir):
    con = sqlite3.connect(db_path)
    raw_rows = ingest(con, csv_path)
    run_script(con, "01_staging.sql")
    run_script(con, "02_clean.sql")

    checks = pd.read_sql_query((SQL_DIR / "03_quality_checks.sql").read_text(), con)
    failed = checks[checks.failures > 0]
    run_script(con, "04_views.sql")

    export_dir = Path(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)
    for v in VIEWS:
        pd.read_sql_query(f"SELECT * FROM {v}", con).to_csv(export_dir / f"{v}.csv", index=False)

    kpi = pd.read_sql_query("SELECT * FROM v1_kpi_summary WHERE year = ?", con, params=(year,))
    raw_year = con.execute(
        "SELECT COUNT(*), COALESCE(SUM(total_laid_off),0) FROM layoffs_raw WHERE substr(date,1,4)=?",
        (str(year),)).fetchone()
    con.close()
    return {"raw_rows": raw_rows, "checks": checks, "failed": failed, "kpi": kpi, "raw_year": raw_year}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(ROOT / "data" / "layoffs.csv"))
    ap.add_argument("--db", default=str(ROOT / "layoffs.db"))
    ap.add_argument("--year", type=int, default=2022)
    ap.add_argument("--export-dir", default=str(ROOT / "exports"))
    a = ap.parse_args(argv)

    r = run(a.csv, a.db, a.year, a.export_dir)
    print(f"Ingested {r['raw_rows']} raw rows")
    print("\nData quality checks:\n", r["checks"].to_string(index=False))
    print(f"\n{a.year} BEFORE cleaning: {r['raw_year'][0]} rows, {int(r['raw_year'][1]):,} reported layoffs")
    print(f"{a.year} AFTER cleaning:\n", r["kpi"].to_string(index=False))
    print(f"\nExported {len(VIEWS)} views to {a.export_dir}")
    if len(r["failed"]):
        print("\nQUALITY CHECKS FAILED", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
