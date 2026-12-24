"""Create Week 2 Day 1 notebook: notebooks/visualisations.ipynb (5 chart types + PNG exports)."""
from pathlib import Path
import nbformat as nbf

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
NB_PATH = BASE / "notebooks" / "visualisations.ipynb"
NB_PATH.parent.mkdir(parents=True, exist_ok=True)

nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

nb.cells = [
    md(
        "# Week 2 — Day 1: Data Visualisation (`visualisations.ipynb`)\n"
        "**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  \n"
        "**Dataset:** EduTrack Schools Network (`edutrack_students.csv` + `edutrack_interactions.csv`)  \n\n"
        "## Deliverables Covered\n"
        "- 5 core chart types using **Matplotlib** & **Seaborn**: **Line**, **Bar**, **Scatter**, **Histogram**, and **Box plot**\n"
        "- Publication-quality Seaborn styling with clear titles, axis labels, legends, and data callouts\n"
        "- Each chart saved as a high-resolution **PNG** in `../reports/w2d1_charts/` and embedded below"
    ),
    code(
        "import warnings\n"
        "warnings.filterwarnings('ignore')\n"
        "from pathlib import Path\n"
        "import pandas as pd\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "import seaborn as sns\n\n"
        "sns.set_theme(style='whitegrid', context='notebook', palette='muted')\n"
        "plt.rcParams.update({'figure.dpi': 120, 'axes.titlesize': 12.5, 'axes.labelsize': 10, 'savefig.dpi': 160})\n\n"
        "DATA_DIR = Path('..') / 'data'\n"
        "OUT_DIR = Path('..') / 'reports' / 'w2d1_charts'\n"
        "OUT_DIR.mkdir(parents=True, exist_ok=True)\n\n"
        "students = pd.read_csv(DATA_DIR / 'edutrack_students.csv')\n"
        "interactions = pd.read_csv(DATA_DIR / 'edutrack_interactions.csv')\n"
        "interactions['enrollment_date'] = pd.to_datetime(interactions['enrollment_date'])\n"
        "interactions['completed_flag'] = (interactions['completed'] == 'Yes').astype(int)\n"
        "df = interactions.merge(students, on='student_id', how='left')\n"
        "df['enroll_month'] = df['enrollment_date'].dt.to_period('M').dt.to_timestamp()\n"
        "print(f'Loaded merged EduTrack dataset: {df.shape[0]:,} rows x {df.shape[1]} cols')"
    ),
    md("## 1. Line Chart — Monthly Enrollment Volume Trend"),
    code(
        "monthly = df.groupby('enroll_month').agg(\n"
        "    enrollments=('interaction_id', 'count'),\n"
        "    completion_rate=('completed_flag', lambda s: s.mean() * 100)\n"
        ").reset_index()\n\n"
        "fig, ax = plt.subplots(figsize=(10, 4.2))\n"
        "ax.plot(monthly['enroll_month'], monthly['enrollments'], marker='o', linewidth=2.2, color='#1d4ed8', label='Monthly Enrollments')\n"
        "peak = monthly.loc[monthly['enrollments'].idxmax()]\n"
        "ax.annotate(f\"Peak: {int(peak['enrollments'])}\\n({peak['enroll_month'].strftime('%b %Y')})\",\n"
        "            xy=(peak['enroll_month'], peak['enrollments']),\n"
        "            xytext=(peak['enroll_month'], peak['enrollments'] + 16),\n"
        "            ha='center', fontsize=8.5, fontweight='bold', color='#1e3a8a',\n"
        "            arrowprops=dict(arrowstyle='->', color='#1e3a8a'))\n"
        "ax.set_title('EduTrack Monthly Course Enrollment Trend (2024–2025)', fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Enrollment Month')\n"
        "ax.set_ylabel('Number of Enrollments')\n"
        "ax.set_ylim(0, monthly['enrollments'].max() + 35)\n"
        "ax.legend(loc='upper left')\n"
        "plt.xticks(rotation=30)\n"
        "plt.tight_layout()\n"
        "fig.savefig(OUT_DIR / '01_line_monthly_enrollments.png', bbox_inches='tight')\n"
        "plt.show()"
    ),
    md("## 2. Bar Chart — Completion Rate by Student Profile Track"),
    code(
        "track_stats = df.groupby('profile').agg(\n"
        "    completion_rate=('completed_flag', lambda s: s.mean() * 100),\n"
        "    n=('interaction_id', 'count')\n"
        ").sort_values('completion_rate', ascending=True)\n\n"
        "fig, ax = plt.subplots(figsize=(9.5, 4.2))\n"
        "colors = ['#dc2626' if v < 55 else '#f59e0b' if v < 59 else '#0d9488' for v in track_stats['completion_rate']]\n"
        "bars = ax.barh(track_stats.index, track_stats['completion_rate'], color=colors, height=0.62, zorder=2)\n"
        "avg = df['completed_flag'].mean() * 100\n"
        "ax.axvline(avg, color='#0f172a', linestyle='--', linewidth=1.2, zorder=1, label=f'Network Avg ({avg:.1f}%)')\n"
        "for bar, (_, row) in zip(bars, track_stats.iterrows()):\n"
        "    ax.text(row['completion_rate'] + 0.8, bar.get_y() + bar.get_height()/2,\n"
        "            f\"{row['completion_rate']:.1f}% (n={int(row['n'])})\", va='center', fontsize=8.8, fontweight='bold')\n"
        "ax.set_xlim(0, 80)\n"
        "ax.set_title('Course Completion Rate by Student Learning Track', fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Completion Rate (%)')\n"
        "ax.set_ylabel('Profile Track')\n"
        "ax.legend(loc='lower right')\n"
        "plt.tight_layout()\n"
        "fig.savefig(OUT_DIR / '02_bar_completion_by_track.png', bbox_inches='tight')\n"
        "plt.show()"
    ),
    md("## 3. Scatter Plot — Study Hours vs. Quiz Score (by Completion Status)"),
    code(
        "plot_df = df.dropna(subset=['quiz_score']).copy()\n"
        "fig, ax = plt.subplots(figsize=(9.5, 4.6))\n"
        "sns.scatterplot(data=plot_df, x='hours_spent', y='quiz_score', hue='completed',\n"
        "                palette={'Yes': '#0d9488', 'No': '#ef4444'}, alpha=0.55, s=38, ax=ax)\n"
        "r_val = plot_df[['hours_spent', 'quiz_score']].corr().iloc[0, 1]\n"
        "ax.text(0.98, 0.05, f'Pearson r = {r_val:.3f}', transform=ax.transAxes,\n"
        "        ha='right', va='bottom', fontsize=9.5, fontweight='bold',\n"
        "        bbox=dict(boxstyle='round,pad=0.3', facecolor='#f8fafc', edgecolor='#cbd5e1'))\n"
        "ax.set_title('Study Hours vs. Quiz Score Colored by Completion Status', fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Hours Spent on Course')\n"
        "ax.set_ylabel('Quiz Score (0–100)')\n"
        "ax.legend(title='Completed', loc='upper left')\n"
        "plt.tight_layout()\n"
        "fig.savefig(OUT_DIR / '03_scatter_hours_vs_quiz.png', bbox_inches='tight')\n"
        "plt.show()"
    ),
    md("## 4. Histogram — Distribution of Course Quiz Scores"),
    code(
        "fig, ax = plt.subplots(figsize=(9.2, 4.2))\n"
        "sns.histplot(plot_df['quiz_score'], bins=20, kde=True, color='#7c3aed', edgecolor='white', alpha=0.75, ax=ax)\n"
        "mean_q, med_q = plot_df['quiz_score'].mean(), plot_df['quiz_score'].median()\n"
        "ax.axvline(mean_q, color='#dc2626', linestyle='--', linewidth=1.5, label=f'Mean: {mean_q:.1f}')\n"
        "ax.axvline(med_q, color='#0f172a', linestyle=':', linewidth=1.7, label=f'Median: {med_q:.1f}')\n"
        "ax.set_title('Distribution of EduTrack Quiz Scores (n = 1,810 Non-Null)', fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Quiz Score')\n"
        "ax.set_ylabel('Enrollment Count')\n"
        "ax.legend(loc='upper left')\n"
        "plt.tight_layout()\n"
        "fig.savefig(OUT_DIR / '04_histogram_quiz_scores.png', bbox_inches='tight')\n"
        "plt.show()"
    ),
    md("## 5. Box Plot — Hours Spent Across Learning Devices & Completion Status"),
    code(
        "fig, ax = plt.subplots(figsize=(9.5, 4.4))\n"
        "sns.boxplot(data=df, x='device', y='hours_spent', hue='completed',\n"
        "            palette={'Yes': '#0d9488', 'No': '#ef4444'}, width=0.6, ax=ax)\n"
        "q1, q3 = df['hours_spent'].quantile([0.25, 0.75])\n"
        "iqr_hi = q3 + 1.5 * (q3 - q1)\n"
        "ax.axhline(iqr_hi, color='#b45309', linestyle='--', linewidth=1.2, label=f'IQR Outlier Cutoff ({iqr_hi:.1f}h)')\n"
        "ax.set_title('Study Hours Distribution by Device & Completion Status', fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Device Type')\n"
        "ax.set_ylabel('Hours Spent')\n"
        "ax.legend(title='Legend', loc='upper right')\n"
        "plt.tight_layout()\n"
        "fig.savefig(OUT_DIR / '05_boxplot_hours_by_device.png', bbox_inches='tight')\n"
        "plt.show()\n\n"
        "print('Saved PNG charts:')\n"
        "for p in sorted(OUT_DIR.glob('*.png')):\n"
        "    print(f'  {p.name} ({p.stat().st_size:,} bytes)')"
    ),
]

nbf.write(nb, NB_PATH)
print("Created:", NB_PATH)
