import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import run_pipeline  # noqa: E402

COLS = ["company", "location", "total_laid_off", "date", "percentage_laid_off",
        "industry", "source", "stage", "funds_raised", "country", "date_added"]

ROWS = [
    # exact duplicate (re-added later) -> should collapse to one
    ["Acme", "Austin", 100, "3/1/2022", 0.1, "Retail", "x", "Series A", 50, "United States", "3/1/2022"],
    ["Acme", "Austin", 100, "3/1/2022", 0.1, "Retail", "x", "Series A", 50, "United States", "9/9/2023"],
    # same company, different casing/whitespace, different event -> one company
    [" acme ", "Austin", 40, "5/2/2022", None, "Retail", "x", "Series A", 50, "United States", "5/2/2022"],
    # country standardisation + missing count kept as NULL
    ["Zed", "Dubai", None, "6/6/2022", 0.2, "Finance", "x", "Seed", None, "UAE", "6/6/2022"],
    # different year
    ["Old", "Paris", 10, "1/1/2021", None, "", "x", None, None, "France", "1/1/2021"],
]


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        tmp = Path(cls.tmp.name)
        pd.DataFrame(ROWS, columns=COLS).to_csv(tmp / "in.csv", index=False)
        cls.result = run_pipeline.run(tmp / "in.csv", tmp / "t.db", 2022, tmp / "out")
        cls.tmp_path = tmp

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_quality_checks_pass(self):
        self.assertEqual(len(self.result["failed"]), 0)

    def test_dedupe_and_company_standardisation(self):
        k = self.result["kpi"].iloc[0]
        self.assertEqual(k.layoff_events, 3)   # 4 raw 2022 rows - 1 duplicate
        self.assertEqual(k.companies, 2)       # Acme (3 spellings) + Zed
        self.assertEqual(k.reported_layoffs, 140)

    def test_missing_counts_not_imputed(self):
        self.assertEqual(self.result["kpi"].iloc[0].events_without_count, 1)

    def test_exports_written(self):
        for v in run_pipeline.VIEWS:
            self.assertTrue((self.tmp_path / "out" / f"{v}.csv").exists())

    def test_country_standardised(self):
        geo = pd.read_csv(self.tmp_path / "out" / "v5_geography_breakdown.csv")
        self.assertIn("United Arab Emirates", set(geo.country))
        self.assertNotIn("UAE", set(geo.country))


if __name__ == "__main__":
    unittest.main()
