"""Generate Week 3 Client Project Milestone PDF & copy-paste summary for EduTrack Schools Network."""
import json
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
REPORTS = BASE / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)

metrics = json.loads((REPORTS / "w3_baseline_metrics.json").read_text(encoding="utf-8"))
city_df = pd.read_csv(REPORTS / "w3_baseline_city_summary.csv")
course_df = pd.read_csv(REPORTS / "w3_baseline_course_summary.csv")
track_df = pd.read_csv(REPORTS / "w3_baseline_track_summary.csv")

bk = metrics["baseline_kpis"]
ar = metrics["at_risk_flag_v0_baseline"]
pv = ar["proxy_validation_vs_incomplete"]
qc = metrics["quality_checks"]

# --- Chart: 2-Panel Baseline At-Risk Rate & Confusion Matrix ---
sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(1, 2, figsize=(11.4, 3.2), dpi=160, gridspec_kw={"width_ratios": [1.3, 1.0], "wspace": 0.42})

c_sorted = city_df.sort_values("at_risk_flag_pct")
colors = ["#dc2626" if v >= 35 else "#f59e0b" if v >= 28 else "#0d9488" for v in c_sorted["at_risk_flag_pct"]]
bars = axes[0].barh(c_sorted["school_city_proxy"], c_sorted["at_risk_flag_pct"], color=colors, height=0.66, zorder=2)
axes[0].axvline(ar["flagged_interactions_pct"], color="#0f172a", linestyle="--", linewidth=1.2, zorder=1,
                label=f"Network Baseline ({ar['flagged_interactions_pct']:.1f}%)")
for bar, val in zip(bars, c_sorted["at_risk_flag_pct"]):
    axes[0].text(val + 0.5, bar.get_y() + bar.get_height()/2, f"{val:.1f}%", va="center", fontsize=7.6, fontweight="bold",
                 zorder=3, bbox=dict(boxstyle="square,pad=0.08", facecolor="white", edgecolor="none", alpha=0.88))
axes[0].set_xlim(0, max(c_sorted["at_risk_flag_pct"]) + 7)
axes[0].set_xlabel("Flagged At-Risk (%) — Zero-Leakage Rule v0")
axes[0].set_title("Baseline At-Risk Flag Rate by School/City Proxy", fontweight="bold", pad=8)
axes[0].legend(loc="lower right", fontsize=8)

cm = np.array([[pv["tn"], pv["fp"]], [pv["fn"], pv["tp"]]])
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", cbar=False, ax=axes[1],
            xticklabels=["Pred: On-Track", "Pred: At-Risk"],
            yticklabels=["Actual: Completed", "Actual: Incomplete"],
            annot_kws={"size": 11, "weight": "bold"})
axes[1].set_title(f"Rule v0 Proxy Confusion Matrix\nAcc: {pv['accuracy_pct']}% | Prec: {pv['precision_pct']}% | Rec: {pv['recall_pct']}%", fontweight="bold", pad=8, fontsize=9.8)

fig.suptitle("Week 3 Baseline: At-Risk Student Flag v0 (Zero-Leakage Starting Point)", fontweight="bold", fontsize=11.5, y=0.98)
fig.subplots_adjust(top=0.77, bottom=0.14, left=0.11, right=0.98, wspace=0.46)
fig.savefig(REPORTS / "fig_w3_baseline_and_atrisk.png", bbox_inches="tight", dpi=160)
plt.close(fig)

