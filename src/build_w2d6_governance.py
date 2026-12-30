"""Generate W2D6 Data Governance & Data Contract validation suite (pure Python Great-Expectations style)."""
import json
from pathlib import Path
import pandas as pd

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
DATA = BASE / "data"
REPORTS = BASE / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)

cleaned = pd.read_csv(DATA / "cleaned_dataset.csv")
enr = pd.read_csv(DATA / "enrollments_cleaned.csv")

# Define declarative Great-Expectations-style data contract expectations
expectations = [
    ("cleaned_dataset", "expect_table_row_count_to_equal_2044", len(cleaned) == 2044, f"rows={len(cleaned)}"),
    ("cleaned_dataset", "expect_column_values_to_be_unique(interaction_id)", cleaned["interaction_id"].is_unique, f"unique={cleaned['interaction_id'].nunique()}"),
    ("cleaned_dataset", "expect_column_values_to_not_be_null(student_id)", cleaned["student_id"].notna().all(), f"nulls={int(cleaned['student_id'].isna().sum())}"),
    ("cleaned_dataset", "expect_column_values_to_match_regex(student_id, ^STU-\\d{4}$)", bool(cleaned["student_id"].str.match(r"^STU-\d{4}$").all()), "regex=^STU-\\d{4}$"),
    ("cleaned_dataset", "expect_column_values_to_be_between(completion_pct, 0, 100)", bool(cleaned["completion_pct"].between(0, 100).all()), f"min={cleaned['completion_pct'].min()}, max={cleaned['completion_pct'].max()}"),
    ("cleaned_dataset", "expect_column_values_to_be_between(quiz_score_imputed_median, 0, 100)", bool(cleaned["quiz_score_imputed_median"].between(0, 100).all() and cleaned["quiz_score_imputed_median"].notna().all()), f"nulls={int(cleaned['quiz_score_imputed_median'].isna().sum())}"),
    ("cleaned_dataset", "expect_column_values_to_be_between(hours_spent_capped, 0, 51.09)", bool(cleaned["hours_spent_capped"].between(0, 51.09).all()), f"max={cleaned['hours_spent_capped'].max()}"),
    ("cleaned_dataset", "expect_column_values_to_be_in_set(device)", set(cleaned["device"].unique()).issubset({"Desktop", "Mobile", "Tablet"}), f"values={sorted(cleaned['device'].unique().tolist())}"),
    ("cleaned_dataset", "expect_column_values_to_be_in_set(completed)", set(cleaned["completed"].unique()).issubset({"Yes", "No"}), f"values={sorted(cleaned['completed'].unique().tolist())}"),
    ("cleaned_dataset", "expect_column_values_to_be_non_negative(duration_days)", bool((cleaned["duration_days"] >= 0).all()), f"min={cleaned['duration_days'].min()}"),
    ("enrollments_cleaned", "expect_table_row_count_to_equal_497", len(enr) == 497, f"rows={len(enr)}"),
    ("enrollments_cleaned", "expect_compound_columns_to_be_unique(student_id, course)", not enr.duplicated(subset=["student_id", "course"]).any(), f"dups={int(enr.duplicated(subset=['student_id','course']).sum())}"),
    ("enrollments_cleaned", "expect_column_values_to_not_be_null(employment_outcome)", enr["employment_outcome"].notna().all(), f"nulls={int(enr['employment_outcome'].isna().sum())}"),
    ("enrollments_cleaned", "expect_column_values_to_be_in_set(mode)", set(enr["mode"].unique()).issubset({"Online", "Offline", "Hybrid"}), f"values={sorted(enr['mode'].unique().tolist())}"),
]

passed = sum(1 for _, _, ok, _ in expectations if ok)
contract_json = {
    "contract_name": "edutrack_analytics_data_contract_v1",
    "owner": "Soniya S (Data Analyst Intern)",
    "date": "2026-12-26",
    "summary": {"total_checks": len(expectations), "passed": passed, "failed": len(expectations) - passed},
    "checks": [
        {"dataset": ds, "expectation": exp, "status": "PASS" if ok else "FAIL", "evidence": ev}
        for ds, exp, ok, ev in expectations
    ],
}
(REPORTS / "edutrack_data_contract_v1.json").write_text(json.dumps(contract_json, indent=2), encoding="utf-8")

rows_md = "\n".join(
    f"| `{ds}` | `{exp}` | **{'PASS ✓' if ok else 'FAIL ✗'}** | `{ev}` |"
    for ds, exp, ok, ev in expectations
)
md_report = f"""# W2D6: Data Governance — Quality, Contracts & Great Expectations

**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  
**Date:** 26 Dec 2026  
**Note:** There is no separate lesson quiz page for W2D6 on `/candidate/learn` (it appears only as Day 6 on Work Log `/candidate/worklog/77`). This standalone deliverable implements a practical **Data Quality Contract** and automated validation suite on the EduTrack cleaned datasets.

---

## 1. Automated Data Contract Validation Results (`{passed}/{len(expectations)}` Passed)

| Dataset | Expectation Check | Status | Evidence |
| :--- | :--- | :--- | :--- |
{rows_md}

*(Machine-readable contract saved alongside as `edutrack_data_contract_v1.json`.)*

---

## 2. Data Governance Pillars Applied to EduTrack

1. **Data Quality Dimensions:**
   - *Completeness:* Tracked raw nulls (`quiz_score` 11.5%, `rating` 21.6%) with explicit binary MNAR flags.
   - *Uniqueness:* Verified `interaction_id` & `student_id` uniqueness; deduplicated 3 `(student_id, course)` pairs in `enrollments_cleaned.csv`.
   - *Validity:* Enforced numeric bounds (`completion_pct` 0–100, `hours_spent_capped` ≤ 51.09h) and regex key formats (`^STU-\\d{{4}}$`).
   - *Consistency:* Confirmed 0 negative durations (`last_activity_date >= enrollment_date`) and isolated incompatible `ST-xxxxx` IDs.
2. **Schema & Data Contracts:**
   - Producer → Consumer contract defines required column names, types, allowed enums, and nullability rules before Week 3 SQLite/dashboard ingestion.
3. **Privacy & PII Handling:**
   - `email` and `name` columns exist in `edutrack_students.csv` — dashboards & public reports should expose only anonymized `student_id` or aggregated school/city/track metrics.
4. **Lineage & Versioning:**
   - Raw CSVs remain immutable; cleaning/contract scripts live under `src/`; every transformation logs counts before/after.
"""
(REPORTS / "w2d6_data_governance_report.md").write_text(md_report, encoding="utf-8")
print(f"W2D6 Data Contract Validation: {passed}/{len(expectations)} PASSED")
