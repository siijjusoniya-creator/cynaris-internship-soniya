# Data Cleaning Log — Week 2, Day 4 (`cleaning_log.md`)

**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  
**Project:** EduTrack Schools Network  
**Date:** 24 Dec 2026 *(Week 2 — Day 4: Data Cleaning deliverable)*  
**Outputs Generated:**
- `data/cleaned_dataset.csv` (`2,044` rows × `24` columns — joined `edutrack_students.csv` + `edutrack_interactions.csv`)
- `data/enrollments_cleaned.csv` (`497` rows × `12` columns — quarantined separate 2023–2024 cohort)
- `notebooks/data_cleaning.ipynb` (fully executed cleaning pipeline notebook)
- `reports/fig_cleaning_before_after.png` (visual before/after verification chart)

---

## 1. Before vs. After Data Quality Summary

| Table / Check | Metric | Before (Raw) | After (Cleaned) | Action Taken |
| :--- | :--- | ---: | ---: | :--- |
| `edutrack_students.csv` | Row count / Nulls / Exact dups | 500 / 0 / 0 | 500 / 0 / 0 | Verified PK `STU-xxxx`, standardized strings |
| `edutrack_interactions.csv` | Row count / Exact dups | 2044 / 0 | 2044 / 0 | 100% FK join to `edutrack_students.csv` |
| `edutrack_interactions.csv` | Null `quiz_score` (MNAR) | 234 (11.45%) | 0 in `quiz_score_imputed_median` *(raw kept)* | Created `quiz_score_missing` flag + course-median imputed col |
| `edutrack_interactions.csv` | Null `rating` (MNAR) | 442 (21.62%) | 0 in `rating_imputed_mode` *(raw kept)* | Created `rating_missing` flag + mode imputed col (`5`) |
| `edutrack_interactions.csv` | Redundant column `certificate_earned` | 1 redundant col | Dropped in cleaned view | 100% identical to `completed` (raw CSV preserved) |
| `edutrack_interactions.csv` | IQR outliers in `hours_spent` (`> 51.09`h) | 35 rows (max `62.6`h) | 0 in `hours_spent_capped` *(raw kept)* | Retained rows + added `hours_outlier_flag` + capped col |
| `da_edtech_enrollments.csv` | Duplicate `(student_id, course)` pairs | 3 | 0 | Kept latest `enrol_date` per pair (`497` rows remain) |
| `da_edtech_enrollments.csv` | Null `score_pct` | 130 (26.0%) | 0 in `score_pct_imputed_median` *(raw kept)* | Added `score_pct_missing` flag + median imputed col |
| `da_edtech_enrollments.csv` | Null `employment_outcome` | 107 (21.4%) | 0 | Filled with explicit category `'Unknown'` |

---

## 2. Missing Values Audit (`isnull().sum()`) & Imputation Strategies

All 4 missing-value strategies required by Week 2 Day 4 were evaluated:

1. **Mean Imputation (Evaluated):** `quiz_score` global mean = **`62.9`**. *Decision:* Not used as primary strategy because `quiz_score` is slightly skewed and MNAR (100% of nulls occur in `completed='No'`).
2. **Median Imputation (Selected for numeric modeling):** `quiz_score` global median = **`62.0`**. *Decision:* Applied **group-wise course median** (`quiz_score_imputed_median`) alongside binary flag **`quiz_score_missing`**, preserving dropout signal and course difficulty differences while keeping original `quiz_score` intact for unbiased BI averages.
3. **Mode Imputation (Selected for ordinal rating):** `rating` mode = **`5`** (1–5 scale). *Decision:* Applied to `rating_imputed_mode` alongside binary flag **`rating_missing`**. Raw `rating` remains untouched for descriptive reporting.
4. **Forward-Fill (`ffill`, Evaluated):** Tested ordered by `(student_id, enrollment_date)` — leaves **`67`** nulls unresolved (first enrollment per student has no prior score). *Decision:* Best suited for ordered time-series logs rather than independent course enrollments.
5. **Categorical Label Fill:** In `da_edtech_enrollments.csv`, missing `employment_outcome` (107 rows) was filled with `'Unknown'` rather than mode so employment stats remain transparent.

---

## 3. Outlier Detection & Capping (IQR Method)

Using Tukey's IQR rule (`[Q1 − 1.5×IQR, Q3 + 1.5×IQR]`) on `hours_spent`:
- `Q1` = `11.28` hrs · `Q3` = `27.20` hrs · `IQR` = `15.92` hrs
- Lower bound = `-12.61` hrs (0 negative rows)
- Upper bound = **`51.09` hrs**
- Outliers detected: **`35` rows** (max raw = `62.6` hrs)
- **Decision:** **Do NOT delete** these 35 rows because they represent legitimate high-effort learners (especially in high-friction courses like `CRS-012`). Instead, flagged them (`hours_outlier_flag = 1`) and created a Winsorized column `hours_spent_capped` capped at `51.09` hrs. Mean `hours_spent` moved minimally from **`20.44`h → `20.36`h**, preserving sample size (`2,044` rows).

---

## 4. String Standardization & Schema Integrity Checks

- Stripped leading/trailing whitespace and collapsed repeated internal spaces across all string columns in all 3 files.
- Standardized casing: IDs (`student_id`, `interaction_id`, `course_id`, `enrol_id`) → `UPPERCASE`; `email` → `lowercase`; `city`, `device`, `completed`, `mode`, `employment_outcome` → `Title Case`.
- Rows altered by string standardization: `0` (confirmed raw EduTrack strings were already clean; standardization ensures future CSV drops won't break joins/filters).
- Date logic checks: **0** rows with `last_activity_date < enrollment_date`; **0** rows with `enrollment_date < joined_date`.
- Cross-file join check: `edutrack_students.csv` ↔ `edutrack_interactions.csv` = **500/500 match**. `da_edtech_enrollments.csv` uses `ST-xxxxx` IDs (0% overlap) and remains quarantined in `enrollments_cleaned.csv`.

---

## 5. CIA Research Note (Time-Series Missing Values)

*Question:* *"What is the best strategy for handling missing values in a time-series dataset?"*
- Avoid plain global mean/median imputation (destroys temporal trend & autocorrelation).
- Prefer **forward-fill (`ffill`)** for step/carry-over metrics (e.g., last known status), **linear or time-based interpolation** for smooth continuous signals, and **seasonal decomposition/lag imputation** when strong weekly/monthly seasonality exists—always paired with a **missingness indicator flag** when gaps may be informative (MNAR).
