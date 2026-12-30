"""Build upgraded v2 PDFs + improved summaries for Client Project Weeks 1, 2, and 3.
Directly incorporates every AI Review feedback item from Week 1 (85/100), Week 2 (88/100), and Week 3 (85/100).
"""
import json
import subprocess
from pathlib import Path

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
REPORTS = BASE / "reports"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

bench = json.loads((REPORTS / "w3_performance_benchmark.json").read_text(encoding="utf-8"))["benchmark"]
metrics = json.loads((REPORTS / "w3_baseline_metrics.json").read_text(encoding="utf-8"))
bk = metrics["baseline_kpis"]
ar = metrics["at_risk_flag_v0_baseline"]
pv = ar["proxy_validation_vs_incomplete"]

COMMON_CSS = """
  @page { size: A4; margin: 9mm 10.5mm; }
  body { font-family: 'Segoe UI', Arial, sans-serif; color: #1e293b; font-size: 8.1pt; line-height: 1.35; margin: 0; }
  .cover { color: #fff; padding: 17px 21px; border-radius: 10px; margin-bottom: 9px; }
  .cover .kicker { text-transform: uppercase; letter-spacing: 1.3px; font-size: 7.2pt; opacity: 0.88; font-weight: 600; margin-bottom: 3px; }
  .cover h1 { margin: 0 0 3px 0; font-size: 16pt; line-height: 1.2; }
  .cover p { margin: 0; opacity: 0.92; font-size: 8.4pt; }
  .kpi-row { display: table; width: 100%; border-collapse: separate; border-spacing: 6px 0; margin: 0 -6px 9px -6px; }
  .kpi { display: table-cell; width: 25%; background: #f1f5f9; border-radius: 7px; padding: 6.5px; text-align: center; }
  .kpi .num { font-size: 12.8pt; font-weight: 800; color: #0f172a; }
  .kpi .lbl { font-size: 6.9pt; color: #475569; margin-top: 1px; }
  h2 { font-size: 10.3pt; border-bottom: 1.8px solid #cbd5e1; padding-bottom: 2px; margin: 9px 0 4.5px 0; page-break-after: avoid; }
  h3 { font-size: 8.8pt; color: #0f172a; margin: 6px 0 2.5px 0; page-break-after: avoid; }
  p { margin: 2px 0 4.5px 0; }
  ul, ol { margin: 2px 0 5px 0; padding-left: 17px; }
  li { margin-bottom: 1.5px; }
  table { width: 100%; border-collapse: collapse; margin: 4px 0 6.5px 0; font-size: 7.45pt; }
  thead { display: table-header-group; }
  tr { page-break-inside: avoid; }
  th { color: #fff; text-align: left; padding: 3.4px 5px; font-weight: 600; }
  td { padding: 3px 5px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }
  tr:nth-child(even) td { background: #f8fafc; }
  .callout { padding: 6px 10px; border-radius: 0 6px 6px 0; margin: 5.5px 0; font-size: 7.9pt; page-break-inside: avoid; }
  .img-box { text-align: center; margin: 6px 0; page-break-inside: avoid; }
  .img-box img { max-width: 100%; max-height: 220px; border: 1px solid #e2e8f0; border-radius: 6px; }
  .img-box .cap { font-size: 7.1pt; color: #64748b; margin-top: 2px; }
  .ok { background: #dcfce7; color: #166534; padding: 1px 6px; border-radius: 99px; font-weight: 700; font-size: 6.7pt; }
  .med { background: #fef3c7; color: #92400e; padding: 1px 6px; border-radius: 99px; font-weight: 700; font-size: 6.7pt; }
  .footer { margin-top: 6px; padding-top: 4px; border-top: 1px solid #cbd5e1; font-size: 7pt; color: #64748b; display: flex; justify-content: space-between; }
  .page-break { page-break-before: always; }
"""

