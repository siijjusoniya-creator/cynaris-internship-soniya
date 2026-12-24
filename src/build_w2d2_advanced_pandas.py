"""Create Week 2 Day 2 notebook: notebooks/advanced_pandas.ipynb."""
from pathlib import Path
import nbformat as nbf

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
NB_PATH = BASE / "notebooks" / "advanced_pandas.ipynb"
NB_PATH.parent.mkdir(parents=True, exist_ok=True)

nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

nb.cells = [
    md(
        "# Week 2 — Day 2: Pandas Advanced (`advanced_pandas.ipynb`)\n"
        "**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  \n"
        "**Dataset:** EduTrack Schools Network (`edutrack_students.csv`, `edutrack_interactions.csv`, `da_edtech_enrollments.csv`)  \n\n"
        "## Practical Tasks Covered\n"
        "1. `pd.merge()` across **all join types** (`inner`, `left`, `right`, `outer`, and `cross` on a summary subset)\n"
        "2. `pd.pivot_table()` summarizing performance by city/track and enrollments by course/mode\n"
        "3. `pd.melt()` reshaping wide summary metrics into tidy long format\n"
        "4. Clean **method chaining** pipeline (`.assign()`, `.query()`, `.groupby()`, `.agg()`, `.sort_values()`)"
    ),
    code(
        "import pandas as pd\n"
        "import numpy as np\n"
        "from pathlib import Path\n\n"
        "DATA_DIR = Path('..') / 'data'\n"
        "students = pd.read_csv(DATA_DIR / 'edutrack_students.csv')\n"
        "interactions = pd.read_csv(DATA_DIR / 'edutrack_interactions.csv')\n"
        "enrollments = pd.read_csv(DATA_DIR / 'da_edtech_enrollments.csv')\n\n"
        "print('Students:', students.shape, '| Interactions:', interactions.shape, '| Enrollments:', enrollments.shape)"
    ),
    md("## 1. `pd.merge()` — All Join Types Demonstrated"),
    code(
        "# Create realistic subsets to clearly show how every join behaves\n"
        "stu_sub = students.iloc[:400][['student_id', 'city', 'profile']]\n"
        "itr_sub = interactions[interactions['course_id'].isin(['CRS-001', 'CRS-002', 'CRS-003'])][['interaction_id', 'student_id', 'course_id', 'completion_pct']]\n\n"
        "results = []\n"
        "for j in ['inner', 'left', 'right', 'outer']:\n"
        "    m = pd.merge(stu_sub, itr_sub, on='student_id', how=j, indicator=True)\n"
        "    vc = m['_merge'].value_counts().to_dict()\n"
        "    results.append({\n"
        "        'join_type': j,\n"
        "        'rows': len(m),\n"
        "        'both': vc.get('both', 0),\n"
        "        'left_only': vc.get('left_only', 0),\n"
        "        'right_only': vc.get('right_only', 0),\n"
        "    })\n"
        "# Cross join on small dimension slices (10 cities x 3 devices)\n"
        "cities = pd.DataFrame({'city': students['city'].unique()})\n"
        "devices = pd.DataFrame({'device': interactions['device'].unique()})\n"
        "cross_df = pd.merge(cities, devices, how='cross')\n"
        "results.append({'join_type': 'cross (cities x devices)', 'rows': len(cross_df), 'both': len(cross_df), 'left_only': 0, 'right_only': 0})\n\n"
        "display(pd.DataFrame(results))\n\n"
        "# Also verify the 0-match outer join between STU-xxxx and ST-xxxxx\n"
        "mismatch = pd.merge(students[['student_id']], enrollments[['student_id']].drop_duplicates(), on='student_id', how='outer', indicator=True)\n"
        "print('\\nKey Audit — edutrack_students vs da_edtech_enrollments:')\n"
        "print(mismatch['_merge'].value_counts().to_dict())"
    ),
    md("## 2. `pd.pivot_table()` — Multi-Dimensional Summaries"),
    code(
        "merged = pd.merge(interactions, students, on='student_id', how='left')\n"
        "merged['completed_flag'] = (merged['completed'] == 'Yes').astype(int)\n\n"
        "# Pivot 1: Completion Rate (%) by City x Learning Track\n"
        "piv_city_track = pd.pivot_table(\n"
        "    merged,\n"
        "    values='completed_flag',\n"
        "    index='city',\n"
        "    columns='profile',\n"
        "    aggfunc=lambda s: round(s.mean() * 100, 1),\n"
        "    margins=True,\n"
        "    margins_name='Overall Avg',\n"
        ")\n"
        "print('Pivot Table 1 — Completion Rate (%) by City x Track:')\n"
        "display(piv_city_track)\n\n"
        "# Pivot 2: Enrollments cohort — Revenue (INR) & Avg Score by Course x Delivery Mode\n"
        "piv_enr_rev = pd.pivot_table(\n"
        "    enrollments,\n"
        "    values='fee_inr',\n"
        "    index='course',\n"
        "    columns='mode',\n"
        "    aggfunc='sum',\n"
        "    fill_value=0,\n"
        "    margins=True,\n"
        "    margins_name='Total INR',\n"
        ")\n"
        "print('\\nPivot Table 2 — Enrollment Fee Revenue (INR) by Course x Delivery Mode:')\n"
        "display(piv_enr_rev)"
    ),
    md("## 3. `pd.melt()` — Reshaping Wide Tables to Tidy Long Format"),
    code(
        "# Build a wide course-level summary table\n"
        "course_wide = merged.groupby('course_id', as_index=False).agg(\n"
        "    avg_completion_pct=('completion_pct', lambda s: round(s.mean(), 1)),\n"
        "    avg_quiz_score=('quiz_score', lambda s: round(s.mean(), 1)),\n"
        "    avg_hours_spent=('hours_spent', lambda s: round(s.mean(), 1)),\n"
        ")\n"
        "print('Wide format (15 rows x 4 cols):')\n"
        "display(course_wide.head(5))\n\n"
        "# Melt wide -> long format (ideal for Seaborn facet/hue charts & BI tools)\n"
        "course_long = pd.melt(\n"
        "    course_wide,\n"
        "    id_vars=['course_id'],\n"
        "    value_vars=['avg_completion_pct', 'avg_quiz_score', 'avg_hours_spent'],\n"
        "    var_name='metric',\n"
        "    value_name='value',\n"
        ")\n"
        "print(f'\\nMelted long format ({course_long.shape[0]} rows x {course_long.shape[1]} cols):')\n"
        "display(course_long.head(9))"
    ),
    md("## 4. Method Chaining Pipeline — Production-Style Transformation"),
    code(
        "at_risk_summary = (\n"
        "    interactions\n"
        "    .assign(\n"
        "        enrollment_date=lambda d: pd.to_datetime(d['enrollment_date']),\n"
        "        last_activity_date=lambda d: pd.to_datetime(d['last_activity_date']),\n"
        "        duration_days=lambda d: (d['last_activity_date'] - d['enrollment_date']).dt.days,\n"
        "        quiz_missing=lambda d: d['quiz_score'].isna().astype(int),\n"
        "        completed_flag=lambda d: (d['completed'] == 'Yes').astype(int),\n"
        "        prelim_risk=lambda d: ((d['completion_pct'] < 60) | (d['quiz_score'].fillna(0) < 45)).astype(int),\n"
        "    )\n"
        "    .merge(students[['student_id', 'city', 'profile']], on='student_id', how='left')\n"
        "    .query('duration_days >= 0')\n"
        "    .groupby(['profile', 'city'], as_index=False)\n"
        "    .agg(\n"
        "        enrollments=('interaction_id', 'count'),\n"
        "        completion_rate_pct=('completed_flag', lambda s: round(s.mean() * 100, 1)),\n"
        "        prelim_at_risk_pct=('prelim_risk', lambda s: round(s.mean() * 100, 1)),\n"
        "        avg_duration_days=('duration_days', lambda s: round(s.mean(), 1)),\n"
        "        quiz_missing_cnt=('quiz_missing', 'sum'),\n"
        "    )\n"
        "    .sort_values('prelim_at_risk_pct', ascending=False)\n"
        "    .reset_index(drop=True)\n"
        ")\n\n"
        "print('Top 10 Highest Preliminary Risk (Track x City) Segments:')\n"
        "display(at_risk_summary.head(10))\n"
        "print('\\nBottom 5 Lowest Risk Segments:')\n"
        "display(at_risk_summary.tail(5))"
    ),
]

nbf.write(nb, NB_PATH)
print("Created:", NB_PATH)
