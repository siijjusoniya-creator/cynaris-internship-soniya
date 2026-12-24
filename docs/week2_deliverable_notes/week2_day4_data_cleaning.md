# Week 2 — Day 4: Data Cleaning

**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  
**Lesson:** `Week 2 — Day 4: Data Cleaning`

## Deliverables Linked
- Cleaned datasets:
  - [`data/cleaned_dataset.csv`](../../data/cleaned_dataset.csv) (2,044 x 24)
  - [`data/enrollments_cleaned.csv`](../../data/enrollments_cleaned.csv) (497 x 12, 3 duplicate pairs removed)
- Quality log: [`reports/cleaning_log.md`](../../reports/cleaning_log.md)
- Notebook: [`notebooks/data_cleaning.ipynb`](../../notebooks/data_cleaning.ipynb) (0 errors, before/after chart)
- Chart: [`reports/fig_cleaning_before_after.png`](../../reports/fig_cleaning_before_after.png)

## Checklist
- [x] Quantify missing values with `isnull().sum()`
- [x] Evaluate mean, median, mode, and forward-fill imputation strategies
- [x] Detect and cap outliers using IQR method (35 rows > 51.09h retained, flagged, capped)
- [x] Standardise string formatting (casing, whitespace, duplicates)
- [x] Document cleaning decisions & CIA time-series missingness notes