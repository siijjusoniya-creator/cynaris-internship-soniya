"""Generate HTML & summary text for Week 2 Client Project Milestone (Approach, Tools & Risks)."""
from pathlib import Path

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
OUT = BASE / "reports"
OUT.mkdir(parents=True, exist_ok=True)

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Week 2 Milestone — Approach, Tools &amp; Risks (EduTrack Schools Network)</title>
<style>
  @page { size: A4; margin: 11mm 12mm; }
  body { font-family: 'Segoe UI', Arial, sans-serif; color: #1e293b; font-size: 8.6pt; line-height: 1.4; margin: 0; }
  .cover { background: linear-gradient(135deg, #0f172a 0%, #0f766e 100%); color: #fff; padding: 19px 23px; border-radius: 10px; margin-bottom: 12px; }
  .cover .kicker { text-transform: uppercase; letter-spacing: 1.4px; font-size: 7.4pt; color: #99f6e4; font-weight: 600; margin-bottom: 4px; }
  .cover h1 { margin: 0 0 4px 0; font-size: 17pt; line-height: 1.2; }
  .cover p { margin: 0; color: #e2e8f0; font-size: 8.9pt; }
  .meta-grid { display: table; width: 100%; border-collapse: separate; border-spacing: 7px 0; margin: 0 -7px 11px -7px; }
  .meta-card { display: table-cell; width: 25%; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 7px; padding: 6.5px 9px; }
  .meta-card .label { font-size: 6.9pt; text-transform: uppercase; color: #64748b; font-weight: 600; letter-spacing: 0.4px; }
  .meta-card .val { font-size: 8.7pt; font-weight: 700; color: #0f172a; margin-top: 1px; }
  h2 { font-size: 11.2pt; color: #0f766e; border-bottom: 2px solid #ccfbf1; padding-bottom: 3px; margin: 12px 0 6px 0; page-break-after: avoid; }
  h3 { font-size: 9.4pt; color: #0f172a; margin: 8px 0 3px 0; page-break-after: avoid; }
  p { margin: 3px 0 6px 0; }
  ul, ol { margin: 3px 0 6px 0; padding-left: 18px; }
  li { margin-bottom: 2px; }
  table { width: 100%; border-collapse: collapse; margin: 5px 0 9px 0; font-size: 7.9pt; page-break-inside: auto; }
  thead { display: table-header-group; }
  tr { page-break-inside: avoid; }
  th { background: #0f766e; color: #fff; text-align: left; padding: 4.5px 6px; font-weight: 600; }
  td { padding: 4px 6px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }
  tr:nth-child(even) td { background: #f8fafc; }
  .badge { display: inline-block; padding: 1px 6px; border-radius: 99px; font-size: 6.9pt; font-weight: 700; }
  .hi { background: #fee2e2; color: #991b1b; }
  .med { background: #fef3c7; color: #92400e; }
  .lo { background: #dcfce7; color: #166534; }
  .callout { background: #f0fdfa; border-left: 4px solid #0d9488; padding: 7px 11px; border-radius: 0 6px 6px 0; margin: 7px 0; font-size: 8.3pt; page-break-inside: avoid; }
  .arch-box { background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 8px; padding: 9px 12px; font-family: Consolas, monospace; font-size: 7.6pt; color: #0f172a; text-align: center; margin: 6px 0 9px 0; page-break-inside: avoid; }
  .footer { margin-top: 10px; padding-top: 5px; border-top: 1px solid #cbd5e1; font-size: 7.4pt; color: #64748b; display: flex; justify-content: space-between; }
</style>
</head>
<body>

<div class="cover">
  <div class="kicker">Cynaris Solutions · Data Analyst Internship · Client Project Week 2 Milestone</div>
  <h1>EduTrack Schools Network: Technical Approach, Tools &amp; Risk Register</h1>
  <p>Delivery blueprint covering all 4 acceptance criteria, data provenance &amp; missingness/outlier remediation plan (addressing Week 1 review feedback), risk mitigation, and open stakeholder questions.</p>
</div>

<div class="meta-grid">
  <div class="meta-card"><div class="label">Prepared By</div><div class="val">Soniya S</div></div>
  <div class="meta-card"><div class="label">Client &amp; Track</div><div class="val">EduTrack · Data Analyst</div></div>
  <div class="meta-card"><div class="label">Milestone</div><div class="val">Week 2 — Approach &amp; Risks</div></div>
  <div class="meta-card"><div class="label">Date / Status</div><div class="val">24 Dec 2026 · Draft</div></div>
</div>

<div class="callout">
  <strong>Addressing Week 1 AI Review Feedback (Score: 85/100 ✓):</strong> This Week 2 blueprint expands directly on both reviewer recommendations by adding (1) explicit <strong>data-source provenance &amp; reliability scoring</strong> across all 3 CSVs, and (2) a concrete, testable <strong>missingness (MNAR) and outlier remediation plan</strong> before Week 3 pipeline implementation.
</div>

<h2>1. Technical Architecture &amp; End-to-End Flow</h2>
<div class="arch-box">
  [3 Raw CSV Packs] &nbsp;→&nbsp; [Python/Pandas Cleaning + Quality Logs] &nbsp;→&nbsp; [SQLite Analytics DB] &nbsp;→&nbsp; [At-Risk Model + BI Dashboard + Auto-PDF Generator]
</div>

<h2>2. Deliverable-by-Deliverable Approach &amp; Tool Stack</h2>
<table>
  <thead>
    <tr>
      <th style="width:19%">Deliverable / Criterion</th>
      <th style="width:36%">Delivery Approach (How We Will Build &amp; Validate)</th>
      <th style="width:19%">Primary Tools</th>
      <th style="width:13%">Target Weeks</th>
      <th style="width:13%">Key Failure Mode</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>C1. At-Risk Student Flag</strong><br>(&ge; 80% accuracy vs. manual)</td>
      <td>Engineer features from <code>edutrack_interactions.csv</code> joined to <code>edutrack_students.csv</code>: <code>completion_pct</code>, <code>hours_spent</code>, <code>duration_days</code>, <code>quiz_score</code>, plus binary MNAR flags (<code>quiz_missing</code>, <code>rating_missing</code>). Start with a transparent rule-based baseline (Week 3), then compare Logistic Regression / Decision Tree (Week 4) using stratified train/test split, confusion matrix, precision/recall, and accuracy against manual labels or educator-agreed rubric.</td>
      <td>Python 3.14, Pandas, NumPy, SciPy / scikit-learn, SQLite, Jupyter</td>
      <td>W3–W4<br>(validate W4)</td>
      <td>Label leakage from <code>completed</code> / <code>certificate_earned</code> or missing manual ground truth.</td>
    </tr>
    <tr>
      <td><strong>C2. School Comparison Dashboard</strong></td>
      <td>Model aggregated SQL views by school/city proxy, track, course, and month (KPIs: completion %, avg quiz score, avg study hours, avg rating, at-risk %). Build clean visual hierarchy: executive KPI strip → school ranking bar chart → course friction scatter (hours vs. completion) → monthly trend line. Validate every dashboard metric against Pandas SQL ground-truth queries (±0.1% tolerance).</td>
      <td>SQL (SQLite / DB Browser), Looker Studio or Plotly / Tableau Public, Pandas</td>
      <td>W5–W6<br>(peer review W9)</td>
      <td>Unlinked cohort file (<code>da_edtech_enrollments.csv</code>) accidentally mixed with EduTrack metrics.</td>
    </tr>
    <tr>
      <td><strong>C3. Term-End PDF Report (Auto-Generated)</strong></td>
      <td>Create a reusable Python reporting script that reads the SQLite/cleaned CSV layer for any selected term or school filter, renders Matplotlib/Seaborn summary figures, populates an HTML/CSS executive template (KPI scorecard, top at-risk cohorts, course friction table, 3 prioritized recommendations), and exports a crisp A4 PDF via headless browser (Edge/Chromium) or report engine with zero manual copy-paste.</td>
      <td>Python, Jinja2 / f-string HTML, Matplotlib, Seaborn, Edge Headless PDF</td>
      <td>W7–W8<br>(QA in W11)</td>
      <td>Layout overflow, missing fonts, or hardcoded static numbers instead of dynamic data queries.</td>
    </tr>
    <tr>
      <td><strong>C4. Filters by School, Grade &amp; Subject</strong></td>
      <td>Introduce a clean star-schema dimension layer (<code>dim_school</code>, <code>dim_grade</code>, <code>dim_subject</code>) populated via stakeholder lookup CSVs when supplied—or clearly documented proxy mappings (<code>city → school</code>, <code>profile → grade/track</code>, <code>course_id → subject</code>) until official masters arrive. Wire cascading cross-filters into both the dashboard and the PDF generator CLI parameter flags (<code>--school --grade --subject</code>).</td>
      <td>SQLite views, Looker Studio / Plotly Dash, Python <code>argparse</code></td>
      <td>W9–W10<br>(QA in W11)</td>
      <td>Filter mismatch or empty slices when combining sparse segments (small cell counts).</td>
    </tr>
  </tbody>
</table>

<h2>3. Data Provenance, Reliability Matrix &amp; Cleaning Plan</h2>
<p>Expanding on the Week 1 inventory to establish auditable provenance and exact handling rules before Week 3 pipeline build:</p>

<table>
  <thead>
    <tr>
      <th style="width:20%">Source File &amp; Provenance</th>
      <th style="width:12%">Reliability Tier</th>
      <th style="width:24%">Observed Issue / Metric</th>
      <th style="width:31%">Concrete Handling Rule (W3 Pipeline)</th>
      <th style="width:13%">Validation Check</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>edutrack_students.csv</code><br>(Portal data pack, 500×6)</td>
      <td><span class="badge lo">High (98/100)</span></td>
      <td>0 nulls, 0 dup IDs/emails; 104 distinct names reused across 500 students.</td>
      <td>Enforce <code>student_id</code> (<code>STU-xxxx</code>) as sole primary key; never join on <code>name</code>. Standardize casing/whitespace on <code>city</code> and <code>profile</code>.</td>
      <td>Assert unique PK count = 500 &amp; regex match <code>^STU-\d{4}$</code>.</td>
    </tr>
    <tr>
      <td><code>edutrack_interactions.csv</code><br>(Portal data pack, 2,044×12)</td>
      <td><span class="badge med">High–Med (89/100)</span></td>
      <td><strong>MNAR nulls:</strong> 234 <code>quiz_score</code> (11.5%) &amp; 442 <code>rating</code> (21.6%) — 100% in <code>completed='No'</code>.</td>
      <td><strong>Never blindly drop or mean-impute.</strong> Create binary flags <code>quiz_missing</code> &amp; <code>rating_missing</code>. Keep nulls intact for EDA/BI averages; use flag + median-by-course or sentinel (separate feature) strictly inside modeling pipelines.</td>
      <td>Compare KPI averages before/after flagging (0 shift in observed means).</td>
    </tr>
    <tr>
      <td><code>edutrack_interactions.csv</code><br>(Redundancy &amp; outliers)</td>
      <td><span class="badge med">High–Med (89/100)</span></td>
      <td><code>certificate_earned</code> 100% equals <code>completed</code>; 35 IQR outliers in <code>hours_spent</code> (&gt;51.1h, max 62.6h).</td>
      <td>Drop redundant <code>certificate_earned</code> in modeled view (keep raw archive intact). Retain all 35 high-effort records (valid learner behavior in hard courses like <code>CRS-012</code>) and add <code>hours_outlier_flag</code> + sensitivity-test capped (51.1h) vs. uncapped values in W4 model.</td>
      <td>Verify 0 lost rows; log outlier count &amp; sensitivity delta.</td>
    </tr>
    <tr>
      <td><code>da_edtech_enrollments.csv</code><br>(Portal data pack, 500×10)</td>
      <td><span class="badge med">Medium (72/100)</span></td>
      <td><code>ST-xxxxx</code> IDs (0% overlap with <code>STU-xxxx</code>); 3 dup <code>(student_id, course)</code>; 130 null <code>score_pct</code> (26%); 107 null <code>employment_outcome</code> (21.4%).</td>
      <td><strong>Quarantine from core join</strong> until crosswalk key is provided; analyze as a separate benchmark table. Deduplicate the 3 duplicate pairs (keep latest <code>enrol_date</code>), label missing outcomes as <code>'Unknown'</code>, and impute/flag <code>score_pct</code> only if modeled separately.</td>
      <td>Assert 0 duplicate <code>(student_id, course)</code> rows; separate SQL table.</td>
    </tr>
  </tbody>
</table>

<h2>4. Risk Register &amp; Mitigation Plan</h2>
<table>
  <thead>
    <tr>
      <th style="width:6%">ID</th>
      <th style="width:23%">Risk Description</th>
      <th style="width:10%">Likelihood</th>
      <th style="width:9%">Impact</th>
      <th style="width:36%">Mitigation &amp; Contingency Plan</th>
      <th style="width:16%">Owner / Review</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>R1</strong></td>
      <td>Missing official <strong>school, grade &amp; subject</strong> lookup tables</td>
      <td><span class="badge hi">High</span></td>
      <td><span class="badge hi">High</span></td>
      <td>Request master CSV crosswalk from mentor immediately. If unavailable by W4, keep documented proxy mapping (<code>city → school</code>, <code>profile → track/grade</code>, <code>course_id → subject</code>) in a swappable dimension table so real names drop in with zero code rewrite.</td>
      <td>Mentor + Intern<br>(by W3)</td>
    </tr>
    <tr>
      <td><strong>R2</strong></td>
      <td>No <strong>manual at-risk ground-truth labels</strong> to prove &ge; 80% accuracy</td>
      <td><span class="badge hi">High</span></td>
      <td><span class="badge hi">High</span></td>
      <td>Request a 100–200 student manually reviewed subset from stakeholders. Contingency: co-sign an explicit educator rubric (weighted completion, quiz score, inactivity) as the manual reference benchmark and clearly disclose it in W4 validation.</td>
      <td>Mentor + Intern<br>(by W3)</td>
    </tr>
    <tr>
      <td><strong>R3</strong></td>
      <td><strong>Target leakage</strong> in at-risk model (using <code>completed</code>, <code>certificate_earned</code>, or post-hoc <code>rating</code>)</td>
      <td><span class="badge med">Medium</span></td>
      <td><span class="badge hi">High</span></td>
      <td>Strictly exclude outcome/post-completion columns from predictor features; run an automated feature-allowlist check in the W3–W4 training script and test realistic early-warning accuracy.</td>
      <td>Intern<br>(W3–W4)</td>
    </tr>
    <tr>
      <td><strong>R4</strong></td>
      <td><strong>Unlinked enrollments table</strong> causing misleading cross-table joins</td>
      <td><span class="badge med">Medium</span></td>
      <td><span class="badge med">Medium</span></td>
      <td>Keep <code>da_edtech_enrollments.csv</code> isolated as a supplementary benchmark view (mode/fee/scholarship/outcome analysis) unless an official <code>ST-xxxxx ↔ STU-xxxx</code> mapping is provided.</td>
      <td>Intern<br>(W3+)</td>
    </tr>
    <tr>
      <td><strong>R5</strong></td>
      <td><strong>Tooling / reproducibility issues</strong> (e.g., local Jupyter/PopSQL setup hiccups noted in W1–W2 logs)</td>
      <td><span class="badge med">Medium</span></td>
      <td><span class="badge lo">Low</span></td>
      <td>Standardize on Python + VS Code Jupyter extension (already verified working: <code>ipykernel</code> + <code>nbconvert</code>), SQLite (zero-server DB), and Git version control with pinned scripts.</td>
      <td>Intern<br>(Immediate)</td>
    </tr>
    <tr>
      <td><strong>R6</strong></td>
      <td><strong>MNAR imputation bias</strong> masking dropout signal</td>
      <td><span class="badge med">Medium</span></td>
      <td><span class="badge med">Medium</span></td>
      <td>Use binary missingness flags (<code>quiz_missing</code>, <code>rating_missing</code>) before any imputation and report missing counts transparently in both dashboard tooltips and PDF footnotes.</td>
      <td>Intern<br>(W3–W8)</td>
    </tr>
  </tbody>
</table>

<h2>5. Open Questions for Mentor Confirmation (Before Week 3 Build)</h2>
<ol>
  <li><strong>Project Lock-In:</strong> Confirm that <strong>EduTrack Schools Network</strong> is finalized prior to the <strong>29 Dec 2026</strong> deadline.</li>
  <li><strong>Dimension Mapping:</strong> Can the team provide official names for <code>CRS-001</code>–<code>CRS-015</code> and confirm whether <code>city</code> / <code>profile</code> should serve as proxies for <code>school</code> / <code>grade</code>?</li>
  <li><strong>Ground-Truth At-Risk Labels:</strong> Is there a manually flagged sample of at-risk students for the &ge; 80% accuracy check, or should we define a mentor-approved manual rubric?</li>
  <li><strong>Enrollments File Scope:</strong> Is <code>da_edtech_enrollments.csv</code> intended as a separate historical EdTech benchmark, or is a student-ID crosswalk table available?</li>
  <li><strong>Term-End PDF Audience &amp; Format:</strong> Should the automated PDF generate one consolidated network report, or one PDF per school/track?</li>
</ol>

<div class="callout" style="margin-top:9px;">
  <strong>Week 2 Sign-Off Gate:</strong> Once mentor feedback on Questions 1–5 is confirmed, Week 3 begins with the repeatable Python/SQLite pipeline, automated data-quality assertions, baseline KPIs, and initial at-risk scoring notebook.
</div>

<div class="footer">
  <span>EduTrack Schools Network — Week 2 Milestone Deliverable (Approach, Tools &amp; Risks)</span>
  <span>Prepared by Soniya S (Data Analyst Intern, Cynaris Solutions) · 24 Dec 2026</span>
</div>

</body>
</html>
"""

(OUT / "week2_approach_risks.html").write_text(html, encoding="utf-8")

summary = (
    "Week 2 Milestone — Technical Approach, Tools & Risk Register (EduTrack Schools Network)\n\n"
    "1. Delivery Approach & Tool Stack (All 4 Acceptance Criteria):\n"
    "- C1 (At-risk flag >=80% accuracy vs manual, W3–W4): Feature engineering from joined students+interactions "
    "including MNAR missingness flags (quiz_missing, rating_missing); rule-based baseline then Logistic Regression / Decision Tree "
    "with strict leakage checks (exclude completed/certificate_earned/post-hoc rating).\n"
    "- C2 (School comparison dashboard, W5–W6): SQLite aggregated views + Looker Studio/Plotly dashboard (KPI strip, rankings, "
    "course friction scatter, monthly trend) validated against Pandas ground truth.\n"
    "- C3 (Auto-generated term-end PDF report, W7–W8): Reusable Python script rendering Matplotlib/Seaborn visuals into an HTML/CSS "
    "template exported to A4 PDF dynamically via headless Chromium.\n"
    "- C4 (Filters by school, grade, subject, W9–W10): Star-schema dimensions (swappable proxy mapping city/profile/course_id until "
    "official lookup tables arrive) wired across dashboard & PDF CLI filters.\n\n"
    "2. Addressing Week 1 Review Feedback — Provenance & Cleaning Plan:\n"
    "Added reliability scoring across all 3 CSVs and concrete handling rules for MNAR nulls (binary flags instead of blind mean imputation), "
    "35 hours_spent IQR outliers (retain + flag + W4 sensitivity test), redundant certificate_earned column, and quarantine/deduplication "
    "of the unlinked da_edtech_enrollments.csv cohort (3 duplicate student+course pairs).\n\n"
    "3. Risk Register & Open Questions:\n"
    "Documented 6 prioritized risks (missing lookup tables, missing manual labels, target leakage, unlinked file, tooling, MNAR bias) "
    "with mitigations, plus 5 mentor confirmation questions ahead of Week 3 build.\n\n"
    "Attached: Week2_EduTrack_Approach_and_Risks.pdf"
)
(OUT / "week2_milestone_summary.txt").write_text(summary, encoding="utf-8")
print("Wrote Week 2 HTML and summary successfully.")