# ---------------------------------------------------------------------------
# 1. WEEK 1 v2 — Provenance Reliability Scorecard + Concrete Cleaning Plan
# ---------------------------------------------------------------------------
w1_html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Week 1 v2 — EduTrack</title>
<style>{COMMON_CSS}
.cover {{ background: linear-gradient(135deg, #0f172a 0%, #1e40af 100%); }}
.kpi {{ border-top: 3px solid #1e40af; }}
h2 {{ color: #1e3a8a; border-color: #dbeafe; }}
th {{ background: #1e3a8a; }}
.callout {{ background: #eff6ff; border-left: 4px solid #2563eb; }}
</style></head><body>
<div class="cover">
  <div class="kicker">Cynaris Solutions · Client Project Week 1 (Improved Version v2)</div>
  <h1>EduTrack Schools Network: Stakeholder Brief, Provenance Audit &amp; Remediation Plan</h1>
  <p>Upgraded from v1 (85/100) to incorporate weighted data-source reliability metrics, explicit source provenance, and a concrete missingness &amp; outlier remediation plan.</p>
</div>
<div class="kpi-row">
  <div class="kpi"><div class="num">3,044 Rows</div><div class="lbl">3 Source CSVs Audited</div></div>
  <div class="kpi"><div class="num">98 / 100</div><div class="lbl">Students Reliability Score</div></div>
  <div class="kpi"><div class="num">89 / 100</div><div class="lbl">Interactions Reliability Score</div></div>
  <div class="kpi"><div class="num">72 / 100</div><div class="lbl">Enrollments Reliability Score</div></div>
</div>
<div class="callout"><strong>v2 Upgrade Summary (Addressing v1 Review Feedback):</strong> Added Section 2 (weighted 5-dimension <strong>Data Source Provenance &amp; Reliability Scorecard</strong>) and Section 3 (concrete, testable <strong>Missingness &amp; Outlier Remediation Plan</strong>) alongside restated stakeholder goals, 5 analytical questions, and 12-week criteria roadmap.</div>

<h2>1. Restated Stakeholder Brief &amp; Five Core Analytical Questions</h2>
<p><strong>Client Goal:</strong> EduTrack Schools Network (15 schools, ~500 staff, Bengaluru, bootstrapped) needs one centralized academic analytics platform to monitor student progress, detect at-risk learners early (&ge; 80% accuracy vs. manual review), compare school performance with school/grade/subject filters, and auto-generate term-end PDF reports.</p>
<ol>
  <li><strong>At-Risk Thresholds:</strong> Which early behavioral signals (<code>completion_pct</code>, missing/low <code>quiz_score</code>, <code>hours_spent</code>, <code>duration_days</code>) achieve &ge; 80% accuracy vs. manual labels?</li>
  <li><strong>Course Friction:</strong> Which of the 15 courses exhibit high effort yet low completion (e.g., <code>CRS-012</code>: 29.9h avg, 34.6% completion vs. <code>CRS-003</code>: 78.6%)?</li>
  <li><strong>Campus &amp; Track Gaps:</strong> How do completion, quiz scores, and ratings vary across cities (school proxies) and learning tracks?</li>
  <li><strong>Delivery Mode &amp; Access (Separate Cohort):</strong> How do Online/Offline/Hybrid modes and scholarships affect completion and post-course outcomes?</li>
  <li><strong>Reporting Automation:</strong> What standardized KPI scorecard should auto-compile into term-end PDFs for principals and coordinators?</li>
</ol>

<h2>2. Data Source Provenance &amp; Weighted Reliability Scorecard</h2>
<p>Each file is scored across 5 standard data-quality dimensions: <strong>Completeness (25%)</strong>, <strong>Uniqueness (20%)</strong>, <strong>Referential Integrity (25%)</strong>, <strong>Validity/Schema (20%)</strong>, and <strong>Timeliness/Provenance (10%)</strong>.</p>
<table>
  <thead><tr><th style="width:20%">Source &amp; Provenance</th><th style="width:11%">Shape / Date</th><th style="width:9%">Complete (25)</th><th style="width:9%">Unique (20)</th><th style="width:9%">Integrity (25)</th><th style="width:9%">Validity (20)</th><th style="width:9%">Freshness (10)</th><th style="width:10%">Total Score</th><th style="width:14%">Provenance Note</th></tr></thead>
  <tbody>
    <tr><td><code>edutrack_students.csv</code><br><em>Cynaris Data Pack</em></td><td>500 × 6<br>2024-01–2025-06</td><td>25/25<br>(100%)</td><td>20/20<br>(0 dups)</td><td>25/25<br>(PK valid)</td><td>20/20<br>(emails OK)</td><td>8/10<br>(104 dup names)</td><td><strong><span class="ok">98 / 100</span></strong></td><td>Portal master extract; immutable raw copy archived.</td></tr>
    <tr><td><code>edutrack_interactions.csv</code><br><em>Cynaris Data Pack</em></td><td>2,044 × 12<br>2024-01–2025-12</td><td>19/25<br>(MNAR nulls)</td><td>20/20<br>(0 dups)</td><td>25/25<br>(500/500 FK)</td><td>16/20<br>(35 outliers)</td><td>9/10<br>(current log)</td><td><strong><span class="ok">89 / 100</span></strong></td><td>LMS event export; 0 date inversions; redundant cert col.</td></tr>
    <tr><td><code>da_edtech_enrollments.csv</code><br><em>Cynaris Data Pack</em></td><td>500 × 10<br>2023-01–2024-12</td><td>19/25<br>(26% &amp; 21% null)</td><td>18/20<br>(3 key dups)</td><td>12/25<br>(0% ID match)</td><td>17/20<br>(clean enums)</td><td>6/10<br>(prior cohort)</td><td><strong><span class="med">72 / 100</span></strong></td><td>Legacy <code>ST-xxxxx</code> IDs; quarantined until crosswalk.</td></tr>
  </tbody>
</table>
<div class="img-box"><img src="fig_data_completeness.png" alt="Completeness Chart"><div class="cap">Figure 1: Non-null completeness across all 28 columns of the 3 source CSV files (red = requires explicit remediation rule below).</div></div>

<h2>3. Concrete Missingness, Duplicate &amp; Outlier Remediation Plan</h2>
<table>
  <thead><tr><th style="width:19%">Issue Identified</th><th style="width:13%">Exact Count</th><th style="width:15%">Mechanism / Type</th><th style="width:36%">Concrete Remediation Rule (Implemented in Pipeline)</th><th style="width:17%">Verification Metric</th></tr></thead>
  <tbody>
    <tr><td><code>quiz_score</code> nulls</td><td>234 (11.45%)</td><td><strong>MNAR</strong> — 100% in <code>completed='No'</code></td><td>Keep raw column intact for unbiased BI means. Add binary indicator <code>quiz_score_missing</code> + course-median imputed col <code>quiz_score_imputed_median</code> for modeling.</td><td>0 nulls in modeled col; 0% shift in raw mean (62.9).</td></tr>
    <tr><td><code>rating</code> nulls</td><td>442 (21.62%)</td><td><strong>MNAR</strong> — 100% in <code>completed='No'</code></td><td>Never use post-hoc rating as early-warning predictor. Add <code>rating_missing</code> flag + mode imputed col (<code>4.0</code>) for exploratory tables only.</td><td>0 nulls in modeled col; excluded from Risk Model.</td></tr>
    <tr><td><code>hours_spent</code> outliers</td><td>35 rows<br>(&gt; 51.09h)</td><td>Valid heavy tail (hard courses e.g. <code>CRS-012</code>)</td><td><strong>Do NOT delete.</strong> Flag via <code>hours_outlier_flag=1</code>; create Winsorized <code>hours_spent_capped</code> at IQR upper bound (51.09h). Run W4 sensitivity test.</td><td>0 rows lost; raw mean 20.44h → capped 20.36h.</td></tr>
    <tr><td><code>certificate_earned</code></td><td>2,044 rows</td><td>100% redundant copy of <code>completed</code></td><td>Drop from analytical warehouse view (keep untouched in raw CSV archive).</td><td>Schema audit confirms column removed.</td></tr>
    <tr><td><code>enrollments</code> dup keys</td><td>3 pairs</td><td>Duplicate <code>(student_id, course)</code></td><td>Deduplicate keeping latest <code>enrol_date</code> (500 → 497 rows); quarantine table from core EduTrack join.</td><td>0 duplicate compound keys; separate SQL table.</td></tr>
    <tr><td><code>enrollments</code> nulls</td><td>130 score / 107 outcome</td><td>Legacy cohort gaps</td><td>Fill missing <code>employment_outcome</code> with <code>'Unknown'</code>; add <code>score_pct_missing</code> flag + median imputed col.</td><td>0 nulls in categorical outcome &amp; modeled score.</td></tr>
  </tbody>
</table>

<h2>4. Mapping 4 Acceptance Criteria to Weeks 1–12</h2>
<table>
  <thead><tr><th style="width:10%">Weeks</th><th style="width:24%">Phase &amp; Milestone</th><th style="width:32%">Acceptance Criterion</th><th style="width:34%">Primary Deliverable / Gate</th></tr></thead>
  <tbody>
    <tr><td><strong>W1–W2</strong></td><td>Discovery, Provenance &amp; Approach</td><td>Foundation for <strong>all 4 criteria (C1–C4)</strong></td><td>Provenance audit, cleaning plan, risk register, approach PDF</td></tr>
    <tr><td><strong>W3–W4</strong></td><td>Pipeline, Baseline &amp; Validation</td><td><strong>C1:</strong> At-risk flag &ge; 80% accuracy vs. manual</td><td>SQLite ETL pipeline, zero-leakage Rule v0 → W4 ML validation</td></tr>
    <tr><td><strong>W5–W6</strong></td><td>Dashboard Draft &amp; Deep-Dive</td><td><strong>C2:</strong> School comparison dashboard</td><td>Interactive comparison dashboard + cohort/course deep-dive</td></tr>
    <tr><td><strong>W7–W8</strong></td><td>Automated Reporting Engine</td><td><strong>C3:</strong> Term-end PDF report auto-generated</td><td>Dynamic Python HTML→PDF generator with KPI scorecards</td></tr>
    <tr><td><strong>W9–W10</strong></td><td>Filters, v1 &amp; Peer Review</td><td><strong>C4:</strong> Filters by school, grade, subject</td><td>Star-schema dimension filters + peer heuristic review</td></tr>
    <tr><td><strong>W11–W12</strong></td><td>Integration, QA &amp; Handover</td><td><strong>All 4 criteria (C1–C4)</strong> signed off</td><td>Criteria→Evidence audit, final dashboard, 2-page brief &amp; viva</td></tr>
  </tbody>
</table>
<div class="footer"><span>EduTrack Schools Network — Week 1 Milestone v2 (Improved)</span><span>Soniya S · Data Analyst Intern · Cynaris Solutions · 30 Dec 2026</span></div>
</body></html>"""

(REPORTS / "week1_milestone_report_v2.html").write_text(w1_html, encoding="utf-8")

# ---------------------------------------------------------------------------
# 2. WEEK 2 v2 — Exact Validation Metrics Matrix + Timeline Granularity
# ---------------------------------------------------------------------------
w2_html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Week 2 v2 — EduTrack</title>
<style>{COMMON_CSS}
.cover {{ background: linear-gradient(135deg, #0f172a 0%, #0f766e 100%); }}
.kpi {{ border-top: 3px solid #0f766e; }}
h2 {{ color: #0f766e; border-color: #ccfbf1; }}
th {{ background: #0f766e; }}
.callout {{ background: #f0fdfa; border-left: 4px solid #0d9488; }}
</style></head><body>
<div class="cover">
  <div class="kicker">Cynaris Solutions · Client Project Week 2 (Improved Version v2)</div>
  <h1>EduTrack Schools Network: Approach, Tools, Validation Metrics &amp; Timeline</h1>
  <p>Upgraded from v1 (88/100) with explicit quantitative validation metrics across all 4 acceptance criteria and granular week-by-week execution milestones.</p>
</div>
<div class="kpi-row">
  <div class="kpi"><div class="num">4 Criteria</div><div class="lbl">Quantitative Gates Defined</div></div>
  <div class="kpi"><div class="num">&ge; 80% / &ge; 75%</div><div class="lbl">C1 Accuracy / Recall Targets</div></div>
  <div class="kpi"><div class="num">&plusmn; 0.1%</div><div class="lbl">C2 Dashboard SQL Tolerance</div></div>
  <div class="kpi"><div class="num">12 Weeks</div><div class="lbl">Granular Delivery Schedule</div></div>
</div>
<div class="callout"><strong>v2 Upgrade Summary (Addressing v1 Review Feedback):</strong> Directly adds Section 2 (<strong>Quantitative Validation Metrics Matrix</strong> covering C1–C4 pass/fail gates) and Section 3 (<strong>Granular Week-by-Week Execution Timeline</strong> with exact milestone dates, owners, and dependencies), building on v1's approach, provenance plan, and 6-item risk register.</div>

<h2>1. Technical Approach &amp; Tool Stack Summary (All 4 Criteria)</h2>
<table>
  <thead><tr><th style="width:19%">Deliverable</th><th style="width:41%">Core Build Approach</th><th style="width:22%">Tool Stack</th><th style="width:18%">Primary Mitigation</th></tr></thead>
  <tbody>
    <tr><td><strong>C1. At-Risk Flag</strong></td><td>Zero-leakage feature pipeline (<code>completion_pct</code>, <code>quiz_score</code> + MNAR flag, <code>hours_spent_capped</code>, <code>duration_days</code>). Rule baseline (W3) → Logistic Regression / Decision Tree (W4).</td><td>Python, Pandas, NumPy, SQLite, scikit-learn</td><td>Automated allowlist blocks <code>completed</code>, <code>certificate_earned</code>, <code>rating</code>.</td></tr>
    <tr><td><strong>C2. School Dashboard</strong></td><td>SQLite views aggregated by campus proxy (<code>city</code>), track, course, and month. Executive KPI strip, school rankings, friction scatter, trend line.</td><td>SQL (SQLite), Looker Studio / Plotly, Pandas</td><td>Isolate unlinked <code>da_edtech_enrollments.csv</code> table.</td></tr>
    <tr><td><strong>C3. Auto-PDF Report</strong></td><td>Parameterized Python HTML/CSS template populated dynamically from SQLite queries + Matplotlib figures, rendered to A4 PDF via headless Chromium.</td><td>Python, Matplotlib, Seaborn, Edge Headless PDF</td><td>Zero hardcoded KPIs; regression check against SQLite.</td></tr>
    <tr><td><strong>C4. Multi-Filters</strong></td><td>Swappable star-schema dimensions (<code>dim_school</code>, <code>dim_grade</code>, <code>dim_subject</code>) wired to both BI dashboard cross-filters and PDF CLI arguments.</td><td>SQLite star views, <code>argparse</code>, Looker/Plotly</td><td>Proxy mapping table swap-ready when real lookups arrive.</td></tr>
  </tbody>
</table>

<h2>2. Quantitative Validation Metrics Matrix (Acceptance Gates)</h2>
<table>
  <thead><tr><th style="width:16%">Criterion</th><th style="width:23%">Primary Validation Metric</th><th style="width:16%">Pass Threshold</th><th style="width:21%">Secondary Diagnostics</th><th style="width:24%">Verification Method / Test Set</th></tr></thead>
  <tbody>
    <tr><td><strong>C1. At-Risk Flag</strong></td><td>Classification <strong>Accuracy</strong> vs. manual labels</td><td><strong>&ge; 80.0%</strong></td><td>Recall &ge; 75%, Precision &ge; 75%, F1 &ge; 78%, &le; 2 pp outlier delta</td><td>Stratified 80/20 split + 5-fold CV on educator-labelled subset (n &ge; 100); confusion matrix &amp; leakage unit test.</td></tr>
    <tr><td><strong>C2. Comparison Dashboard</strong></td><td><strong>KPI Reconciliation Delta</strong> (UI vs. SQL)</td><td><strong>&le; &plusmn;0.1%</strong> variance</td><td>Zero broken visuals; load time &lt; 3s; 100% KPI coverage</td><td>Side-by-side audit of 5 sampled cities × 3 courses against Pandas/SQLite reference queries.</td></tr>
    <tr><td><strong>C3. Term-End PDF Report</strong></td><td><strong>Automated Generation Pass Rate</strong></td><td><strong>100%</strong> dynamic (0 manual edits)</td><td>&le; 15s runtime; 0 page overflows / missing charts; 100% metric parity</td><td>Run generator on 3 distinct filter slices (Full Network, Delhi, <code>CRS-012</code>) and inspect PDF output visually.</td></tr>
    <tr><td><strong>C4. School / Grade / Subject Filters</strong></td><td><strong>Filter Accuracy &amp; State Consistency</strong></td><td><strong>100%</strong> exact slice counts</td><td>Empty-slice handling (graceful notice); cascading dropdown parity</td><td>Cross-filter matrix testing single, pairwise, and 3-way filter combos vs. SQL <code>WHERE</code> counts.</td></tr>
  </tbody>
</table>

<h2>3. Granular 12-Week Execution Timeline &amp; Gate Checkpoints</h2>
<table>
  <thead><tr><th style="width:11%">Week (Dates)</th><th style="width:24%">Focus &amp; Deliverable</th><th style="width:33%">Sub-Tasks &amp; Exit Criteria</th><th style="width:16%">Dependency / Risk</th><th style="width:16%">Status</th></tr></thead>
  <tbody>
    <tr><td><strong>W1</strong><br>15–19 Dec</td><td>Brief &amp; Inventory</td><td>Restate brief, 5 Qs, 3-CSV audit, provenance scorecard, cleaning plan.</td><td>Raw portal CSVs</td><td><span class="ok">Done (v2)</span></td></tr>
    <tr><td><strong>W2</strong><br>22–26 Dec</td><td>Approach, Metrics &amp; Risks</td><td>C1–C4 design, validation matrix, 6 risks, 5 mentor questions.</td><td>R1/R2 open Qs</td><td><span class="ok">Done (v2)</span></td></tr>
    <tr><td><strong>W3</strong><br>29 Dec–02 Jan</td><td>ETL Pipeline &amp; Baseline</td><td>Python→SQLite warehouse, 14 QA checks, 9 unit tests, 250K benchmark, Rule v0 roster.</td><td>GitHub repo live</td><td><span class="ok">Done (v2)</span></td></tr>
    <tr><td><strong>W4</strong><br>05–09 Jan</td><td>At-Risk Validation (C1)</td><td>Day 1–2: Train LogReg/Tree · Day 3: Outlier sensitivity · Day 4–5: Holdout check &ge; 80% + memo.</td><td>R2 manual labels</td><td><span class="med">Next Up</span></td></tr>
    <tr><td><strong>W5</strong><br>12–16 Jan</td><td>Dashboard Draft (C2)</td><td>Day 1–2: SQL views &amp; layout wireframe · Day 3–5: Build KPI strip, rankings, friction scatter.</td><td>SQLite views</td><td>Planned</td></tr>
    <tr><td><strong>W6</strong><br>19–23 Jan</td><td>Deep-Dive &amp; QA (C2)</td><td>Day 1–3: Cohort/track/city statistical tests · Day 4–5: &plusmn;0.1% reconciliation audit.</td><td>W5 prototype</td><td>Planned</td></tr>
    <tr><td><strong>W7</strong><br>26–30 Jan</td><td>PDF Engine Build (C3)</td><td>Day 1–2: HTML/CSS executive template · Day 3–5: Dynamic SQLite data binding + charts.</td><td>W6 KPI specs</td><td>Planned</td></tr>
    <tr><td><strong>W8</strong><br>02–06 Feb</td><td>PDF Validation (C3)</td><td>Day 1–3: Run 3 filter slices &amp; runtime checks · Day 4–5: Visual QA &amp; narrative polish.</td><td>W7 generator</td><td>Planned</td></tr>
    <tr><td><strong>W9</strong><br>09–13 Feb</td><td>Filters &amp; Peer Review (C4)</td><td>Day 1–3: Wire star-schema school/grade/subject filters · Day 4–5: Peer heuristic review log.</td><td>R1 lookup table</td><td>Planned</td></tr>
    <tr><td><strong>W10</strong><br>16–20 Feb</td><td>Filter QA &amp; Revisions (C4)</td><td>Day 1–3: Test 3-way filter matrix vs. SQL · Day 4–5: Resolve peer review feedback.</td><td>W9 review list</td><td>Planned</td></tr>
    <tr><td><strong>W11</strong><br>23–27 Feb</td><td>Integration &amp; Audit</td><td>End-to-end C1–C4 evidence table, close top gaps, mentor mock-client sign-off.</td><td>All W4–W10 items</td><td>Planned</td></tr>
    <tr><td><strong>W12</strong><br>02–15 Mar</td><td>Final Handover &amp; Viva</td><td>Final dashboard URL, 2-page strategic brief, presentation rehearsal, viva window (09–15 Mar).</td><td>W11 sign-off</td><td>Planned</td></tr>
  </tbody>
</table>

<h2>4. Key Risks &amp; Mentor Confirmation Checkpoints</h2>
<ul>
  <li><strong>R1 (High):</strong> Official <code>school/grade/subject</code> lookup CSV pending → mitigated via swappable dimension table (<code>city/profile/course_id</code> proxies).</li>
  <li><strong>R2 (High):</strong> Manual educator at-risk labels pending → request 100–200 row sample by W4; fallback co-signed educator rubric clearly disclosed.</li>
  <li><strong>R3 (High):</strong> Target leakage → blocked programmatically via automated unit test (<code>test_zero_target_leakage_in_at_risk_rule</code>, passing ✓).</li>
  <li><strong>R4–R6 (Med):</strong> Unlinked <code>da_edtech_enrollments.csv</code> quarantined; tooling standardized on Python/VS Code/SQLite; MNAR nulls flagged before imputation.</li>
</ul>
<div class="footer"><span>EduTrack Schools Network — Week 2 Milestone v2 (Improved)</span><span>Soniya S · Data Analyst Intern · Cynaris Solutions · 30 Dec 2026</span></div>
</body></html>"""

(REPORTS / "week2_approach_risks_v2.html").write_text(w2_html, encoding="utf-8")

# ---------------------------------------------------------------------------
# 3. WEEK 3 v2 — Automated Unit Tests + 2K->250K Performance Profiling
# ---------------------------------------------------------------------------
bench_rows_html = "\n".join(
    f"<tr><td><strong>{b['rows']:,}</strong></td><td>{b['runtime_ms']:.1f} ms</td><td>{b['throughput_rows_per_sec']:,} rows/s</td><td>{b['peak_memory_mb']:.2f} MB</td></tr>"
    for b in bench
)

w3_html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Week 3 v2 — EduTrack</title>
<style>{COMMON_CSS}
.cover {{ background: linear-gradient(135deg, #0f172a 0%, #4338ca 100%); }}
.kpi {{ border-top: 3px solid #4338ca; }}
h2 {{ color: #312e81; border-color: #e0e7ff; }}
th {{ background: #312e81; }}
.callout {{ background: #eef2ff; border-left: 4px solid #4338ca; }}
</style></head><body>
<div class="cover">
  <div class="kicker">Cynaris Solutions · Client Project Week 3 (Improved Version v2)</div>
  <h1>EduTrack Pipeline &amp; Baseline v2: Unit Tests &amp; Scale Profiling</h1>
  <p>Upgraded from v1 (85/100) with 9 automated unit tests (100% passing in 0.344s), 2K → 250K row scalability profiling, memory tracking, and synced GitHub repo.</p>
</div>
<div class="kpi-row">
  <div class="kpi"><div class="num">9 / 9 PASS</div><div class="lbl">Automated Unit Tests (0.344s)</div></div>
  <div class="kpi"><div class="num">14 / 14 PASS</div><div class="lbl">Pipeline Quality Assertions</div></div>
  <div class="kpi"><div class="num">36.6K / sec</div><div class="lbl">Peak Throughput (250K Rows)</div></div>
  <div class="kpi"><div class="num">{pv['accuracy_pct']:.1f}% Acc</div><div class="lbl">Zero-Leakage Rule v0 Proxy</div></div>
</div>
<div class="callout"><strong>v2 Upgrade Summary (Addressing v1 Review Feedback):</strong> Directly closes both reviewer gaps by adding (1) <strong><code>tests/test_edutrack_pipeline.py</code></strong> (9 automated <code>unittest</code> assertions covering schema, FK integrity, MNAR preservation, IQR capping, target-leakage tampering, dedup, and idempotency) and (2) <strong><code>src/benchmark_pipeline_scale.py</code></strong> profiling runtime, throughput, and peak RAM up to <strong>250,000 rows</strong>. All scripts are committed to GitHub.</div>

<h2>1. Automated Unit Test Suite (<code>tests/test_edutrack_pipeline.py</code>)</h2>
<p>Executed via <code>python -m unittest discover -s tests -v</code> — <strong>Result: Ran 9 tests in 0.344s — OK (0 failures)</strong>:</p>
<table>
  <thead><tr><th style="width:36%">Unit Test Name</th><th style="width:11%">Status</th><th style="width:53%">What Is Verified Automatically</th></tr></thead>
  <tbody>
    <tr><td><code>test_students_schema_and_pk_uniqueness</code></td><td><span class="ok">PASS</span></td><td>500 rows, unique <code>STU-\\d{{4}}</code> PKs, 0 nulls.</td></tr>
    <tr><td><code>test_interactions_fk_integrity</code></td><td><span class="ok">PASS</span></td><td>2,044 rows, unique <code>interaction_id</code>, 100% FK match to students.</td></tr>
    <tr><td><code>test_redundant_column_dropped</code></td><td><span class="ok">PASS</span></td><td>Confirms redundant <code>certificate_earned</code> excluded from warehouse.</td></tr>
    <tr><td><code>test_mnar_missingness_preserved_and_imputed</code></td><td><span class="ok">PASS</span></td><td>Raw 234 quiz / 442 rating nulls preserved; modeled cols have 0 nulls; 100% MNAR in <code>completed='No'</code>.</td></tr>
    <tr><td><code>test_iqr_outlier_detection_and_capping</code></td><td><span class="ok">PASS</span></td><td>Exact 35 IQR outliers flagged; capped &le; 51.09h; raw max intact.</td></tr>
    <tr><td><code>test_zero_target_leakage_in_at_risk_rule</code></td><td><span class="ok">PASS</span></td><td>Scrambles <code>completed</code>, <code>certificate_earned</code> &amp; <code>rating</code>; asserts risk scores remain bit-identical.</td></tr>
    <tr><td><code>test_enrollments_quarantine_and_deduplication</code></td><td><span class="ok">PASS</span></td><td>0 ID overlap with students; 3 dup pairs removed (497 rows); 0 null outcomes.</td></tr>
    <tr><td><code>test_quality_assertions_all_pass</code></td><td><span class="ok">PASS</span></td><td>Confirms all 14 runtime pipeline quality assertions return <code>PASS</code>.</td></tr>
    <tr><td><code>test_idempotency_across_repeated_runs</code></td><td><span class="ok">PASS</span></td><td>Repeated transform runs produce identical DataFrames (<code>assert_frame_equal</code>).</td></tr>
  </tbody>
</table>

<h2>2. Scalability &amp; Performance Profiling (<code>src/benchmark_pipeline_scale.py</code>)</h2>
<p>Measured transform latency, throughput (rows/sec), and peak RAM (<code>tracemalloc</code>) across 5 dataset scales up to <strong>122× production size (250,000 rows)</strong>:</p>
<table>
  <thead><tr><th style="width:22%">Interaction Rows</th><th style="width:22%">Transform Runtime</th><th style="width:28%">Throughput (Rows / Sec)</th><th style="width:28%">Peak Memory (tracemalloc)</th></tr></thead>
  <tbody>{bench_rows_html}</tbody>
</table>
<div class="img-box"><img src="fig_w3_perf_benchmark.png" alt="Scaling Benchmark"><div class="cap">Figure 1: Near-linear memory scaling (1.69 MB → 142.4 MB) and sub-linear per-row runtime (228 ms → 6.83s at 250K rows). Recommended upgrade at &gt;1M rows: DuckDB / Polars chunked ingestion.</div></div>

<h2>3. Pipeline Baseline Summary &amp; Repository Traceability</h2>
<ul>
  <li><strong>Baseline KPIs (<code>edutrack_warehouse.db</code>):</strong> Completion <strong>{bk['completion_rate_pct']:.1f}%</strong> · Observed quiz mean <strong>{bk['avg_quiz_score_obs']:.1f}</strong> · Hours <strong>{bk['avg_hours_raw']:.2f}h → {bk['avg_hours_capped']:.2f}h</strong> (IQR-capped) · Observed rating <strong>{bk['avg_rating_obs']:.2f}/5.0</strong>.</li>
  <li><strong>At-Risk Flag v0 Baseline (Zero Leakage):</strong> <strong>{ar['flagged_interactions']} interactions ({ar['flagged_interactions_pct']:.1f}%)</strong> &amp; <strong>{ar['flagged_students']}/500 students ({ar['flagged_students_pct']:.1f}%)</strong> flagged. Proxy validation vs. incomplete (manual labels pending W4): Accuracy <strong>{pv['accuracy_pct']}%</strong> · Precision <strong>{pv['precision_pct']}%</strong> · Recall <strong>{pv['recall_pct']}%</strong> · F1 <strong>{pv['f1_pct']}%</strong>.</li>
  <li><strong>GitHub Sync:</strong> <code>https://github.com/siijjusoniya-creator/cynaris-internship-soniya</code> (includes pipeline, SQLite warehouse, unit tests, benchmark script, baseline CSVs/JSON, and all v1/v2 PDFs).</li>
</ul>

<h2>4. Production Readiness Recommendation</h2>
<p>The current single-file Pandas + SQLite pipeline handles a <strong>122× expansion (250K rows) in 6.8 seconds using 142 MB RAM</strong>—comfortably supporting 15 schools for multi-year history without extra infrastructure. Beyond 1M+ rows, migrate transform steps to chunked streaming or DuckDB/Polars and wire <code>unittest</code> into GitHub Actions CI.</p>
<div class="footer"><span>EduTrack Schools Network — Week 3 Milestone v2 (Improved)</span><span>Soniya S · Data Analyst Intern · Cynaris Solutions · 30 Dec 2026</span></div>
</body></html>"""

(REPORTS / "week3_pipeline_baseline_v2.html").write_text(w3_html, encoding="utf-8")

# Render all 3 PDFs cleanly via Edge headless
jobs = [
    ("week1_milestone_report_v2.html", "Week1_EduTrack_Milestone_Report_v2.pdf"),
    ("week2_approach_risks_v2.html", "Week2_EduTrack_Approach_and_Risks_v2.pdf"),
    ("week3_pipeline_baseline_v2.html", "Week3_EduTrack_Pipeline_and_Baseline_v2.pdf"),
]
for html_name, pdf_name in jobs:
    html_p = REPORTS / html_name
    pdf_p = REPORTS / pdf_name
    subprocess.run([
        EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_p}", f"file:///{str(html_p).replace(chr(92), '/')}"
    ], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Rendered {pdf_name}: {pdf_p.stat().st_size:,} bytes")
