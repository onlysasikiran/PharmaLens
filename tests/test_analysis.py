import re
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.analyze import analyze, percentile_rank
from src.clean import clean
from src.run import run
from src.simulate import simulate
from src.study import ROOT


class BenchmarkTests(unittest.TestCase):
    def test_simulation_and_cleaning(self):
        raw = simulate()
        pd.testing.assert_frame_equal(raw, simulate())
        data, log, excluded = clean(raw)
        self.assertEqual(len(raw), 32)
        self.assertEqual(len(data), 30)
        self.assertEqual(data["segment"].value_counts().to_dict(), {"Small": 10, "Mid-sized": 10, "Large": 10})
        self.assertEqual(log["action"].value_counts().to_dict(), {"normalized": 3, "missing": 2, "invalid": 2, "excluded": 2})
        self.assertEqual(excluded["response_id"].tolist(), ["R031", "R032"])
        self.assertEqual(data.loc[data["company_id"] == "P008", "adoption_pct"].item(), 57)
        self.assertTrue(pd.isna(data.loc[data["company_id"] == "P021", "automation_pct"].item()))

    def test_peer_exclusion_and_valid_counts(self):
        data, _, _ = clean(simulate())
        scorecard, crosstabs, coverage = analyze(data)
        card = scorecard.query("cohort == 'All peers'").set_index("metric")
        self.assertEqual(coverage["peer_companies"].tolist(), [29, 10, 9, 10])
        self.assertEqual(len(scorecard), 32)
        for metric, n, median, gap in [
            ("adoption_pct", 29, 58, 7),
            ("training_pct", 28, 54.5, -29.5),
            ("governance_score", 28, 3, -1),
            ("automation_pct", 28, 60.5, -15.5),
        ]:
            self.assertEqual(card.loc[metric, ["peer_n", "peer_median", "gap"]].tolist(), [n, median, gap])
        totals = crosstabs.groupby(["cohort", "field"])["peer_share"].sum()
        np.testing.assert_allclose(totals, 1)

    def test_suppression_and_missing_company_x(self):
        data, _, _ = clean(simulate())
        short_sample = data.loc[data["company_id"].isin(["CX", "P001", "P002", "P003", "P004"])]
        scorecard, crosstabs, coverage = analyze(short_sample)
        self.assertTrue(scorecard["status"].eq("Suppressed").all())
        self.assertTrue(scorecard[["peer_median", "gap", "percentile_rank"]].isna().all().all())
        self.assertTrue(crosstabs[["peer_share", "peer_count"]].isna().all().all())
        self.assertTrue(coverage["team_median"].isna().all())

        data.loc[data["company_id"] == "CX", "adoption_pct"] = pd.NA
        scorecard, _, _ = analyze(data)
        row = scorecard.query("cohort == 'All peers' and metric == 'adoption_pct'").iloc[0]
        self.assertEqual(row.status, "Company X missing")
        self.assertEqual(row.peer_median, 58)
        self.assertTrue(pd.isna(row.gap))

    def test_percentile_bounds_and_ties(self):
        values = [1, 1, 2, 3, 4, 4, 4, 5, 8, 11]
        self.assertAlmostEqual(percentile_rank(values, 4), 4 / 9, places=8)
        self.assertAlmostEqual(percentile_rank(values, 5.43), (7 + 0.43 / 3) / 9, places=8)
        self.assertEqual(percentile_rank(values, 0), 0)
        self.assertEqual(percentile_rank(values, 12), 1)

    def test_checked_in_csvs_and_survey(self):
        with tempfile.TemporaryDirectory() as temp:
            run(Path(temp))
            for folder in [Path(temp) / "raw", Path(temp) / "processed"]:
                for generated in folder.glob("*.csv"):
                    saved = ROOT / "data" / folder.name / generated.name
                    self.assertEqual(generated.read_bytes(), saved.read_bytes(), generated.name)
        survey = (ROOT / "survey" / "questionnaire.txt").read_text()
        self.assertEqual(survey.count("[[Question:"), 15)
        self.assertEqual(survey.count("[[Block:"), 5)
        codes = pd.read_csv(ROOT / "survey" / "codebook.csv")
        self.assertEqual(re.findall(r"\[\[ID:(Q\d{2})\]\]", survey), codes["question"].tolist())


if __name__ == "__main__":
    unittest.main()
