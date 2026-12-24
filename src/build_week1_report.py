"""Generate charts and HTML for Week 1 Client Project Milestone Report (EduTrack Schools Network)."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
DATA = BASE / "data"
OUT = BASE / "reports"
OUT.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.titlesize": 11, "axes.labelsize": 9.5})

enr = pd.read_csv(DATA / "da_edtech_enrollments.csv")
stu = pd.read_csv(DATA / "edutrack_students.csv")
itr = pd.read_csv(DATA / "edutrack_interactions.csv")

itr["enrollment_date"] = pd.to_datetime(itr["enrollment_date"])
itr["last_activity_date"] = pd.to_datetime(itr["last_activity_date"])
itr["duration_days"] = (itr["last_activity_date"] - itr["enrollment_date"]).dt.days
itr["completed_flag"] = (itr["completed"] == "Yes").astype(int)
merged = itr.merge(stu, on="student_id", how="left")

# --- Chart 1: Data Completeness Across All 3 CSVs ---
fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.4), dpi=160)
datasets = [
    ("edutrack_students.csv\n(500 × 6)", stu, "#2563eb"),
    ("edutrack_interactions.csv\n(2,044 × 12)", itr.drop(columns=["duration_days", "completed_flag"]), "#0d9488"),
    ("da_edtech_enrollments.csv\n(500 × 10)", enr, "#d97706"),
]
for ax, (title, df, color) in zip(axes, datasets):
    comp = (1 - df.isnull().mean()) * 100
    comp = comp.sort_values()
    bars = ax.barh(comp.index, comp.values, color=[color if v == 100 else "#dc2626" for v in comp.values], height=0.68)
    ax.set_xlim(0, 118)
    ax.set_title(title, fontweight="bold", pad=8)
    ax.set_xlabel("% Non-Null")
    ax.tick_params(axis="y", labelsize=7.5)
    for bar, val in zip(bars, comp.values):
        ax.text(val + 1.5, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", fontsize=7.2)
fig.suptitle("Data Completeness Inventory by Source File & Column", fontweight="bold", fontsize=12, y=1.02)
plt.tight_layout()
fig.savefig(OUT / "fig_data_completeness.png", bbox_inches="tight", dpi=160)
plt.close(fig)

# --- Chart 2: Course Completion vs Hours Spent (Early Signal) ---
crs = (
    merged.groupby("course_id")
    .agg(
        n=("interaction_id", "count"),
        completion_rate=("completed_flag", lambda s: s.mean() * 100),
        avg_hours=("hours_spent", "mean"),
        avg_quiz=("quiz_score", "mean"),
        avg_rating=("rating", "mean"),
    )
    .sort_values("completion_rate")
)
fig, ax = plt.subplots(figsize=(9.5, 3.4), dpi=160)
colors = ["#dc2626" if v < 45 else "#f59e0b" if v < 65 else "#0d9488" for v in crs["completion_rate"]]
bars = ax.barh(crs.index, crs["completion_rate"], color=colors, height=0.68, zorder=2)
ax.axvline(merged["completed_flag"].mean() * 100, color="#1e293b", linestyle="--", linewidth=1.2, zorder=1, label=f"Network Avg ({merged['completed_flag'].mean()*100:.1f}%)")
for bar, (cid, row) in zip(bars, crs.iterrows()):
    ax.text(row["completion_rate"] + 1.0, bar.get_y() + bar.get_height() / 2,
            f"{row['completion_rate']:.1f}%  |  {row['avg_hours']:.1f}h  |  Quiz {row['avg_quiz']:.0f}",
            va="center", fontsize=7.6, color="#1e293b", zorder=3,
            bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none", alpha=0.85))
ax.set_xlim(0, 108)
ax.set_xlabel("Completion Rate (%)")
ax.set_title("Initial Baseline: Completion Rate, Avg Hours & Quiz Score by Course ID", fontweight="bold", pad=10)
ax.legend(loc="lower right", fontsize=8.5)
plt.tight_layout()
fig.savefig(OUT / "fig_course_completion.png", bbox_inches="tight", dpi=160)
plt.close(fig)

# --- Build Exact Metrics Dictionary ---
stats = {
    "stu_rows": len(stu),
    "stu_cols": stu.shape[1],
    "itr_rows": len(itr),
    "itr_cols": itr.shape[1] - 2,
    "enr_rows": len(enr),
    "enr_cols": enr.shape[1],
    "stu_itr_match": len(set(stu["student_id"]) & set(itr["student_id"])),
    "enr_stu_match": len(set(enr["student_id"]) & set(stu["student_id"])),
    "enr_unique_stu": enr["student_id"].nunique(),
    "stu_unique_names": stu["name"].nunique(),
    "itr_overall_comp": merged["completed_flag"].mean() * 100,
    "itr_yes": int((itr["completed"] == "Yes").sum()),
    "itr_no": int((itr["completed"] == "No").sum()),
    "itr_quiz_null": int(itr["quiz_score"].isna().sum()),
    "itr_quiz_null_pct": itr["quiz_score"].isna().mean() * 100,
    "itr_rating_null": int(itr["rating"].isna().sum()),
    "itr_rating_null_pct": itr["rating"].isna().mean() * 100,
    "enr_score_null": int(enr["score_pct"].isna().sum()),
    "enr_score_null_pct": enr["score_pct"].isna().mean() * 100,
    "enr_emp_null": int(enr["employment_outcome"].isna().sum()),
    "enr_emp_null_pct": enr["employment_outcome"].isna().mean() * 100,
    "enr_dup_pair": int(enr.duplicated(subset=["student_id", "course"]).sum()),
    "itr_hours_outliers": int(((itr["hours_spent"] > itr["hours_spent"].quantile(0.75) + 1.5*(itr["hours_spent"].quantile(0.75)-itr["hours_spent"].quantile(0.25)))).sum()),
    "crs_best_id": crs.index[-1],
    "crs_best_rate": crs["completion_rate"].iloc[-1],
    "crs_worst_id": crs.index[0],
    "crs_worst_rate": crs["completion_rate"].iloc[0],
    "crs_worst_hrs": crs["avg_hours"].iloc[0],
}

# --- Generate HTML Report ---
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Week 1 Milestone Report — EduTrack Schools Network</title>
<style>
  @page {{ size: A4; margin: 10mm 11mm; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #1e293b; font-size: 8.6pt; line-height: 1.38; margin: 0; }}
  .cover {{ background: linear-gradient(135deg, #0f172a 0%, #1e40af 100%); color: #fff; padding: 20px 24px; border-radius: 10px; margin-bottom: 12px; }}
  .cover .kicker {{ text-transform: uppercase; letter-spacing: 1.4px; font-size: 7.5pt; color: #93c5fd; font-weight: 600; margin-bottom: 5px; }}
  .cover h1 {{ margin: 0 0 5px 0; font-size: 17.5pt; line-height: 1.2; }}
  .cover p {{ margin: 0; color: #e2e8f0; font-size: 9pt; }}
  .meta-grid {{ display: table; width: 100%; border-collapse: separate; border-spacing: 7px 0; margin: 0 -7px 11px -7px; }}
  .meta-card {{ display: table-cell; width: 25%; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 7px; padding: 7px 10px; }}
  .meta-card .label {{ font-size: 7pt; text-transform: uppercase; color: #64748b; font-weight: 600; letter-spacing: 0.4px; }}
  .meta-card .val {{ font-size: 8.8pt; font-weight: 700; color: #0f172a; margin-top: 2px; }}
  h2 {{ font-size: 11.4pt; color: #1e3a8a; border-bottom: 2px solid #dbeafe; padding-bottom: 3px; margin: 13px 0 6px 0; page-break-after: avoid; }}
  h3 {{ font-size: 9.5pt; color: #0f172a; margin: 10px 0 4px 0; page-break-after: avoid; }}
  p {{ margin: 4px 0 6px 0; }}
  ul, ol {{ margin: 3px 0 7px 0; padding-left: 18px; }}
  li {{ margin-bottom: 2px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 6px 0 9px 0; font-size: 7.9pt; page-break-inside: auto; }}
  thead {{ display: table-header-group; }}
  tr {{ page-break-inside: avoid; }}
  th {{ background: #1e3a8a; color: #fff; text-align: left; padding: 3.8px 5.5px; font-weight: 600; }}
  td {{ padding: 3.3px 5.5px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .badge {{ display: inline-block; padding: 1px 6px; border-radius: 99px; font-size: 7pt; font-weight: 700; }}
  .badge-ok {{ background: #dcfce7; color: #166534; }}
  .badge-warn {{ background: #fef3c7; color: #92400e; }}
  .badge-bad {{ background: #fee2e2; color: #991b1b; }}
  .callout {{ background: #eff6ff; border-left: 4px solid #2563eb; padding: 7px 11px; border-radius: 0 6px 6px 0; margin: 8px 0; font-size: 8.4pt; page-break-inside: avoid; }}
  .callout-warn {{ background: #fffbeb; border-left: 4px solid #d97706; padding: 7px 11px; border-radius: 0 6px 6px 0; margin: 8px 0; font-size: 8.4pt; page-break-inside: avoid; }}
  .img-box {{ text-align: center; margin: 7px 0; page-break-inside: avoid; }}
  .img-box img {{ max-width: 100%; border: 1px solid #e2e8f0; border-radius: 6px; }}
  .img-box .cap {{ font-size: 7.5pt; color: #64748b; margin-top: 2px; }}
  .kpi-row {{ display: table; width: 100%; border-collapse: separate; border-spacing: 7px 0; margin: 4px -7px 8px -7px; }}
  .kpi {{ display: table-cell; width: 25%; background: #f1f5f9; border-radius: 7px; padding: 7px; text-align: center; border-top: 3px solid #2563eb; }}
  .kpi .num {{ font-size: 13.5pt; font-weight: 800; color: #0f172a; }}
  .kpi .lbl {{ font-size: 7.2pt; color: #475569; margin-top: 1px; }}
  .page-break {{ page-break-before: always; }}
  .footer {{ margin-top: 12px; padding-top: 6px; border-top: 1px solid #cbd5e1; font-size: 7.5pt; color: #64748b; display: flex; justify-content: space-between; }}
</style>
</head>
<body>

<div class="cover">
  <div class="kicker">Cynaris Solutions · Data Analyst Internship · Client Project Week 1 Milestone</div>
  <h1>EduTrack Schools Network: Stakeholder Brief, Data Inventory &amp; 12-Week Delivery Roadmap</h1>
  <p>Centralized multi-school academic performance analytics platform — discovery, source data audit, quality assessment, and acceptance-criteria mapping.</p>
</div>

<div class="meta-grid">
  <div class="meta-card"><div class="label">Prepared By</div><div class="val">Soniya S</div></div>
  <div class="meta-card"><div class="label">Role &amp; Client</div><div class="val">Data Analyst Intern · EduTrack</div></div>
  <div class="meta-card"><div class="label">Milestone</div><div class="val">Week 1 — Discovery &amp; Inventory</div></div>
  <div class="meta-card"><div class="label">Submission Date</div><div class="val">24 Dec 2026</div></div>
</div>

<div class="kpi-row">
  <div class="kpi"><div class="num">3 CSVs</div><div class="lbl">3,044 Total Records Audited</div></div>
  <div class="kpi"><div class="num">500 / 500</div><div class="lbl">Students ↔ Interactions Match</div></div>
  <div class="kpi"><div class="num">{stats['itr_overall_comp']:.1f}%</div><div class="lbl">Interaction Completion Rate</div></div>
  <div class="kpi"><div class="num">4 Criteria</div><div class="lbl">Mapped Across Weeks 1–12</div></div>
</div>

<h2>1. Stakeholder Brief (Restated in My Own Words)</h2>
<p><strong>Client Context:</strong> EduTrack Schools Network operates across <strong>15 schools with ~500 staff</strong>, headquartered in Bengaluru. Because the network is bootstrapped, leadership currently lacks a centralized analytics layer to monitor academic outcomes consistently across locations, learning tracks, and courses.</p>
<p><strong>Core Business Problem:</strong> Administrators and teachers need one reliable analytics platform that replaces fragmented spreadsheets and delayed manual reviews. Specifically, the platform must help stakeholders:</p>
<ul>
  <li><strong>Track student progress</strong> continuously across enrollments, completion percentages, study hours, quiz performance, and satisfaction ratings.</li>
  <li><strong>Identify at-risk students early</strong> using automated scoring rules/models validated to achieve <strong>&ge; 80% accuracy</strong> against manual educator identification.</li>
  <li><strong>Compare school / cohort performance</strong> side by side via an interactive dashboard with <strong>filters by school, grade, and subject</strong>.</li>
  <li><strong>Eliminate manual term-end reporting effort</strong> through an <strong>auto-generated term-end PDF report</strong> summarizing KPIs, risks, and recommendations.</li>
</ul>

<div class="callout">
  <strong>Who Uses This Deliverable?</strong> (1) <em>School Principals &amp; Network Leadership</em> — cross-school benchmarking and term-end executive packs; (2) <em>Academic Coordinators &amp; Mentors</em> — weekly at-risk intervention lists; (3) <em>Curriculum Team</em> — identifying high-friction courses with excessive hours and low completion.
</div>

<h3>Five Core Analytical Questions to Answer</h3>
<ol>
  <li><strong>At-Risk Identification:</strong> Which engagement and assessment thresholds (low <code>completion_pct</code>, missing/low <code>quiz_score</code>, stalled activity duration, low <code>rating</code>) best predict incomplete outcomes and achieve &ge; 80% accuracy versus manual labels?</li>
  <li><strong>Course &amp; Subject Performance:</strong> Which of the 15 courses drive the highest drop-off or require disproportionately high study hours relative to completion and quiz scores (e.g., <code>{stats['crs_worst_id']}</code> vs. <code>{stats['crs_best_id']}</code>)?</li>
  <li><strong>Location &amp; Track Comparison:</strong> How do completion rates, quiz scores, study hours, and ratings differ across cities (proxy for campuses/regions) and student profile tracks?</li>
  <li><strong>Delivery Mode &amp; Financial Access (Cohort Benchmark):</strong> In the enrollments cohort, how do Online, Offline, and Hybrid delivery modes—and scholarship status—affect completion rates, scores, and post-course outcomes?</li>
  <li><strong>Reporting Automation &amp; Actionability:</strong> What standardized KPI scorecard and narrative layout should be auto-compiled into the term-end PDF report so leadership can act immediately on top-risk cohorts?</li>
</ol>

<h2>2. Data Source Inventory &amp; Schema Audit</h2>
<p>All three CSV files provided in the EduTrack data pack were downloaded, inspected programmatically using Python/Pandas, and assessed for schema structure, keys, completeness, logical integrity, and fitness against the project brief.</p>

<table>
  <thead>
    <tr>
      <th style="width:23%">File Name</th>
      <th style="width:11%">Size / Shape</th>
      <th style="width:13%">Primary Key</th>
      <th style="width:16%">Date Coverage</th>
      <th style="width:12%">Join Status</th>
      <th style="width:25%">Reliability &amp; Key Issues</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>edutrack_students.csv</code></td>
      <td>41.4 KB<br>500 &times; 6</td>
      <td><code>student_id</code><br>(<code>STU-0001..0500</code>)</td>
      <td><code>joined_date</code>:<br>2024-01-01 to 2025-06-21</td>
      <td><span class="badge badge-ok">100% Match</span><br>to Interactions</td>
      <td><strong>High reliability.</strong> 0 nulls, 0 dup IDs/emails. 104 unique names reused (never join on <code>name</code>).</td>
    </tr>
    <tr>
      <td><code>edutrack_interactions.csv</code></td>
      <td>154.8 KB<br>2,044 &times; 12</td>
      <td><code>interaction_id</code><br>(<code>INT-00001..02044</code>)</td>
      <td>Enroll: 2024-01-07–2025-10-18<br>Last Act: 2024-01-26–2025-12-01</td>
      <td><span class="badge badge-ok">100% Match</span><br>500/500 students</td>
      <td><strong>High reliability (with MNAR nulls).</strong> <code>quiz_score</code> null: {stats['itr_quiz_null']} ({stats['itr_quiz_null_pct']:.1f}%); <code>rating</code> null: {stats['itr_rating_null']} ({stats['itr_rating_null_pct']:.1f}%) — 100% occur when <code>completed='No'</code>. 35 IQR outliers in <code>hours_spent</code> (&gt;51.1h).</td>
    </tr>
    <tr>
      <td><code>da_edtech_enrollments.csv</code></td>
      <td>35.3 KB<br>500 &times; 10</td>
      <td><code>enrol_id</code><br>(<code>ENR-0001..0500</code>)</td>
      <td><code>enrol_date</code>:<br>2023-01-03 to 2024-12-28</td>
      <td><span class="badge badge-bad">0% Match</span><br><code>ST-xxxxx</code> IDs</td>
      <td><strong>Medium reliability / Separate cohort.</strong> 442 unique IDs, 0 overlap with <code>STU-xxxx</code>. <code>score_pct</code> null: {stats['enr_score_null']} ({stats['enr_score_null_pct']:.1f}%); <code>employment_outcome</code> null: {stats['enr_emp_null']} ({stats['enr_emp_null_pct']:.1f}%); {stats['enr_dup_pair']} duplicate <code>(student_id, course)</code> pairs.</td>
    </tr>
  </tbody>
</table>

<div class="img-box">
  <img src="fig_data_completeness.png" alt="Data Completeness Chart">
  <div class="cap">Figure 1: Non-null completeness across all 28 columns in the 3 provided EduTrack CSV source files. Red bars highlight columns with missing data requiring explicit handling (imputation flags or exclusion rules).</div>
</div>

<div class="callout-warn">
  <strong>Critical Schema &amp; Brief Gap Flagged for Stakeholder Confirmation (Week 2):</strong>
  <ul style="margin-bottom:0;">
    <li><strong>Missing Dimensions:</strong> The brief specifies filtering by <em>school, grade, and subject</em>, whereas the datasets provide <code>city</code> (10 cities), <code>profile</code> (5 learning tracks), and <code>course_id</code> (15 anonymous codes <code>CRS-001..CRS-015</code>, no course name lookup table). Until a master lookup table is supplied, <code>city</code>/<code>profile</code>/<code>course_id</code> serve as documented proxies for campus/grade/subject.</li>
    <li><strong>No Manual At-Risk Labels Yet:</strong> To validate the acceptance criterion (<em>&ge; 80% accuracy vs. manual</em>), we must request a labelled manual review subset or document a transparent rubric-based reference dataset in Week 2–3.</li>
    <li><strong>Disconnected Third File:</strong> <code>da_edtech_enrollments.csv</code> uses <code>ST-xxxxx</code> IDs from 2023–2024 and cannot be joined to <code>edutrack_students.csv</code> without a crosswalk key. It will be analyzed as a supplementary benchmark table (delivery mode, fee, scholarship, and employment outcomes).</li>
  </ul>
</div>

<div class="page-break"></div>

<h3>Detailed Column Dictionary &amp; Integrity Checks</h3>
<table>
  <thead>
    <tr><th style="width:20%">Table</th><th style="width:18%">Column</th><th style="width:10%">Type</th><th style="width:11%">Nulls (%)</th><th style="width:10%">Unique</th><th style="width:31%">Audit Notes / Business Meaning</th></tr>
  </thead>
  <tbody>
    <tr><td rowspan="6"><strong>Students</strong><br>(500 rows)</td><td><code>student_id</code></td><td>str</td><td>0 (0.0%)</td><td>500</td><td>Primary key (<code>STU-0001..0500</code>). Zero duplicates.</td></tr>
    <tr><td><code>name</code></td><td>str</td><td>0 (0.0%)</td><td>104</td><td>Reused names across students — never use as join key.</td></tr>
    <tr><td><code>email</code></td><td>str</td><td>0 (0.0%)</td><td>500</td><td>All unique; valid <code>@edutrack.in</code> domain format.</td></tr>
    <tr><td><code>city</code></td><td>str</td><td>0 (0.0%)</td><td>10</td><td>Kolkata (66), Chennai (62), Mumbai (59), Delhi (51)… Jaipur (39).</td></tr>
    <tr><td><code>profile</code></td><td>str</td><td>0 (0.0%)</td><td>5</td><td>5 tracks (Data Analyst Track: 123 … Analytics Track: 84).</td></tr>
    <tr><td><code>joined_date</code></td><td>date</td><td>0 (0.0%)</td><td>334</td><td>No enrollments precede <code>joined_date</code> (0 violations).</td></tr>
    <tr><td rowspan="12"><strong>Interactions</strong><br>(2,044 rows)</td><td><code>interaction_id</code></td><td>str</td><td>0 (0.0%)</td><td>2,044</td><td>Unique event/enrollment record key.</td></tr>
    <tr><td><code>student_id</code></td><td>str</td><td>0 (0.0%)</td><td>500</td><td>FK → Students (100% referential integrity; ~4.09 courses/student).</td></tr>
    <tr><td><code>course_id</code></td><td>str</td><td>0 (0.0%)</td><td>15</td><td><code>CRS-001..015</code> (117–154 rows each). Needs course-name lookup.</td></tr>
    <tr><td><code>enrollment_date</code></td><td>date</td><td>0 (0.0%)</td><td>588</td><td>Valid ISO dates (2024-01-07 to 2025-10-18).</td></tr>
    <tr><td><code>last_activity_date</code></td><td>date</td><td>0 (0.0%)</td><td>589</td><td>Always &ge; <code>enrollment_date</code> (0 violations); span 1–60 days.</td></tr>
    <tr><td><code>completion_pct</code></td><td>int</td><td>0 (0.0%)</td><td>87</td><td>Range 5–100%, median 100%, mean 78.0%.</td></tr>
    <tr><td><code>hours_spent</code></td><td>float</td><td>0 (0.0%)</td><td>474</td><td>Range 0.4–62.6h, median 19.5h; {stats['itr_hours_outliers']} IQR outliers (&gt;51.1h).</td></tr>
    <tr><td><code>quiz_score</code></td><td>float</td><td>234 (11.5%)</td><td>81</td><td>Range 20–100, mean 62.9. All nulls in <code>completed='No'</code> (MNAR).</td></tr>
    <tr><td><code>rating</code></td><td>float</td><td>442 (21.6%)</td><td>5</td><td>Scale 1–5, mean 4.07. All nulls in <code>completed='No'</code> (MNAR).</td></tr>
    <tr><td><code>certificate_earned</code></td><td>str</td><td>0 (0.0%)</td><td>2</td><td><strong>Redundant:</strong> 100% identical to <code>completed</code>.</td></tr>
    <tr><td><code>device</code></td><td>str</td><td>0 (0.0%)</td><td>3</td><td>Desktop (832), Mobile (802), Tablet (410).</td></tr>
    <tr><td><code>completed</code></td><td>str</td><td>0 (0.0%)</td><td>2</td><td>Yes: {stats['itr_yes']} (57.4%), No: {stats['itr_no']} (42.6%). Matches <code>completion_pct==100</code>.</td></tr>
    <tr><td rowspan="10"><strong>Enrollments</strong><br>(500 rows)</td><td><code>enrol_id</code></td><td>str</td><td>0 (0.0%)</td><td>500</td><td>Primary key (<code>ENR-0001..0500</code>).</td></tr>
    <tr><td><code>student_id</code></td><td>str</td><td>0 (0.0%)</td><td>442</td><td><code>ST-xxxxx</code> format — 0 overlap with Students table.</td></tr>
    <tr><td><code>course</code></td><td>str</td><td>0 (0.0%)</td><td>10</td><td>Named courses (Cloud Computing: 66 … Finance: 37).</td></tr>
    <tr><td><code>enrol_date</code></td><td>date</td><td>0 (0.0%)</td><td>364</td><td>2023-01-03 to 2024-12-28 (prior cohort window).</td></tr>
    <tr><td><code>mode</code></td><td>str</td><td>0 (0.0%)</td><td>3</td><td>Offline (178), Online (161), Hybrid (161).</td></tr>
    <tr><td><code>fee_inr</code></td><td>int</td><td>0 (0.0%)</td><td>6</td><td>INR 0 to 29,999 (median 9,999); no negative values.</td></tr>
    <tr><td><code>scholarship</code></td><td>int</td><td>0 (0.0%)</td><td>2</td><td>Binary: 26.8% scholarship (134/500).</td></tr>
    <tr><td><code>completed</code></td><td>int</td><td>0 (0.0%)</td><td>2</td><td>Binary: 66.2% completed (331/500).</td></tr>
    <tr><td><code>score_pct</code></td><td>float</td><td>130 (26.0%)</td><td>59</td><td>Range 40–98%, mean 68.2% (85 nulls among completed rows).</td></tr>
    <tr><td><code>employment_outcome</code></td><td>str</td><td>107 (21.4%)</td><td>4</td><td>Hired (106), Seeking (102), Freelancing (97), Higher Studies (88).</td></tr>
  </tbody>
</table>

<h3>Initial Baseline Signal Preview</h3>
<p>An early sanity check across the joined Students + Interactions tables reveals dramatic variation by course—validating that our data contains meaningful signal for Week 3–6 modeling and dashboards:</p>
<div class="img-box">
  <img src="fig_course_completion.png" alt="Course Completion Baseline">
  <div class="cap">Figure 2: Early baseline showing a &gt;2&times; completion spread from {stats['crs_worst_id']} ({stats['crs_worst_rate']:.1f}%, {stats['crs_worst_hrs']:.1f}h avg) to {stats['crs_best_id']} ({stats['crs_best_rate']:.1f}%).</div>
</div>

<h2>3. Mapping the 4 Acceptance Criteria to the 12-Week Roadmap</h2>
<p>Every project acceptance criterion is mapped cleanly to its build, validation, integration, and final-delivery weeks in alignment with the EduTrack milestone schedule:</p>

<table>
  <thead>
    <tr>
      <th style="width:10%">Weeks</th>
      <th style="width:20%">Phase &amp; Milestone</th>
      <th style="width:27%">Acceptance Criterion Covered</th>
      <th style="width:22%">Primary Data Source</th>
      <th style="width:21%">Key Output / Gate</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>W1–W2</strong></td>
      <td>Phase 1: Discovery,<br>Brief &amp; Approach</td>
      <td>Foundation for <strong>all 4 criteria</strong><br>(scope, risks, schema gaps)</td>
      <td>All 3 CSVs + brief</td>
      <td>Week 1 Inventory Report,<br>Week 2 Approach &amp; Risk Note</td>
    </tr>
    <tr>
      <td><strong>W3</strong></td>
      <td>Phase 1: Data Pipeline<br>+ Baseline Metrics</td>
      <td><strong>C1:</strong> At-risk student flag &ge; 80% accuracy vs. manual <em>(plan &amp; baseline)</em></td>
      <td><code>edutrack_students.csv</code> +<br><code>edutrack_interactions.csv</code></td>
      <td>Repeatable Python/SQL pipeline,<br>baseline KPIs &amp; Git versioning</td>
    </tr>
    <tr>
      <td><strong>W4</strong></td>
      <td>Phase 2: At-Risk Model<br>Refine &amp; Validate</td>
      <td><strong>C1:</strong> At-risk student flag &ge; 80% accuracy vs. manual <em>(validate &amp; prove)</em></td>
      <td><code>edutrack_students.csv</code> +<br>interactions features</td>
      <td>Validated flag notebook,<br>accuracy matrix &ge; 80%, insights</td>
    </tr>
    <tr>
      <td><strong>W5–W6</strong></td>
      <td>Phase 2: Dashboard Draft<br>&amp; Deep-Dive Analysis</td>
      <td><strong>C2:</strong> School comparison dashboard<br><em>(plan, draft, deep-dive, validate)</em></td>
      <td><code>edutrack_interactions.csv</code> +<br><code>da_edtech_enrollments.csv</code></td>
      <td>Comparison dashboard prototype,<br>cohort/course deep-dive findings</td>
    </tr>
    <tr>
      <td><strong>W7–W8</strong></td>
      <td>Phase 2–3: Term-End<br>PDF Report Engine</td>
      <td><strong>C3:</strong> Term-end PDF report auto-generated <em>(plan, build &amp; validate)</em></td>
      <td><code>edutrack_students.csv</code> +<br><code>edutrack_interactions.csv</code></td>
      <td>Automated Python PDF generator<br>producing term-end packs</td>
    </tr>
    <tr>
      <td><strong>W9–W10</strong></td>
      <td>Phase 3: Dashboard v1,<br>Filters &amp; Peer Review</td>
      <td><strong>C4:</strong> Filters by school, grade, subject<br><em>(build, peer review &amp; validate)</em></td>
      <td><code>edutrack_students.csv</code> +<br>lookup mapping table</td>
      <td>Interactive dashboard v1 with<br>multi-dimensional filter checks</td>
    </tr>
    <tr>
      <td><strong>W11</strong></td>
      <td>Phase 3: Integration &amp;<br>Criteria Review</td>
      <td><strong>All 4 criteria (C1–C4):</strong><br>end-to-end QA &amp; gap closure</td>
      <td>Integrated analytics<br>layer / SQLite DB</td>
      <td>Criteria → Evidence → Status<br>audit table &amp; mentor sign-off</td>
    </tr>
    <tr>
      <td><strong>W12</strong></td>
      <td>Phase 3: Final Dashboard<br>&amp; Strategic Brief</td>
      <td><strong>All 4 criteria (C1–C4):</strong><br>final client handover &amp; viva</td>
      <td>Final validated outputs</td>
      <td>Live dashboard URL, GitHub repo,<br>2-page strategic brief &amp; presentation</td>
    </tr>
  </tbody>
</table>

<h2>4. Recommended Next Steps for Week 2</h2>
<ol>
  <li>Confirm with mentor whether <strong>EduTrack Schools Network</strong> is locked in before <strong>29 Dec 2026</strong> and resolve the 3 schema gaps (<code>course_id</code> names, <code>city/profile</code> vs. <code>school/grade</code> mapping, manual at-risk ground-truth labels).</li>
  <li>Submit the <strong>Week 2 Approach Note &amp; Risk Register</strong> detailing tools (Python/Pandas, SQLite, Looker Studio / Plotly, automated HTML-to-PDF) and mitigation steps for MNAR missingness and the unlinked enrollments file.</li>
  <li>Begin building the repeatable cleaning + feature engineering pipeline (reusing Day 3 EDA findings and Day 4 cleaning log).</li>
</ol>

<div class="footer">
  <span>EduTrack Schools Network — Week 1 Milestone Deliverable</span>
  <span>Prepared by Soniya S (Data Analyst Intern, Cynaris Solutions) · 24 Dec 2026</span>
</div>

</body>
</html>
"""

