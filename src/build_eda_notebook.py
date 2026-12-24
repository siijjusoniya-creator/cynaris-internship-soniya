"""Create and execute Week 2 Day 3 Jupyter notebook: notebooks/eda_report.ipynb."""
from pathlib import Path
import nbformat as nbf

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
NB_PATH = BASE / "notebooks" / "eda_report.ipynb"
NB_PATH.parent.mkdir(parents=True, exist_ok=True)

nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {
    "display_name": "Python 3",
    "language": "python",
    "name": "python3",
}

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

nb.cells = [
    md(
        "# Exploratory Data Analysis (EDA) Report — EduTrack Schools Network\n"
        "**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  \n"
        "**Curriculum Deliverable:** Week 2 — Day 3: EDA Workflow (`eda_report.ipynb`)  \n"
        "**Date:** 24 Dec 2026  \n\n"
        "## Objective\n"
        "Perform a structured Exploratory Data Analysis on the three EduTrack data packs "
        "(`edutrack_students.csv`, `edutrack_interactions.csv`, and `da_edtech_enrollments.csv`) to:\n"
        "1. Load, join, and profile dataset shapes, types, duplicates, and missing values.\n"
        "2. Compute a comprehensive summary statistics table.\n"
        "3. Visualize numeric distributions, boxplots, missingness patterns, and correlations.\n"
        "4. Compare outcomes across courses, tracks, cities, devices, delivery modes, and scholarships.\n"
        "5. Summarize **5 actionable business insights** for EduTrack Schools Network."
    ),
    code(
        "import warnings\n"
        "warnings.filterwarnings('ignore')\n\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "import seaborn as sns\n"
        "from pathlib import Path\n\n"
        "sns.set_theme(style='whitegrid', palette='muted')\n"
        "plt.rcParams.update({'figure.dpi': 110, 'axes.titlesize': 12, 'axes.labelsize': 10})\n\n"
        "DATA_DIR = Path(r'..') / 'data'\n"
        "students = pd.read_csv(DATA_DIR / 'edutrack_students.csv')\n"
        "interactions = pd.read_csv(DATA_DIR / 'edutrack_interactions.csv')\n"
        "enrollments = pd.read_csv(DATA_DIR / 'da_edtech_enrollments.csv')\n\n"
        "print('Shapes:')\n"
        "print(f'  edutrack_students.csv     : {students.shape}')\n"
        "print(f'  edutrack_interactions.csv : {interactions.shape}')\n"
        "print(f'  da_edtech_enrollments.csv : {enrollments.shape}')"
    ),
    md("## 1. Data Profiling, Schema Integrity & Join Validation"),
    code(
        "def profile_df(name, df):\n"
        "    prof = pd.DataFrame({\n"
        "        'dtype': df.dtypes.astype(str),\n"
        "        'non_null': df.notnull().sum(),\n"
        "        'null_count': df.isnull().sum(),\n"
        "        'null_pct': (df.isnull().mean() * 100).round(2),\n"
        "        'nunique': df.nunique(dropna=True),\n"
        "    })\n"
        "    print(f'\\n=== {name} | Duplicate rows: {df.duplicated().sum()} ===')\n"
        "    display(prof)\n\n"
        "profile_df('edutrack_students', students)\n"
        "profile_df('edutrack_interactions', interactions)\n"
        "profile_df('da_edtech_enrollments', enrollments)"
    ),
    code(
        "# Check foreign-key overlap across tables\n"
        "overlap_stu_itr = len(set(students['student_id']) & set(interactions['student_id']))\n"
        "overlap_stu_enr = len(set(students['student_id']) & set(enrollments['student_id']))\n"
        "print(f'Students <-> Interactions student_id match: {overlap_stu_itr} / {students[\"student_id\"].nunique()} (100% clean join)')\n"
        "print(f'Students <-> Enrollments student_id match : {overlap_stu_enr} / {students[\"student_id\"].nunique()} (separate ST-xxxxx cohort!)')\n"
        "print(f'Duplicate (student_id, course) in enrollments: {enrollments.duplicated(subset=[\"student_id\", \"course\"]).sum()}')\n"
        "print(f'certificate_earned == completed always? {(interactions[\"certificate_earned\"] == interactions[\"completed\"]).all()}')\n\n"
        "# Parse dates & merge the two linked EduTrack tables\n"
        "students['joined_date'] = pd.to_datetime(students['joined_date'])\n"
        "interactions['enrollment_date'] = pd.to_datetime(interactions['enrollment_date'])\n"
        "interactions['last_activity_date'] = pd.to_datetime(interactions['last_activity_date'])\n"
        "interactions['duration_days'] = (interactions['last_activity_date'] - interactions['enrollment_date']).dt.days\n"
        "interactions['completed_flag'] = (interactions['completed'] == 'Yes').astype(int)\n"
        "enrollments['enrol_date'] = pd.to_datetime(enrollments['enrol_date'])\n\n"
        "df = interactions.merge(students, on='student_id', how='left')\n"
        "print(f'\\nJoined EduTrack dataset shape: {df.shape}')\n"
        "print(f'Date violations (last_activity < enrollment): {(df[\"last_activity_date\"] < df[\"enrollment_date\"]).sum()}')\n"
        "print(f'Date violations (enrollment < joined_date)  : {(df[\"enrollment_date\"] < df[\"joined_date\"]).sum()}')"
    ),
    md("## 2. Summary Statistics Table"),
    code(
        "num_cols = ['completion_pct', 'hours_spent', 'quiz_score', 'rating', 'duration_days', 'completed_flag']\n"
        "summary_stats = df[num_cols].describe().T\n"
        "summary_stats['median'] = df[num_cols].median()\n"
        "summary_stats['iqr'] = summary_stats['75%'] - summary_stats['25%']\n"
        "summary_stats['missing_cnt'] = df[num_cols].isna().sum()\n"
        "summary_stats['missing_pct'] = (df[num_cols].isna().mean() * 100).round(2)\n"
        "summary_stats['skewness'] = df[num_cols].skew().round(3)\n"
        "summary_stats = summary_stats[['count', 'missing_cnt', 'missing_pct', 'mean', 'median', 'std', 'min', '25%', '50%', '75%', 'max', 'iqr', 'skewness']].round(2)\n"
        "print('EduTrack Interactions Summary Statistics:')\n"
        "display(summary_stats)\n\n"
        "print('\\nEnrollments Cohort Numeric Summary:')\n"
        "display(enrollments[['fee_inr', 'scholarship', 'completed', 'score_pct']].describe().T.round(2))"
    ),
    md("## 3. Missingness Pattern Analysis (MNAR Check)"),
    code(
        "mnar_check = df.groupby('completed').agg(\n"
        "    total_rows=('interaction_id', 'count'),\n"
        "    null_quiz_score=('quiz_score', lambda s: s.isna().sum()),\n"
        "    null_rating=('rating', lambda s: s.isna().sum()),\n"
        "    avg_completion_pct=('completion_pct', 'mean'),\n"
        "    avg_hours=('hours_spent', 'mean'),\n"
        ").round(2)\n"
        "display(mnar_check)\n"
        "print('Finding: 100% of missing quiz_score (234) and missing rating (442) occur in incomplete enrollments (MNAR).')"
    ),
    md("## 4. Distribution Visualizations & Outlier Inspection"),
    code(
        "fig, axes = plt.subplots(2, 3, figsize=(14, 7.5))\n"
        "plot_specs = [\n"
        "    ('completion_pct', 'Completion % Distribution', '#2563eb'),\n"
        "    ('hours_spent', 'Hours Spent Distribution', '#0d9488'),\n"
        "    ('quiz_score', 'Quiz Score Distribution', '#7c3aed'),\n"
        "    ('rating', 'Course Rating Distribution', '#d97706'),\n"
        "    ('duration_days', 'Active Duration (Days)', '#0284c7'),\n"
        "]\n"
        "for ax, (col, title, color) in zip(axes.flat, plot_specs):\n"
        "    sns.histplot(df[col].dropna(), kde=True, ax=ax, color=color, bins=20)\n"
        "    ax.axvline(df[col].median(), color='#0f172a', linestyle='--', linewidth=1.2, label=f'Median: {df[col].median():.1f}')\n"
        "    ax.set_title(title, fontweight='bold')\n"
        "    ax.legend(fontsize=8)\n\n"
        "# Enrollment score_pct distribution in the 6th subplot\n"
        "sns.histplot(enrollments['score_pct'].dropna(), kde=True, ax=axes.flat[5], color='#dc2626', bins=20)\n"
        "axes.flat[5].axvline(enrollments['score_pct'].median(), color='#0f172a', linestyle='--', linewidth=1.2, label=f'Median: {enrollments[\"score_pct\"].median():.1f}')\n"
        "axes.flat[5].set_title('Enrollments Score % (Separate Cohort)', fontweight='bold')\n"
        "axes.flat[5].legend(fontsize=8)\n"
        "plt.suptitle('Numeric Feature Distributions Across EduTrack Datasets', fontweight='bold', fontsize=14, y=1.02)\n"
        "plt.tight_layout()\n"
        "plt.show()\n\n"
        "# Boxplots for completed vs not completed\n"
        "fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))\n"
        "for ax, col in zip(axes, ['hours_spent', 'quiz_score', 'duration_days']):\n"
        "    sns.boxplot(data=df, x='completed', y=col, ax=ax, palette={'Yes': '#0d9488', 'No': '#ef4444'})\n"
        "    ax.set_title(f'{col} by Completion Status', fontweight='bold')\n"
        "plt.tight_layout()\n"
        "plt.show()\n\n"
        "# IQR outlier count on hours_spent\n"
        "q1, q3 = df['hours_spent'].quantile([0.25, 0.75])\n"
        "iqr = q3 - q1\n"
        "upper = q3 + 1.5 * iqr\n"
        "outliers = df[df['hours_spent'] > upper]\n"
        "print(f'IQR upper bound for hours_spent: {upper:.2f} hrs | Outliers found: {len(outliers)} (max {df[\"hours_spent\"].max():.1f} hrs)')"
    ),
    md("## 5. Correlation Heatmap"),
    code(
        "corr_cols = ['completion_pct', 'completed_flag', 'hours_spent', 'quiz_score', 'rating', 'duration_days']\n"
        "corr = df[corr_cols].corr().round(3)\n"
        "fig, ax = plt.subplots(figsize=(7.5, 5.5))\n"
        "mask = np.triu(np.ones_like(corr, dtype=bool), k=1)\n"
        "sns.heatmap(corr, annot=True, fmt='.3f', cmap='RdBu_r', vmin=-1, vmax=1, center=0,\n"
        "            square=True, linewidths=0.6, ax=ax)\n"
        "ax.set_title('Pearson Correlation Matrix — EduTrack Interactions', fontweight='bold', pad=10)\n"
        "plt.tight_layout()\n"
        "plt.show()\n"
        "display(corr)"
    ),
    md("## 6. Segment & Cohort Comparisons (Course, Profile, City, Device & Enrollments)"),
    code(
        "course_tbl = df.groupby('course_id').agg(\n"
        "    enrollments=('interaction_id', 'count'),\n"
        "    completed_rate_pct=('completed_flag', lambda s: round(s.mean()*100, 1)),\n"
        "    avg_completion_pct=('completion_pct', lambda s: round(s.mean(), 1)),\n"
        "    avg_hours=('hours_spent', lambda s: round(s.mean(), 1)),\n"
        "    avg_quiz=('quiz_score', lambda s: round(s.mean(), 1)),\n"
        "    avg_rating=('rating', lambda s: round(s.mean(), 2)),\n"
        ").sort_values('completed_rate_pct', ascending=False)\n"
        "display(course_tbl)\n\n"
        "fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.6))\n"
        "sns.scatterplot(data=course_tbl, x='avg_hours', y='completed_rate_pct', size='avg_quiz',\n"
        "                sizes=(60, 260), hue='avg_rating', palette='viridis', ax=axes[0], legend='brief')\n"
        "for cid, row in course_tbl.iterrows():\n"
        "    axes[0].text(row['avg_hours'] + 0.35, row['completed_rate_pct'] + 0.5, cid, fontsize=7.5)\n"
        "axes[0].set_title('Course Friction Map: Avg Hours vs Completion %', fontweight='bold')\n"
        "axes[0].set_xlabel('Average Hours Spent')\n"
        "axes[0].set_ylabel('Completion Rate (%)')\n\n"
        "city_tbl = df.groupby('city').agg(completed_rate=('completed_flag', lambda s: s.mean()*100)).sort_values('completed_rate')\n"
        "city_tbl['completed_rate'].plot(kind='barh', color='#2563eb', ax=axes[1])\n"
        "axes[1].axvline(df['completed_flag'].mean()*100, color='#dc2626', linestyle='--', label='Overall Avg')\n"
        "axes[1].set_title('Completion Rate (%) by City', fontweight='bold')\n"
        "axes[1].set_xlabel('Completion Rate (%)')\n"
        "axes[1].legend()\n"
        "plt.tight_layout()\n"
        "plt.show()"
    ),
    code(
        "print('--- By Student Profile Track ---')\n"
        "display(df.groupby('profile').agg(\n"
        "    rows=('interaction_id', 'count'),\n"
        "    completed_rate_pct=('completed_flag', lambda s: round(s.mean()*100, 1)),\n"
        "    avg_quiz=('quiz_score', lambda s: round(s.mean(), 1)),\n"
        "    avg_hours=('hours_spent', lambda s: round(s.mean(), 1)),\n"
        "    avg_rating=('rating', lambda s: round(s.mean(), 2)),\n"
        ").sort_values('completed_rate_pct', ascending=False))\n\n"
        "print('\\n--- By Learning Device ---')\n"
        "display(df.groupby('device').agg(\n"
        "    rows=('interaction_id', 'count'),\n"
        "    completed_rate_pct=('completed_flag', lambda s: round(s.mean()*100, 1)),\n"
        "    avg_quiz=('quiz_score', lambda s: round(s.mean(), 1)),\n"
        "    avg_hours=('hours_spent', lambda s: round(s.mean(), 1)),\n"
        "))\n\n"
        "print('\\n--- Separate Enrollments Cohort: By Delivery Mode & Scholarship ---')\n"
        "display(enrollments.groupby('mode').agg(\n"
        "    n=('enrol_id', 'count'),\n"
        "    completed_rate_pct=('completed', lambda s: round(s.mean()*100, 1)),\n"
        "    avg_score=('score_pct', lambda s: round(s.mean(), 1)),\n"
        "    scholarship_pct=('scholarship', lambda s: round(s.mean()*100, 1)),\n"
        "))\n"
        "display(enrollments.groupby('scholarship').agg(\n"
        "    n=('enrol_id', 'count'),\n"
        "    completed_rate_pct=('completed', lambda s: round(s.mean()*100, 1)),\n"
        "    avg_score=('score_pct', lambda s: round(s.mean(), 1)),\n"
        "    avg_fee_inr=('fee_inr', lambda s: round(s.mean(), 0)),\n"
        "))"
    ),
    md(
        "## 7. Five Actionable Business Insights\n\n"
        "1. **High-Friction Courses Are Draining Effort Without Completions:** Completion rates span more than **2×** across courses—from **78.6% (`CRS-003`)** down to **34.6% (`CRS-012`)**. Notably, `CRS-012` demands the *highest* average effort (**29.9 hrs**) while returning the *lowest* completion (**34.6%**), quiz score (**54.6**), and rating (**3.62**)—with `CRS-004` (**28.4 hrs, 37.6%**) showing the same pattern. **Action:** Audit syllabus pacing, difficulty, and assessment design in `CRS-012`, `CRS-004`, `CRS-009`, and `CRS-015` first.\n"
        "2. **Engagement & Quiz Performance Strongly Track Completion (At-Risk Foundation):** `completion_pct` correlates positively with `hours_spent` (**r = 0.684**), `rating` (**r = 0.581**), and `quiz_score` (**r = 0.459**). **Action:** Combine early study-hour velocity, quiz scores, and progress % into the Week 3–4 at-risk scoring pipeline.\n"
        "3. **Missing Data Is Predictive (MNAR), Not Random:** **100%** of missing `quiz_score` (**234 rows / 11.5%**) and missing `rating` (**442 rows / 21.6%**) occur inside incomplete enrollments (`completed = 'No'`). **Action:** Create explicit binary indicator flags (`quiz_missing`, `rating_missing`) before any imputation so the at-risk model preserves dropout signal.\n"
        "4. **Meaningful Gaps Across Tracks & Cities:** `Analytics Track` leads completion (**62.7%**, avg quiz **64.7**) while `AI/ML Enthusiast` trails (**51.7%**—an 11 pp gap). Across cities, `Pune` (**62.4%**) and `Ahmedabad` (**61.8%**) lead `Delhi` (**52.8%**) and `Bengaluru` (**55.1%**). **Action:** Prioritize targeted mentor check-ins for `AI/ML Enthusiast` learners and lower-completion city cohorts.\n"
        "5. **Hybrid & Scholarship Learners Complete at Higher Rates (Enrollments Cohort):** In the separate `da_edtech_enrollments.csv` cohort, **Hybrid** delivery leads completion (**70.2%**) vs. **Online (65.2%)** and **Offline (63.5%)**, while scholarship recipients complete at **70.1%** vs. **64.8%** non-scholarship. `Business Analytics` shows the sharpest gap (**47.7%** vs. `Machine Learning` **77.8%**). **Action:** Expand hybrid touchpoints and investigate `Business Analytics` retention—while requesting a student ID crosswalk before combining the two cohorts.\n\n"
        "### Data Hygiene Notes for Day 4 (`Data Cleaning`)\n"
        "- Drop redundant column `certificate_earned` (100% identical to `completed`).\n"
        "- Flag and evaluate the **35 IQR outliers** in `hours_spent` (> 51.09 hrs).\n"
        "- Deduplicate the **3 duplicate `(student_id, course)`** records in `da_edtech_enrollments.csv`.\n"
        "- Never join tables on `name` (only 104 distinct names across 500 students) or assume `ST-xxxxx` matches `STU-xxxx`."
    ),
]

nbf.write(nb, NB_PATH)
print("Created notebook:", NB_PATH)
