# W2D6: Data Governance — Quality, Contracts & Great Expectations

**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  
**Date:** 26 Dec 2026  
**Note:** There is no separate lesson quiz page for W2D6 on `/candidate/learn` (it appears only as Day 6 on Work Log `/candidate/worklog/77`). This standalone deliverable implements a practical **Data Quality Contract** and automated validation suite on the EduTrack cleaned datasets.

---

## 1. Automated Data Contract Validation Results (`14/14` Passed)

| Dataset | Expectation Check | Status | Evidence |
| :--- | :--- | :--- | :--- |
| `cleaned_dataset` | `expect_table_row_count_to_equal_2044` | **PASS ✓** | `rows=2044` |
| `cleaned_dataset` | `expect_column_values_to_be_unique(interaction_id)` | **PASS ✓** | `unique=2044` |
| `cleaned_dataset` | `expect_column_values_to_not_be_null(student_id)` | **PASS ✓** | `nulls=0` |
| `cleaned_dataset` | `expect_column_values_to_match_regex(student_id, ^STU-\d{4}$)` | **PASS ✓** | `regex=^STU-\d{4}$` |
| `cleaned_dataset` | `expect_column_values_to_be_between(completion_pct, 0, 100)` | **PASS ✓** | `min=5, max=100` |
| `cleaned_dataset` | `expect_column_values_to_be_between(quiz_score_imputed_median, 0, 100)` | **PASS ✓** | `nulls=0` |
| `cleaned_dataset` | `expect_column_values_to_be_between(hours_spent_capped, 0, 51.09)` | **PASS ✓** | `max=51.09` |
| `cleaned_dataset` | `expect_column_values_to_be_in_set(device)` | **PASS ✓** | `values=['Desktop', 'Mobile', 'Tablet']` |
| `cleaned_dataset` | `expect_column_values_to_be_in_set(completed)` | **PASS ✓** | `values=['No', 'Yes']` |
| `cleaned_dataset` | `expect_column_values_to_be_non_negative(duration_days)` | **PASS ✓** | `min=1` |
| `enrollments_cleaned` | `expect_table_row_count_to_equal_497` | **PASS ✓** | `rows=497` |
| `enrollments_cleaned` | `expect_compound_columns_to_be_unique(student_id, course)` | **PASS ✓** | `dups=0` |
| `enrollments_cleaned` | `expect_column_values_to_not_be_null(employment_outcome)` | **PASS ✓** | `nulls=0` |
| `enrollments_cleaned` | `expect_column_values_to_be_in_set(mode)` | **PASS ✓** | `values=['Hybrid', 'Offline', 'Online']` |

*(Machine-readable contract saved alongside as `edutrack_data_contract_v1.json`.)*

---

## 2. Data Governance Pillars Applied to EduTrack

1. **Data Quality Dimensions:**
   - *Completeness:* Tracked raw nulls (`quiz_score` 11.5%, `rating` 21.6%) with explicit binary MNAR flags.
   - *Uniqueness:* Verified `interaction_id` & `student_id` uniqueness; deduplicated 3 `(student_id, course)` pairs in `enrollments_cleaned.csv`.
   - *Validity:* Enforced numeric bounds (`completion_pct` 0–100, `hours_spent_capped` ≤ 51.09h) and regex key formats (`^STU-\d{4}$`).
   - *Consistency:* Confirmed 0 negative durations (`last_activity_date >= enrollment_date`) and isolated incompatible `ST-xxxxx` IDs.
2. **Schema & Data Contracts:**
   - Producer → Consumer contract defines required column names, types, allowed enums, and nullability rules before Week 3 SQLite/dashboard ingestion.
3. **Privacy & PII Handling:**
   - `email` and `name` columns exist in `edutrack_students.csv` — dashboards & public reports should expose only anonymized `student_id` or aggregated school/city/track metrics.
4. **Lineage & Versioning:**
   - Raw CSVs remain immutable; cleaning/contract scripts live under `src/`; every transformation logs counts before/after.
