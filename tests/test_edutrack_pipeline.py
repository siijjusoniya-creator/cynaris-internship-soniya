"""Automated unit tests for src/edutrack_pipeline.py (Week 3 improved version)."""
from __future__ import annotations
import sys
import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import edutrack_pipeline as pipe  # noqa: E402


class TestEduTrackPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.stu_raw, cls.itr_raw, cls.enr_raw = pipe.extract()
        cls.stu, cls.itr, cls.enr, cls.meta = pipe.transform(cls.stu_raw, cls.itr_raw, cls.enr_raw)

    def test_students_schema_and_pk_uniqueness(self) -> None:
        self.assertEqual(len(self.stu), 500)
        self.assertTrue(self.stu["student_id"].is_unique)
        self.assertTrue(self.stu["student_id"].str.match(r"^STU-\d{4}$").all())
        self.assertEqual(int(self.stu.isna().sum().sum()), 0)

    def test_interactions_fk_integrity(self) -> None:
        self.assertEqual(len(self.itr), 2044)
        self.assertTrue(self.itr["interaction_id"].is_unique)
        self.assertTrue(set(self.itr["student_id"]).issubset(set(self.stu["student_id"])))

    def test_redundant_column_dropped(self) -> None:
        self.assertNotIn("certificate_earned", self.itr.columns)

    def test_mnar_missingness_preserved_and_imputed(self) -> None:
        # Raw MNAR missing counts preserved exactly
        self.assertEqual(int(self.itr["quiz_score"].isna().sum()), 234)
        self.assertEqual(int(self.itr["rating"].isna().sum()), 442)
        self.assertEqual(int(self.itr["quiz_score_missing"].sum()), 234)
        self.assertEqual(int(self.itr["rating_missing"].sum()), 442)
        # Modeled columns have zero nulls
        self.assertEqual(int(self.itr["quiz_score_imputed_median"].isna().sum()), 0)
        self.assertEqual(int(self.itr["rating_imputed_mode"].isna().sum()), 0)
        # 100% of missing quiz_score occur when completed == 'No'
        missing_rows = self.itr[self.itr["quiz_score_missing"] == 1]
        self.assertTrue((missing_rows["completed"] == "No").all())

    def test_iqr_outlier_detection_and_capping(self) -> None:
        ub = self.meta["iqr_upper_bound_hours"]
        self.assertEqual(int(self.itr["hours_outlier_flag"].sum()), 35)
        self.assertTrue((self.itr["hours_spent_capped"] <= ub).all())
        self.assertTrue((self.itr["hours_spent_capped"] >= 0).all())
        # Original high values kept intact in raw column
        self.assertGreater(float(self.itr["hours_spent"].max()), ub)

    def test_zero_target_leakage_in_at_risk_rule(self) -> None:
        # Verify Rule v0 produces identical scores if outcome columns are scrambled
        itr_tampered = self.itr_raw.copy()
        itr_tampered["completed"] = "Yes"
        itr_tampered["certificate_earned"] = "Yes"
        itr_tampered["rating"] = 5.0
        _, itr_t, _, _ = pipe.transform(self.stu_raw, itr_tampered, self.enr_raw)
        pd.testing.assert_series_equal(self.itr["at_risk_score_v0"], itr_t["at_risk_score_v0"])
        pd.testing.assert_series_equal(self.itr["at_risk_flag_v0"], itr_t["at_risk_flag_v0"])

    def test_enrollments_quarantine_and_deduplication(self) -> None:
        # Zero ID overlap with core EduTrack students
        self.assertEqual(len(set(self.enr["student_id"]) & set(self.stu["student_id"])), 0)
        # 3 duplicate (student_id, course) pairs removed -> 497 rows
        self.assertEqual(len(self.enr), 497)
        self.assertEqual(self.meta["enrollments_dups_removed"], 3)
        self.assertFalse(self.enr.duplicated(subset=["student_id", "course"]).any())
        self.assertEqual(int(self.enr["employment_outcome"].isna().sum()), 0)

    def test_quality_assertions_all_pass(self) -> None:
        checks = pipe.run_quality_checks(self.stu, self.itr, self.enr, self.meta["iqr_upper_bound_hours"])
        self.assertEqual(len(checks), 14)
        self.assertTrue(all(c["status"] == "PASS" for c in checks))

    def test_idempotency_across_repeated_runs(self) -> None:
        _, itr2, _, _ = pipe.transform(self.stu_raw, self.itr_raw, self.enr_raw)
        pd.testing.assert_frame_equal(self.itr, itr2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