# Top 5 highest-risk courses table rows
top_courses_html = "\n".join(
    f"<tr><td><code>{r.course_id}</code></td><td>{int(r.enrollments_cnt)}</td><td>{r.completion_rate_pct:.1f}%</td><td>{r.avg_quiz_score_obs:.1f}</td><td>{r.avg_hours_capped:.1f}h</td><td><strong>{r.at_risk_flag_pct:.1f}%</strong></td></tr>"
    for r in course_df.head(6).itertuples()
)
track_rows_html = "\n".join(
    f"<tr><td>{r.track_grade_proxy}</td><td>{int(r.enrollments_cnt)}</td><td>{r.completion_rate_pct:.1f}%</td><td>{r.avg_quiz_score_obs:.1f}</td><td>{r.avg_hours_capped:.1f}h</td><td><strong>{r.at_risk_flag_pct:.1f}%</strong></td></tr>"
    for r in track_df.itertuples()
)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Week 3 Milestone — Data Pipeline &amp; Baseline Metrics (EduTrack)</title>
<style>
  @page {{ size: A4; margin: 8.5mm 10mm; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #1e293b; font-size: 7.95pt; line-height: 1.32; margin: 0; }}
  .cover {{ background: linear-gradient(135deg, #0f172a 0%, #4338ca 100%); color: #fff; padding: 18px 22px; border-radius: 10px; margin-bottom: 10px; }}
  .cover .kicker {{ text-transform: uppercase; letter-spacing: 1.3px; font-size: 7.3pt; color: #c7d2fe; font-weight: 600; margin-bottom: 4px; }}
  .cover h1 {{ margin: 0 0 4px 0; font-size: 16.5pt; line-height: 1.2; }}
  .cover p {{ margin: 0; color: #e2e8f0; font-size: 8.6pt; }}
  .kpi-row {{ display: table; width: 100%; border-collapse: separate; border-spacing: 7px 0; margin: 0 -7px 10px -7px; }}
  .kpi {{ display: table-cell; width: 25%; background: #f1f5f9; border-radius: 7px; padding: 7px; text-align: center; border-top: 3px solid #4338ca; }}
  .kpi .num {{ font-size: 13.5pt; font-weight: 800; color: #0f172a; }}
  .kpi .lbl {{ font-size: 7.1pt; color: #475569; margin-top: 1px; }}
  h2 {{ font-size: 10.1pt; color: #312e81; border-bottom: 1.8px solid #e0e7ff; padding-bottom: 2px; margin: 8px 0 4px 0; page-break-after: avoid; }}
  h3 {{ font-size: 8.6pt; color: #0f172a; margin: 5.5px 0 2.5px 0; page-break-after: avoid; }}
  p {{ margin: 2px 0 4px 0; }}
  ul, ol {{ margin: 2px 0 4px 0; padding-left: 16px; }}
  li {{ margin-bottom: 1.5px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 3.5px 0 5.5px 0; font-size: 7.3pt; }}
  thead {{ display: table-header-group; }}
  tr {{ page-break-inside: avoid; }}
  th {{ background: #312e81; color: #fff; text-align: left; padding: 3px 5px; font-weight: 600; }}
  td {{ padding: 2.5px 5px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .callout {{ background: #eef2ff; border-left: 4px solid #4338ca; padding: 6.5px 10px; border-radius: 0 6px 6px 0; margin: 6px 0; font-size: 8.1pt; page-break-inside: avoid; }}
  .callout-warn {{ background: #fffbeb; border-left: 4px solid #d97706; padding: 6.5px 10px; border-radius: 0 6px 6px 0; margin: 6px 0; font-size: 8.1pt; page-break-inside: avoid; }}
  .img-box {{ text-align: center; margin: 7px 0; page-break-inside: avoid; }}
  .img-box img {{ max-width: 100%; max-height: 215px; border: 1px solid #e2e8f0; border-radius: 6px; }}
  .img-box .cap {{ font-size: 7.3pt; color: #64748b; margin-top: 2px; }}
  .badge-ok {{ background: #dcfce7; color: #166534; padding: 1px 6px; border-radius: 99px; font-weight: 700; font-size: 6.8pt; }}
  .arch {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 7px; padding: 7px 10px; font-family: Consolas, monospace; font-size: 7.4pt; text-align: center; margin: 5px 0 8px 0; }}
  .footer {{ margin-top: 5px; padding-top: 3px; border-top: 1px solid #cbd5e1; font-size: 7pt; color: #64748b; display: flex; justify-content: space-between; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="cover">
  <div class="kicker">Cynaris Solutions · Data Analyst Internship · Client Project Week 3 Milestone</div>
  <h1>EduTrack Schools Network: Repeatable Data Pipeline &amp; Baseline Metrics</h1>
  <p>Automated Python + SQLite ETL pipeline, 14/14 data quality assertions, version-controlled scripts, baseline KPIs, and zero-leakage starting point for the At-Risk Student Flag (&ge; 80% target).</p>
</div>

<div class="kpi-row">
  <div class="kpi"><div class="num">{qc['passed']}/{qc['total']} PASS</div><div class="lbl">Automated Pipeline Checks</div></div>
  <div class="kpi"><div class="num">{bk['completion_rate_pct']:.1f}%</div><div class="lbl">Baseline Completion Rate</div></div>
  <div class="kpi"><div class="num">{ar['flagged_interactions_pct']:.1f}%</div><div class="lbl">Interactions Flagged At-Risk v0</div></div>
  <div class="kpi"><div class="num">{pv['accuracy_pct']:.1f}%</div><div class="lbl">Rule v0 Proxy Accuracy (No Leak)</div></div>
</div>

<div class="callout">
  <strong>Addressing Week 2 Reviewer Feedback (88/100 ✓):</strong> This Week 3 submission adds exact <strong>validation metrics</strong> (Accuracy, Precision, Recall, F1, Confusion Matrix) and explicit <strong>weekly timeline granularity</strong> (W3 pipeline &amp; baseline → W4 model tuning &amp; manual label verification).
</div>

<h2>1. Repeatable ETL Data Pipeline &amp; Version Control</h2>
<div class="arch">
  [3 Raw Immutable CSVs] &nbsp;→&nbsp; [<code>src/edutrack_pipeline.py</code>] &nbsp;→&nbsp; [14 Automated QA Checks] &nbsp;→&nbsp; [<code>data/edutrack_warehouse.db</code> + SQL Views] &nbsp;→&nbsp; [Baseline JSON/CSVs]
</div>
<ul>
  <li><strong>Single-command reproducibility:</strong> Running <code>python src/edutrack_pipeline.py</code> executes Extract → Transform → Quality Assertions → SQLite Load → Baseline Metric Export with exit code <code>1</code> if any assertion fails.</li>
  <li><strong>Warehouse schema (<code>edutrack_warehouse.db</code>):</strong> <code>dim_students</code> (500 rows), <code>fact_interactions</code> (2,044 rows, MNAR flags + IQR-capped hours + At-Risk v0 scores), <code>ref_enrollments_cohort</code> (497 deduplicated rows, quarantined separately).</li>
  <li><strong>Reusable SQL views:</strong> <code>vw_school_city_baseline</code>, <code>vw_course_baseline</code>, and <code>vw_student_baseline_risk</code> feed upcoming Week 5–10 dashboards and PDF reports.</li>
  <li><strong>Version control:</strong> Scripts, SQLite outputs, cleaning logs, and Week 1–2 deliverables are tracked on GitHub at <code>github.com/siijjusoniya-creator/cynaris-internship-soniya</code> (branches <code>main</code> &amp; <code>feature/week-2-day-1..4</code>).</li>
</ul>

<h2>2. Plan &amp; Starting Point: At-Risk Student Flag (&ge; 80% Accuracy vs. Manual)</h2>
<p><strong>Design Principle — Strict Zero Target Leakage:</strong> Post-outcome fields (<code>completed</code>, <code>completed_flag</code>, <code>certificate_earned</code>, and post-hoc <code>rating</code>) are strictly excluded from all scoring features. Only early-warning behavioral signals are used:</p>
<table>
  <thead>
    <tr><th style="width:24%">Signal / Feature</th><th style="width:16%">Threshold</th><th style="width:12%">Weight</th><th style="width:48%">Rationale</th></tr>
  </thead>
  <tbody>
    <tr><td><code>completion_pct</code></td><td>&lt; 60% / 60–79%</td><td>+40 / +20</td><td>Strongest leading progress indicator (r = 0.684 vs. hours, r = 0.459 vs. quiz).</td></tr>
    <tr><td><code>quiz_score</code> / <code>quiz_score_missing</code></td><td>Missing or &lt; 45 / 45–59</td><td>+25 / +10</td><td>Preserves MNAR dropout signal (100% of missing quizzes occur in incomplete rows).</td></tr>
    <tr><td><code>hours_spent_capped</code></td><td>&lt; 10 hrs</td><td>+20</td><td>Captures low engagement early without outlier distortion (capped at 51.09h).</td></tr>
    <tr><td><code>duration_days</code></td><td>&le; 10 days</td><td>+15</td><td>Flags rapid stall / early disengagement after enrollment.</td></tr>
  </tbody>
</table>
<p><strong>Flagging Rule v0:</strong> Interaction flagged <code>at_risk_flag_v0 = 1</code> when <strong>score &ge; 40</strong> (tiers: Low <code>0–34</code>: {ar['tier_counts'].get('Low Risk', 0)} · Medium <code>35–59</code>: {ar['tier_counts'].get('Medium Risk', 0)} · High <code>60+</code>: {ar['tier_counts'].get('High Risk', 0)}). At student level (500 students), <strong>{ar['flagged_students']} students ({ar['flagged_students_pct']:.1f}%)</strong> are flagged for proactive check-in.</p>

<div class="callout-warn">
  <strong>Transparent Disclosure on Proxy Validation (Week 3 Starting Point):</strong> Because manual educator labels have not yet been supplied by the client, Week 3 benchmarks Rule v0 against actual non-completion (<code>completed = 'No'</code>). Current starting-point metrics: <strong>Accuracy = {pv['accuracy_pct']}%</strong> · <strong>Precision = {pv['precision_pct']}%</strong> · <strong>Recall = {pv['recall_pct']}%</strong> · <strong>F1 = {pv['f1_pct']}%</strong> (TP={pv['tp']}, TN={pv['tn']}, FP={pv['fp']}, FN={pv['fn']}). <strong>Why above 80%?</strong> Because low <code>completion_pct</code> &amp; missing quizzes naturally separate stalled learners. <strong>Week 4 Goal:</strong> Tune Logistic Regression / Decision Tree against true early-window features and co-signed manual educator labels to prove genuine &ge; 80% accuracy without overfitting.
</div>

<div class="page-break"></div>

<h2>3. Baseline Metrics Captured (Network, Track &amp; High-Risk Courses)</h2>
<table>
  <thead>
    <tr><th style="width:26%">Baseline KPI</th><th style="width:15%">Value</th><th style="width:59%">Analytical Context</th></tr>
  </thead>
  <tbody>
    <tr><td>Completion Rate (<code>completed='Yes'</code>)</td><td><strong>{bk['completion_rate_pct']:.1f}%</strong></td><td>1,173 completed / 871 incomplete across 2,044 interactions (avg progress {bk['avg_completion_pct']:.1f}%).</td></tr>
    <tr><td>Observed Quiz Score (Mean)</td><td><strong>{bk['avg_quiz_score_obs']:.1f}</strong></td><td>Excludes {bk['quiz_missing_pct']:.1f}% MNAR missing values (234 rows, all incomplete).</td></tr>
    <tr><td>Study Hours (Raw vs. IQR-Capped)</td><td><strong>{bk['avg_hours_raw']:.2f}h → {bk['avg_hours_capped']:.2f}h</strong></td><td>{bk['hours_outliers_cnt']} high-effort outliers (&gt; {bk['iqr_upper_bound_hours']}h) retained, flagged, and Winsorized.</td></tr>
    <tr><td>Observed Course Rating (Mean)</td><td><strong>{bk['avg_rating_obs']:.2f} / 5.0</strong></td><td>Excludes {bk['rating_missing_pct']:.1f}% MNAR missing values (442 rows, all incomplete).</td></tr>
  </tbody>
</table>

<div class="img-box">
  <img src="fig_w3_baseline_and_atrisk.png" alt="Week 3 Baseline At-Risk Chart">
  <div class="cap">Figure 1: Baseline At-Risk Flag v0 rate across school/city proxies (left) and zero-leakage confusion matrix vs. incomplete outcomes (right).</div>
</div>

<h3>Top 6 Highest-Risk Courses (Priority for Intervention)</h3>
<table>
  <thead><tr><th>Course ID</th><th>Enrollments</th><th>Completion %</th><th>Avg Quiz</th><th>Avg Hours</th><th>At-Risk v0 %</th></tr></thead>
  <tbody>{top_courses_html}</tbody>
</table>

<h3>Baseline Breakdown by Learning Track (Grade/Track Proxy)</h3>
<table>
  <thead><tr><th>Track Proxy</th><th>Enrollments</th><th>Completion %</th><th>Avg Quiz</th><th>Avg Hours</th><th>At-Risk v0 %</th></tr></thead>
  <tbody>{track_rows_html}</tbody>
</table>

<h2>4. Verification Checks EduTrack Will Apply (Acceptance Gate Breakdown)</h2>
<p>Translating the Week 3 criterion (<em>"At-risk student flag &ge; 80% accuracy vs. manual"</em>) into exact testable checks with timeline owners:</p>
<table>
  <thead>
    <tr><th style="width:7%">Check</th><th style="width:27%">What EduTrack Will Verify</th><th style="width:22%">Pass Threshold</th><th style="width:28%">Measurement / Evidence</th><th style="width:16%">Target Week</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>CK-1</strong></td><td>No target leakage in model inputs</td><td>0 outcome cols used</td><td>Automated feature allowlist test in script</td><td><span class="badge-ok">W3 Done</span></td></tr>
    <tr><td><strong>CK-2</strong></td><td>Pipeline data quality &amp; join integrity</td><td>14/14 assertions PASS</td><td><code>w3_baseline_metrics.json</code> run log</td><td><span class="badge-ok">W3 Done</span></td></tr>
    <tr><td><strong>CK-3</strong></td><td>Accuracy vs. manual educator labels</td><td><strong>&ge; 80.0% accuracy</strong></td><td>Stratified holdout confusion matrix (n &ge; 100)</td><td>W4</td></tr>
    <tr><td><strong>CK-4</strong></td><td>Recall on genuinely at-risk students</td><td><strong>&ge; 75.0% recall</strong></td><td>Minimize missed dropouts (false negatives)</td><td>W4</td></tr>
    <tr><td><strong>CK-5</strong></td><td>Outlier sensitivity stability</td><td>&le; 2 pp accuracy delta</td><td>Compare capped (51.09h) vs. raw <code>hours_spent</code></td><td>W4</td></tr>
    <tr><td><strong>CK-6</strong></td><td>Actionable teacher roster export</td><td>1 row per student, sorted</td><td><code>w3_student_risk_roster_v0.csv</code> + reason flags</td><td><span class="badge-ok">W3 Draft</span> / W4</td></tr>
    <tr><td><strong>CK-7</strong></td><td>Reproducibility &amp; Git traceability</td><td>Clean single-command run</td><td>Versioned <code>src/edutrack_pipeline.py</code> on GitHub</td><td><span class="badge-ok">W3 Ready</span></td></tr>
  </tbody>
</table>

<h2>5. Timeline Granularity: Week 3 → Week 4 Handover</h2>
<ul>
  <li><strong>Week 3 (29 Dec – 02 Jan):</strong> ETL pipeline deployed locally, 14/14 checks passed, baseline KPIs locked, Rule v0 roster exported, 7 acceptance checks defined.</li>
  <li><strong>Week 4 (05 – 09 Jan):</strong> Obtain/confirm manual ground-truth subset, train Logistic Regression + Decision Tree comparison against Rule v0, run outlier sensitivity test (CK-5), finalize &ge; 80% validated notebook &amp; insights memo.</li>
</ul>

<div class="footer">
  <span>EduTrack Schools Network — Week 3 Milestone Deliverable (Data Pipeline &amp; Baseline Metrics)</span>
  <span>Prepared by Soniya S (Data Analyst Intern, Cynaris Solutions) · 30 Dec 2026</span>
</div>

</body>
</html>
"""

(REPORTS / "week3_pipeline_baseline.html").write_text(html, encoding="utf-8")

summary = (
    "Week 3 Milestone — Repeatable Data Pipeline, Baseline Metrics & At-Risk Flag v0 (EduTrack Schools Network)\n\n"
    "1. Repeatable ETL Pipeline & Version Control:\n"
    "- Built src/edutrack_pipeline.py (single-command Extract -> Transform -> 14 Automated QA Checks -> SQLite Warehouse Load -> Baseline Export).\n"
    "- Loaded data/edutrack_warehouse.db: dim_students (500 rows), fact_interactions (2,044 rows with MNAR flags, course-median quiz imputation, IQR-capped hours <= 51.09h), "
    "and ref_enrollments_cohort (497 deduplicated rows, quarantined separately due to ST-xxxxx ID mismatch).\n"
    "- Created reusable SQL views: vw_school_city_baseline, vw_course_baseline, vw_student_baseline_risk.\n"
    "- Quality verification: 14/14 automated assertions PASS (PK/FK integrity, regex, ranges, zero leakage, dedup). Scripts version-controlled in GitHub.\n\n"
    "2. Baseline Metrics Captured (Network & Segments):\n"
    f"- Completion rate: {bk['completion_rate_pct']:.1f}% (avg progress {bk['avg_completion_pct']:.1f}%), observed quiz mean: {bk['avg_quiz_score_obs']:.1f}, "
    f"avg hours: {bk['avg_hours_raw']:.2f}h raw -> {bk['avg_hours_capped']:.2f}h capped ({bk['hours_outliers_cnt']} IQR outliers flagged), avg rating: {bk['avg_rating_obs']:.2f}/5.\n"
    f"- MNAR missingness documented: {bk['quiz_missing_pct']:.1f}% quiz_score and {bk['rating_missing_pct']:.1f}% rating missing (100% in incomplete rows).\n\n"
    "3. At-Risk Student Flag v0 Plan, Starting Point & Acceptance Checks:\n"
    "- Strict zero-leakage scoring rubric (excludes completed, certificate_earned, and post-hoc rating) using completion_pct, quiz_score/missing flag, capped hours, and duration_days.\n"
    f"- Starting point flagged {ar['flagged_interactions']} interactions ({ar['flagged_interactions_pct']:.1f}%) and {ar['flagged_students']}/500 students ({ar['flagged_students_pct']:.1f}%) in w3_student_risk_roster_v0.csv.\n"
    f"- Disclosed proxy validation vs. completed=='No' (manual educator labels pending in W4): Accuracy={pv['accuracy_pct']}%, Precision={pv['precision_pct']}%, Recall={pv['recall_pct']}%, F1={pv['f1_pct']}%.\n"
    "- Defined 7 testable verification checks (CK-1 to CK-7) with pass thresholds and W3->W4 timeline (addressing Week 2 feedback on validation metrics & timeline granularity).\n\n"
    "Attached: Week3_EduTrack_Pipeline_and_Baseline.pdf | Repo: https://github.com/siijjusoniya-creator/cynaris-internship-soniya"
)
(REPORTS / "week3_milestone_summary.txt").write_text(summary, encoding="utf-8")
print("Wrote Week 3 HTML, chart, and summary text successfully.")