html_path = OUT / "week1_milestone_report.html"
html_path.write_text(html, encoding="utf-8")

# Also write portal-ready summary text
summary_text = (
    "Week 1 Milestone Completed — Stakeholder Brief, Data Inventory & 12-Week Roadmap (EduTrack Schools Network)\n\n"
    "1. Brief Restated & Analytical Questions:\n"
    "Restated EduTrack's goal of building a centralized academic performance analytics platform across 15 schools (~500 staff) "
    "to track student progress, flag at-risk students (>=80% accuracy vs. manual), compare school/cohort performance, and "
    "auto-generate term-end PDF reports. Defined 5 analytical questions covering at-risk thresholds, course friction, "
    "city/track comparisons, delivery-mode/scholarship benchmarks, and automated PDF reporting.\n\n"
    "2. Data Pack Inventory & Quality Audit (3 CSVs, 3,044 rows total):\n"
    "- edutrack_students.csv (500 rows x 6 cols, 0 nulls, unique STU-0001..0500, 10 cities, 5 profile tracks).\n"
    "- edutrack_interactions.csv (2,044 rows x 12 cols, 100% FK match to students, 15 course_ids, 57.4% completed; "
    "MNAR missingness: 234 null quiz_scores [11.5%] and 442 null ratings [21.6%] all occur when completed='No'; "
    "certificate_earned duplicates completed; 35 IQR outliers in hours_spent > 51.1h).\n"
    "- da_edtech_enrollments.csv (500 rows x 10 cols, ST-xxxxx IDs with 0 overlap to STU-xxxx — separate 2023–2024 cohort; "
    "130 null score_pct [26.0%], 107 null employment_outcome [21.4%], 3 duplicate (student_id, course) pairs).\n"
    "- Key schema gaps flagged: missing school/grade/subject lookup tables (proxies: city/profile/course_id) and manual at-risk labels.\n\n"
    "3. Acceptance Criteria Mapped to Weeks 1–12:\n"
    "W1–W2 discovery & approach -> W3–W4 Criterion 1 (At-risk flag >=80%) -> W5–W6 Criterion 2 (School comparison dashboard) -> "
    "W7–W8 Criterion 3 (Auto-generated term-end PDF report) -> W9–W10 Criterion 4 (Filters: school, grade, subject) -> "
    "W11 integration & criteria-to-evidence QA -> W12 final dashboard, strategic brief & presentation.\n\n"
    "Attached: Week1_EduTrack_Milestone_Report.pdf (includes full column dictionary, completeness chart, baseline course chart, and roadmap)."
)
(OUT / "week1_milestone_summary.txt").write_text(summary_text, encoding="utf-8")
print("Wrote HTML and summary text successfully:", html_path)
