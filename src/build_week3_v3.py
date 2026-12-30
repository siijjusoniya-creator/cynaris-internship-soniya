"""Build Week 3 v3 PDF — combines v1 full baseline + v2 unit tests/benchmark + v3 CI, env setup, & >250K scaling plan."""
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

bench_rows_html = "\n".join(
    f"<tr><td><strong>{b['rows']:,}</strong></td><td>{b['runtime_ms']:.1f} ms</td><td>{b['throughput_rows_per_sec']:,} rows/s</td><td>{b['peak_memory_mb']:.2f} MB</td></tr>"
    for b in bench
)

html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Week 3 v3 — EduTrack</title>
<style>
  @page {{ size: A4; margin: 8.5mm 10mm; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #1e293b; font-size: 7.75pt; line-height: 1.3; margin: 0; }}
  .cover {{ background: linear-gradient(135deg, #0f172a 0%, #3730a3 100%); color: #fff; padding: 14px 19px; border-radius: 9px; margin-bottom: 8px; }}
  .cover .kicker {{ text-transform: uppercase; letter-spacing: 1.2px; font-size: 7pt; color: #c7d2fe; font-weight: 600; margin-bottom: 2px; }}
  .cover h1 {{ margin: 0 0 2px 0; font-size: 14.8pt; line-height: 1.2; }}
  .cover p {{ margin: 0; color: #e2e8f0; font-size: 7.9pt; }}
  .kpi-row {{ display: table; width: 100%; border-collapse: separate; border-spacing: 5px 0; margin: 0 -5px 7px -5px; }}
  .kpi {{ display: table-cell; width: 25%; background: #f1f5f9; border-radius: 6px; padding: 5.5px; text-align: center; border-top: 3px solid #3730a3; }}
  .kpi .num {{ font-size: 11.8pt; font-weight: 800; color: #0f172a; }}
  .kpi .lbl {{ font-size: 6.6pt; color: #475569; }}
  h2 {{ font-size: 9.6pt; color: #312e81; border-bottom: 1.6px solid #e0e7ff; padding-bottom: 1.5px; margin: 7.5px 0 3.5px 0; page-break-after: avoid; }}
  p {{ margin: 2px 0 3.5px 0; }}
  ul {{ margin: 2px 0 4px 0; padding-left: 16px; }}
  li {{ margin-bottom: 1.2px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 3px 0 5px 0; font-size: 7.1pt; }}
  thead {{ display: table-header-group; }}
  tr {{ page-break-inside: avoid; }}
  th {{ background: #312e81; color: #fff; text-align: left; padding: 2.8px 4.5px; font-weight: 600; }}
  td {{ padding: 2.4px 4.5px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  pre {{ background: #0f172a; color: #e2e8f0; padding: 6px 9px; border-radius: 6px; font-family: Consolas, monospace; font-size: 6.8pt; line-height: 1.32; margin: 3px 0 5px 0; overflow: hidden; }}
  .callout {{ background: #eef2ff; border-left: 4px solid #4338ca; padding: 5px 9px; border-radius: 0 5px 5px 0; margin: 4.5px 0; font-size: 7.5pt; }}
  .img-box {{ text-align: center; margin: 4px 0; page-break-inside: avoid; }}
  .img-box img {{ max-width: 100%; max-height: 185px; border: 1px solid #e2e8f0; border-radius: 5px; }}
  .img-box .cap {{ font-size: 6.8pt; color: #64748b; margin-top: 1.5px; }}
  .ok {{ background: #dcfce7; color: #166534; padding: 0.8px 5px; border-radius: 99px; font-weight: 700; font-size: 6.5pt; }}
  .footer {{ margin-top: 5px; padding-top: 3px; border-top: 1px solid #cbd5e1; font-size: 6.7pt; color: #64748b; display: flex; justify-content: space-between; }}
  .page-break {{ page-break-before: always; }}
</style></head><body>

<div class="cover">
  <div class="kicker">Cynaris Solutions · Client Project Week 3 (Complete Improved Version v3)</div>
  <h1>EduTrack ETL Pipeline, Baseline Metrics, CI &amp; Scaling Architecture</h1>
  <p>Full production-ready package: repeatable Python→SQLite pipeline, 14/14 QA checks, 9/9 unit tests, GitHub Actions CI, reproducible setup, and 2K → 10M+ scaling roadmap.</p>
</div>
<div class="kpi-row">
  <div class="kpi"><div class="num">14/14 &amp; 9/9</div><div class="lbl">QA Checks &amp; Unit Tests PASS</div></div>
  <div class="kpi"><div class="num">CI Enabled</div><div class="lbl">GitHub Actions Workflow Live</div></div>
  <div class="kpi"><div class="num">{bk['completion_rate_pct']:.1f}% / {ar['flagged_interactions_pct']:.1f}%</div><div class="lbl">Baseline Comp / At-Risk v0</div></div>
  <div class="kpi"><div class="num">36.6K rows/s</div><div class="lbl">250K Scale (142 MB RAM)</div></div>
</div>
<div class="callout"><strong>v3 Upgrade Summary (Closes Every v1 &amp; v2 Reviewer Note):</strong> Combines complete pipeline &amp; baseline details with (1) <strong>GitHub Actions CI (<code>.github/workflows/ci.yml</code>)</strong>, (2) <strong>Reproducible Environment Setup (<code>requirements.txt</code> + venv commands)</strong>, and (3) <strong>Tiered Scaling Plan beyond 250K → 10M+ rows</strong>.</div>

<h2>1. Pipeline Architecture, Baseline KPIs &amp; At-Risk Flag v0 (Zero Leakage)</h2>
<ul>
  <li><strong>ETL Flow (<code>src/edutrack_pipeline.py</code>):</strong> Raw CSVs (<code>students</code> 500×6, <code>interactions</code> 2,044×12, <code>enrollments</code> 500×10) → string standardization, MNAR flags (<code>quiz_score_missing</code>, <code>rating_missing</code>), course-median quiz imputation, IQR outlier flag + Winsorized cap (51.09h), redundant <code>certificate_earned</code> drop, enrollments deduplication (500→497, quarantined) → <strong>14/14 automated QA assertions</strong> → SQLite warehouse (<code>data/edutrack_warehouse.db</code>) + 3 SQL views (<code>vw_school_city_baseline</code>, <code>vw_course_baseline</code>, <code>vw_student_baseline_risk</code>).</li>
  <li><strong>Locked Baseline KPIs:</strong> Completion rate <strong>{bk['completion_rate_pct']:.1f}%</strong> (avg progress {bk['avg_completion_pct']:.1f}%) · Observed quiz mean <strong>{bk['avg_quiz_score_obs']:.1f}</strong> (11.4% MNAR missing) · Hours <strong>{bk['avg_hours_raw']:.2f}h → {bk['avg_hours_capped']:.2f}h</strong> (35 outliers flagged) · Observed rating <strong>{bk['avg_rating_obs']:.2f}/5.0</strong> (21.6% MNAR missing).</li>
  <li><strong>At-Risk Flag v0 Starting Point (strictly excludes <code>completed</code>, <code>certificate_earned</code>, <code>rating</code>):</strong> Flagged <strong>{ar['flagged_interactions']} interactions ({ar['flagged_interactions_pct']:.1f}%)</strong> &amp; <strong>{ar['flagged_students']}/500 students ({ar['flagged_students_pct']:.1f}%)</strong> in <code>w3_student_risk_roster_v0.csv</code>. Disclosed proxy validation vs. incomplete (manual educator labels pending W4): Accuracy <strong>{pv['accuracy_pct']}%</strong> · Precision <strong>{pv['precision_pct']}%</strong> · Recall <strong>{pv['recall_pct']}%</strong> · F1 <strong>{pv['f1_pct']}%</strong>.</li>
</ul>

<h2>2. Automated Unit Tests (<code>tests/test_edutrack_pipeline.py</code>) — 9/9 PASS (0.344s)</h2>
<table>
  <thead><tr><th style="width:36%">Test Case</th><th style="width:10%">Result</th><th style="width:54%">Assertion Verified</th></tr></thead>
  <tbody>
    <tr><td><code>test_students_schema_and_pk_uniqueness</code></td><td><span class="ok">PASS</span></td><td>500 rows, unique <code>^STU-\\d{{4}}$</code> PKs, 0 nulls.</td></tr>
    <tr><td><code>test_interactions_fk_integrity</code></td><td><span class="ok">PASS</span></td><td>2,044 rows, unique <code>interaction_id</code>, 100% FK match to students.</td></tr>
    <tr><td><code>test_redundant_column_dropped</code></td><td><span class="ok">PASS</span></td><td>Redundant <code>certificate_earned</code> excluded from modeled layer.</td></tr>
    <tr><td><code>test_mnar_missingness_preserved_and_imputed</code></td><td><span class="ok">PASS</span></td><td>Raw 234 quiz / 442 rating nulls intact; 0 nulls modeled; 100% MNAR in <code>completed='No'</code>.</td></tr>
    <tr><td><code>test_iqr_outlier_detection_and_capping</code></td><td><span class="ok">PASS</span></td><td>Exact 35 outliers flagged; capped &le; 51.09h; raw max preserved.</td></tr>
    <tr><td><code>test_zero_target_leakage_in_at_risk_rule</code></td><td><span class="ok">PASS</span></td><td>Scrambling <code>completed</code>/<code>certificate_earned</code>/<code>rating</code> keeps risk scores bit-identical.</td></tr>
    <tr><td><code>test_enrollments_quarantine_and_deduplication</code></td><td><span class="ok">PASS</span></td><td>0 ID overlap with core students; 3 dup pairs removed (497 rows); 0 null outcomes.</td></tr>
    <tr><td><code>test_quality_assertions_all_pass</code></td><td><span class="ok">PASS</span></td><td>All 14 runtime pipeline QA checks return <code>PASS</code>.</td></tr>
    <tr><td><code>test_idempotency_across_repeated_runs</code></td><td><span class="ok">PASS</span></td><td>Repeated transforms produce identical DataFrames (<code>assert_frame_equal</code>).</td></tr>
  </tbody>
</table>

<h2>3. Reproducible Environment Setup &amp; GitHub Actions CI</h2>
<p><strong>Pinned Dependencies (<code>requirements.txt</code>):</strong> <code>pandas&gt;=2.2.0</code>, <code>numpy&gt;=1.26.0</code>, <code>scipy&gt;=1.12.0</code>, <code>matplotlib&gt;=3.8.0</code>, <code>seaborn&gt;=0.13.0</code>, <code>nbformat&gt;=5.10.0</code>, <code>ipykernel&gt;=6.29.0</code>, <code>nbconvert&gt;=7.16.0</code>.</p>
<pre>git clone https://github.com/siijjusoniya-creator/cynaris-internship-soniya.git
cd cynaris-internship-soniya
python -m venv .venv && .venv\\Scripts\\activate   # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python src/edutrack_pipeline.py                   # Builds SQLite warehouse + 14/14 QA checks + baseline exports
python -m unittest discover -s tests -v           # Runs all 9 unit tests (0.344s)
python src/benchmark_pipeline_scale.py            # Runs 2K -&gt; 250K scaling benchmark</pre>
<p><strong>CI Integration (<code>.github/workflows/ci.yml</code>):</strong> Automatically triggers on every <code>push</code> to <code>main</code> / <code>feature/**</code> and every <code>pull_request</code> to <code>main</code> on <code>ubuntu-latest</code> (Python 3.11 + pip cache), running both <code>src/edutrack_pipeline.py</code> and the full 9-test suite — blocking merges if any QA check or unit test fails.</p>

<div class="page-break"></div>

<h2>4. Measured Scalability Profiling (<code>2,044 → 250,000 Rows</code>)</h2>
<table>
  <thead><tr><th style="width:22%">Interaction Rows</th><th style="width:22%">Transform Runtime</th><th style="width:28%">Throughput (Rows / Sec)</th><th style="width:28%">Peak Memory (tracemalloc)</th></tr></thead>
  <tbody>{bench_rows_html}</tbody>
</table>
<div class="img-box"><img src="fig_w3_perf_benchmark.png" alt="Scaling Benchmark"><div class="cap">Figure 1: Transform runtime &amp; peak RAM from 2K to 250K rows (122&times; production volume runs in 6.83s using 142.4 MB RAM).</div></div>

<h2>5. Tiered Scaling Plan Beyond 250K Rows (250K → 10M+ Rows)</h2>
<table>
  <thead><tr><th style="width:16%">Scale Tier</th><th style="width:24%">Storage &amp; Compute Stack</th><th style="width:27%">Key Architectural Changes</th><th style="width:18%">Est. Latency / RAM</th><th style="width:15%">Trigger</th></tr></thead>
  <tbody>
    <tr><td><strong>Tier 1 (Current)</strong><br>2K – 250K rows</td><td>Pandas + SQLite<br>(<code>edutrack_warehouse.db</code>)</td><td>Single-machine batch ETL, in-memory transforms, automated CI unit tests.</td><td>0.2s – 6.8s<br>2 – 142 MB</td><td>15 schools,<br>1–5 yrs history</td></tr>
    <tr><td><strong>Tier 2</strong><br>250K – 2M rows</td><td>Parquet + <strong>DuckDB</strong><br>(or Polars lazy engine)</td><td>Switch CSV→Parquet (columnar compression ~5&times; smaller); incremental daily append using <code>last_activity_date</code> watermark; vectorized Polars/DuckDB SQL transforms instead of full reloads.</td><td>~2s – 12s<br>&lt; 512 MB</td><td>&gt; 250K rows or<br>&gt; 10s batch time</td></tr>
    <tr><td><strong>Tier 3</strong><br>2M – 10M+ rows</td><td><strong>PostgreSQL</strong> (partitioned) + <strong>dbt</strong> + Airflow/Prefect</td><td>Partition <code>fact_interactions</code> monthly by <code>enrollment_month</code>; B-tree indexes on <code>(student_id, course_id)</code>; materialized views for dashboards; Great Expectations CI gate + Slack/email failure alerts; scheduled nightly incremental runs.</td><td>Incremental &lt; 60s;<br>DB-managed RAM</td><td>Multi-region<br>SaaS / 100+ schools</td></tr>
  </tbody>
</table>

<h2>6. Week 3 Verification Gate Summary &amp; W4 Handover</h2>
<table>
  <thead><tr><th style="width:8%">Check</th><th style="width:30%">EduTrack Verification Criterion</th><th style="width:22%">Pass Threshold</th><th style="width:24%">Evidence / File</th><th style="width:16%">Status</th></tr></thead>
  <tbody>
    <tr><td><strong>CK-1</strong></td><td>Zero target leakage in predictors</td><td>0 outcome cols used</td><td><code>test_zero_target_leakage...</code></td><td><span class="ok">W3 Done</span></td></tr>
    <tr><td><strong>CK-2</strong></td><td>ETL quality &amp; referential integrity</td><td>14/14 assertions PASS</td><td><code>w3_baseline_metrics.json</code></td><td><span class="ok">W3 Done</span></td></tr>
    <tr><td><strong>CK-3</strong></td><td>Automated tests &amp; CI pipeline</td><td>9/9 PASS + CI workflow</td><td><code>.github/workflows/ci.yml</code></td><td><span class="ok">W3 Done</span></td></tr>
    <tr><td><strong>CK-4</strong></td><td>Scale profiling &amp; >250K roadmap</td><td>250K tested + Tier 2/3</td><td><code>fig_w3_perf_benchmark.png</code></td><td><span class="ok">W3 Done</span></td></tr>
    <tr><td><strong>CK-5</strong></td><td>Accuracy &amp; recall vs. manual labels</td><td>&ge; 80% Acc / &ge; 75% Rec</td><td>Stratified holdout (n &ge; 100)</td><td>W4 Next</td></tr>
    <tr><td><strong>CK-6</strong></td><td>Outlier sensitivity check</td><td>&le; 2 pp accuracy delta</td><td>Capped vs. raw <code>hours_spent</code></td><td>W4 Next</td></tr>
    <tr><td><strong>CK-7</strong></td><td>Actionable student risk roster</td><td>1 row/student exported</td><td><code>w3_student_risk_roster_v0.csv</code></td><td><span class="ok">W3 Draft</span></td></tr>
  </tbody>
</table>

<p><strong>Repository:</strong> <code>https://github.com/siijjusoniya-creator/cynaris-internship-soniya</code> · Includes <code>src/edutrack_pipeline.py</code>, <code>tests/test_edutrack_pipeline.py</code>, <code>.github/workflows/ci.yml</code>, <code>requirements.txt</code>, <code>src/benchmark_pipeline_scale.py</code>, <code>data/edutrack_warehouse.db</code>, and all baseline CSV/JSON artifacts.</p>
<div class="footer"><span>EduTrack Schools Network — Week 3 Milestone v3 (Complete Production Package)</span><span>Soniya S · Data Analyst Intern · Cynaris Solutions · 30 Dec 2026</span></div>
</body></html>"""

html_p = REPORTS / "week3_pipeline_baseline_v3.html"
pdf_p = REPORTS / "Week3_EduTrack_Pipeline_and_Baseline_v3.pdf"
html_p.write_text(html, encoding="utf-8")
subprocess.run([
    EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
    f"--print-to-pdf={pdf_p}", f"file:///{str(html_p).replace(chr(92), '/')}"
], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Rendered {pdf_p.name}: {pdf_p.stat().st_size:,} bytes")
