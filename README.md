# EduTrack Schools Network — Data Analyst Internship

**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  
**Programme:** 15 Dec 2026 → 15 Mar 2027 (3-Month Programme)  
**Client Project:** `EduTrack Schools Network` (15 schools, ~500 staff, Bengaluru)  
**Portal Progress:** Client Project Week 1 (`85/100 ✓`) & Week 2 (`88/100 ✓`) Approved (`2/12` milestones)

---

## Repository / Folder Structure

```text
├── data/
│   ├── edutrack_students.csv           # Raw: 500 students (STU-0001..0500)
│   ├── edutrack_interactions.csv       # Raw: 2,044 course interactions (100% FK match)
│   ├── da_edtech_enrollments.csv       # Raw: 500 separate 2023–2024 cohort rows (ST-xxxxx)
│   ├── cleaned_dataset.csv             # Day 4: Cleaned & merged students + interactions (2,044 x 24)
│   ├── enrollments_cleaned.csv         # Day 4: Deduplicated & cleaned separate cohort (497 x 12)
│   └── edutrack.db                     # Local SQLite database built from EduTrack CSVs
├── sql/
│   └── week1_edutrack_sql_practice.sql # Week 1 SQL queries (SELECT/WHERE, JOIN, GROUP BY/HAVING, CTEs)
├── records/
│   └── portal_records_and_progress.md  # Verified Cynaris portal milestones, logs, timings & checklist
├── notebooks/
│   ├── visualisations.ipynb            # Week 2 Day 1: 5 core chart types + PNG exports
│   ├── advanced_pandas.ipynb           # Week 2 Day 2: merge (all joins), pivot_table, melt, chaining
│   ├── eda_report.ipynb                # Week 2 Day 3: Full EDA, heatmap, stats & 5 insights
│   └── data_cleaning.ipynb             # Week 2 Day 4: Missingness, imputation, IQR capping, QA
├── reports/
│   ├── Week1_EduTrack_Milestone_Report.pdf   # Submitted & Approved (85/100)
│   ├── Week2_EduTrack_Approach_and_Risks.pdf # Submitted & Approved (88/100)
│   ├── cleaning_log.md                       # Day 4 before/after data quality log
│   ├── attendance_and_worklog_summary.md     # Week 1 & Week 2 Mon–Fri timings & log index
│   ├── week1_milestone_report.html / week1_milestone_summary.txt
│   ├── week2_approach_risks.html / week2_milestone_summary.txt
│   ├── fig_data_completeness.png
│   ├── fig_course_completion.png
│   ├── fig_cleaning_before_after.png
│   └── w2d1_charts/                    # 5 exported PNG charts from Day 1
└── src/                                # Reproducible Python generators
    ├── build_week1_report.py
    ├── build_week2_milestone.py
    ├── build_w2d1_visualisations.py
    ├── build_w2d2_advanced_pandas.py
    ├── build_eda_notebook.py
    ├── build_w2d4_cleaning.py
    └── run_notebooks.py
```

---

## Completed Deliverables Summary

| Module | Deliverable | Status | Key Highlights |
| :--- | :--- | :--- | :--- |
| **Client Project — Week 1** | `Week1_EduTrack_Milestone_Report.pdf` | **Approved (85/100)** | Restated brief, 5 analytical questions, 3-CSV inventory, 12-week roadmap |
| **Client Project — Week 2** | `Week2_EduTrack_Approach_and_Risks.pdf` | **Approved (88/100)** | Architecture, tool stack for C1–C4, provenance/cleaning plan, 6 risks, 5 mentor questions |
| **Week 2 — Day 1** | `visualisations.ipynb` + 5 PNGs | **Complete** | Line, Bar, Scatter, Histogram, Box plot on EduTrack data |
| **Week 2 — Day 2** | `advanced_pandas.ipynb` | **Complete** | `pd.merge` (inner/left/right/outer/cross), `pivot_table`, `melt`, method chaining |
| **Week 2 — Day 3** | `eda_report.ipynb` | **Complete** | Profile, summary stats, MNAR check, correlation heatmap, 5 business insights |
| **Week 2 — Day 4** | `cleaned_dataset.csv`, `cleaning_log.md`, `data_cleaning.ipynb` | **Complete** | Mean/median/mode/ffill comparison, IQR outlier flag + capping, string standardization |

---

## Key Data Findings

- **Clean join:** `edutrack_students.csv` ↔ `edutrack_interactions.csv` match **500/500** (`STU-xxxx`).
- **Separate cohort:** `da_edtech_enrollments.csv` uses `ST-xxxxx` IDs (**0% overlap**) — quarantined in `enrollments_cleaned.csv` with 3 duplicate `(student_id, course)` pairs removed.
- **MNAR missingness:** 100% of missing `quiz_score` (`234`) and `rating` (`442`) occur when `completed = 'No'`; preserved via binary flags (`quiz_score_missing`, `rating_missing`).
- **Outliers & friction:** 35 `hours_spent` IQR outliers (`> 51.09h`) retained, flagged, and Winsorized. Completion spans **78.6% (`CRS-003`)** down to **34.6% (`CRS-012`, 29.9h avg effort)**.

---

## Reproducing Locally

```bash
pip install pandas numpy matplotlib seaborn scipy nbformat ipykernel nbconvert
python src/build_w2d4_cleaning.py
python src/build_week1_report.py
python src/build_week2_milestone.py
```
