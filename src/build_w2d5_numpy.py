"""Create Week 2 Day 5 notebook: notebooks/numpy_analysis.ipynb (all 5 practical tasks + 1M-row benchmark)."""
from pathlib import Path
import nbformat as nbf

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
NB_PATH = BASE / "notebooks" / "numpy_analysis.ipynb"
NB_PATH.parent.mkdir(parents=True, exist_ok=True)

nb = nbf.v4.new_notebook()
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

nb.cells = [
    md(
        "# Week 2 — Day 5: NumPy for Data (`numpy_analysis.ipynb`)\n"
        "**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  \n"
        "**Lesson:** `Week 2 — Day 5: NumPy for Data` (Quiz Passed: 100%)  \n"
        "**Dataset:** EduTrack Schools Network (`data/cleaned_dataset.csv`) + synthetic 1M-row benchmark\n\n"
        "## Practical Tasks Covered\n"
        "1. Create and manipulate **1D, 2D, and 3D NumPy arrays**\n"
        "2. Apply **vectorised operations** (add, multiply, broadcasting, aggregate across axes)\n"
        "3. Use **boolean masking and fancy indexing** for data selection\n"
        "4. Compute **statistical measures**: mean, std, percentiles, and Pearson correlation\n"
        "5. Benchmark **NumPy vectorisation vs. Python loops** on a **1,000,000-row** dataset (with chart)"
    ),
    code(
        "import time\n"
        "from pathlib import Path\n"
        "import numpy as np\n"
        "import pandas as pd\n"
        "import matplotlib.pyplot as plt\n"
        "import seaborn as sns\n\n"
        "sns.set_theme(style='whitegrid', palette='muted')\n"
        "plt.rcParams.update({'figure.dpi': 115, 'axes.titlesize': 12, 'axes.labelsize': 10})\n"
        "DATA_DIR = Path('..') / 'data'\n"
        "OUT_DIR = Path('..') / 'reports'\n"
        "OUT_DIR.mkdir(parents=True, exist_ok=True)\n\n"
        "df = pd.read_csv(DATA_DIR / 'cleaned_dataset.csv')\n"
        "print(f'NumPy version: {np.__version__} | Loaded EduTrack rows: {len(df):,}')"
    ),
    md("## 1. Creating & Manipulating 1D, 2D, and 3D NumPy Arrays"),
    code(
        "# 1D array from EduTrack completion_pct column\n"
        "arr_1d = df['completion_pct'].to_numpy(dtype=np.float64)\n"
        "print(f'1D array: shape={arr_1d.shape}, dtype={arr_1d.dtype}, first 8={arr_1d[:8]}')\n\n"
        "# 2D matrix: [completion_pct, hours_spent_capped, quiz_score_imputed_median, duration_days]\n"
        "cols_2d = ['completion_pct', 'hours_spent_capped', 'quiz_score_imputed_median', 'duration_days']\n"
        "arr_2d = df[cols_2d].to_numpy(dtype=np.float64)\n"
        "print(f'2D matrix: shape={arr_2d.shape}, ndim={arr_2d.ndim}, size={arr_2d.size:,}')\n\n"
        "# 3D tensor: (3 devices x 4 metrics) aggregated across 5 learning tracks -> (5, 3, 4)\n"
        "tracks = sorted(df['profile'].unique())\n"
        "devices = sorted(df['device'].unique())\n"
        "arr_3d = np.zeros((len(tracks), len(devices), len(cols_2d)))\n"
        "for i, t in enumerate(tracks):\n"
        "    for j, dev in enumerate(devices):\n"
        "        sub = df[(df['profile'] == t) & (df['device'] == dev)][cols_2d]\n"
        "        arr_3d[i, j, :] = sub.mean().to_numpy()\n"
        "print(f'3D tensor (tracks x devices x metrics): shape={arr_3d.shape}')\n"
        "print(f'Slice -> Mean completion_pct across devices for {tracks[0]}: {np.round(arr_3d[0, :, 0], 1)}')\n"
        "print('Reshape demo (first 12 completion values -> 3x4):')\n"
        "print(arr_1d[:12].reshape(3, 4))"
    ),
    md("## 2. Vectorised Operations, Broadcasting & Axis Aggregations"),
    code(
        "# Min-Max normalization of all 4 numeric columns using broadcasting (no loops!)\n"
        "col_min = arr_2d.min(axis=0)\n"
        "col_max = arr_2d.max(axis=0)\n"
        "arr_norm = (arr_2d - col_min) / (col_max - col_min)\n"
        "print('Column mins:', np.round(col_min, 2))\n"
        "print('Column maxs:', np.round(col_max, 2))\n"
        "print('Normalized matrix check -> mins:', np.round(arr_norm.min(axis=0), 2), '| maxs:', np.round(arr_norm.max(axis=0), 2))\n\n"
        "# Weighted Engagement Score via vectorised dot product (broadcast weights across 2,044 rows)\n"
        "weights = np.array([0.45, 0.15, 0.30, 0.10])  # completion, hours, quiz, duration\n"
        "engagement_score = (arr_norm @ weights) * 100\n"
        "print(f'\\nWeighted Engagement Score (0-100): mean={engagement_score.mean():.2f}, std={engagement_score.std():.2f}')\n\n"
        "# Axis aggregations on 3D tensor (mean across devices -> axis=1)\n"
        "track_means = arr_3d.mean(axis=1)\n"
        "summary_3d = pd.DataFrame(np.round(track_means, 2), index=tracks, columns=cols_2d)\n"
        "print('\\n3D Tensor Aggregated Across Devices (axis=1):')\n"
        "display(summary_3d)"
    ),
    md("## 3. Boolean Masking & Fancy Indexing"),
    code(
        "hours = df['hours_spent'].to_numpy()\n"
        "quiz = df['quiz_score_imputed_median'].to_numpy()\n"
        "comp = df['completion_pct'].to_numpy()\n\n"
        "# Boolean mask: At-risk candidates (completion < 60% AND quiz < 50)\n"
        "at_risk_mask = (comp < 60) & (quiz < 50)\n"
        "high_effort_incomplete_mask = (hours > 30) & (comp < 70)\n"
        "print(f'At-risk candidates (comp<60 & quiz<50): {at_risk_mask.sum()} rows ({at_risk_mask.mean()*100:.1f}%)')\n"
        "print(f'High-effort struggling (hours>30 & comp<70): {high_effort_incomplete_mask.sum()} rows')\n\n"
        "# Fancy indexing: grab top 5 highest-effort rows and specific columns [0,1,2]\n"
        "top5_idx = np.argsort(hours)[-5:][::-1]\n"
        "print('\\nTop 5 highest-effort rows (fancy indexing):')\n"
        "fancy_df = pd.DataFrame(arr_2d[top5_idx][:, [0, 1, 2]], columns=['completion_pct', 'hours_capped', 'quiz_imputed'])\n"
        "fancy_df.insert(0, 'student_id', df['student_id'].to_numpy()[top5_idx])\n"
        "fancy_df.insert(1, 'course_id', df['course_id'].to_numpy()[top5_idx])\n"
        "fancy_df.insert(2, 'hours_raw', hours[top5_idx])\n"
        "display(fancy_df)"
    ),
    md("## 4. Statistical Measures (Mean, Std, Percentiles & Correlation Matrix)"),
    code(
        "stats_rows = []\n"
        "for i, col in enumerate(cols_2d):\n"
        "    x = arr_2d[:, i]\n"
        "    p10, p25, p50, p75, p90 = np.percentile(x, [10, 25, 50, 75, 90])\n"
        "    stats_rows.append({\n"
        "        'metric': col,\n"
        "        'mean': round(float(np.mean(x)), 2),\n"
        "        'std': round(float(np.std(x, ddof=1)), 2),\n"
        "        'p10': round(p10, 2), 'p25': round(p25, 2),\n"
        "        'median_p50': round(p50, 2), 'p75': round(p75, 2), 'p90': round(p90, 2),\n"
        "    })\n"
        "display(pd.DataFrame(stats_rows))\n\n"
        "corr_mat = np.corrcoef(arr_2d, rowvar=False)\n"
        "corr_df = pd.DataFrame(np.round(corr_mat, 3), index=cols_2d, columns=cols_2d)\n"
        "print('\\nNumPy Pearson Correlation Matrix (np.corrcoef):')\n"
        "display(corr_df)"
    ),
    md("## 5. Performance Benchmark — NumPy Vectorisation vs. Python Loops (1,000,000 Rows)"),
    code(
        "rng = np.random.default_rng(42)\n"
        "N = 1_000_000\n"
        "a_np = rng.uniform(0, 100, size=N)\n"
        "b_np = rng.uniform(0, 100, size=N)\n"
        "a_py = a_np.tolist()\n"
        "b_py = b_np.tolist()\n\n"
        "bench = []\n\n"
        "# Task A: Weighted arithmetic (0.6*a + 0.4*b)\n"
        "t0 = time.perf_counter()\n"
        "res_py = [0.6 * x + 0.4 * y for x, y in zip(a_py, b_py)]\n"
        "t_py_arith = (time.perf_counter() - t0) * 1000\n\n"
        "t0 = time.perf_counter()\n"
        "res_np = 0.6 * a_np + 0.4 * b_np\n"
        "t_np_arith = (time.perf_counter() - t0) * 1000\n"
        "bench.append({'operation': 'Weighted sum (0.6a + 0.4b)', 'python_loop_ms': round(t_py_arith, 2), 'numpy_ms': round(t_np_arith, 2), 'speedup_x': round(t_py_arith / t_np_arith, 1)})\n\n"
        "# Task B: Conditional threshold count (a >= 70 and b >= 50)\n"
        "t0 = time.perf_counter()\n"
        "cnt_py = sum(1 for x, y in zip(a_py, b_py) if x >= 70 and y >= 50)\n"
        "t_py_mask = (time.perf_counter() - t0) * 1000\n\n"
        "t0 = time.perf_counter()\n"
        "cnt_np = int(np.sum((a_np >= 70) & (b_np >= 50)))\n"
        "t_np_mask = (time.perf_counter() - t0) * 1000\n"
        "assert cnt_py == cnt_np\n"
        "bench.append({'operation': 'Boolean mask count (1M)', 'python_loop_ms': round(t_py_mask, 2), 'numpy_ms': round(t_np_mask, 2), 'speedup_x': round(t_py_mask / t_np_mask, 1)})\n\n"
        "# Task C: Mean & standard deviation\n"
        "t0 = time.perf_counter()\n"
        "m_py = sum(a_py) / N\n"
        "sd_py = (sum((x - m_py) ** 2 for x in a_py) / N) ** 0.5\n"
        "t_py_stat = (time.perf_counter() - t0) * 1000\n\n"
        "t0 = time.perf_counter()\n"
        "m_np, sd_np = float(a_np.mean()), float(a_np.std())\n"
        "t_np_stat = (time.perf_counter() - t0) * 1000\n"
        "assert np.isclose(m_py, m_np) and np.isclose(sd_py, sd_np)\n"
        "bench.append({'operation': 'Mean + Std Dev (1M)', 'python_loop_ms': round(t_py_stat, 2), 'numpy_ms': round(t_np_stat, 2), 'speedup_x': round(t_py_stat / t_np_stat, 1)})\n\n"
        "bench_df = pd.DataFrame(bench)\n"
        "display(bench_df)\n\n"
        "# Plot benchmark comparison\n"
        "fig, ax = plt.subplots(figsize=(9.2, 4.0))\n"
        "x = np.arange(len(bench_df))\n"
        "w = 0.36\n"
        "b1 = ax.bar(x - w/2, bench_df['python_loop_ms'], width=w, color='#dc2626', label='Python Loop')\n"
        "b2 = ax.bar(x + w/2, bench_df['numpy_ms'], width=w, color='#0d9488', label='NumPy Vectorised')\n"
        "for bar in b1:\n"
        "    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3, f'{bar.get_height():.1f} ms', ha='center', fontsize=8.3, fontweight='bold')\n"
        "for bar, spd in zip(b2, bench_df['speedup_x']):\n"
        "    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3, f'{bar.get_height():.1f} ms\\n({spd:.0f}x faster)', ha='center', fontsize=8, fontweight='bold', color='#0f766e')\n"
        "ax.set_xticks(x)\n"
        "ax.set_xticklabels(bench_df['operation'], fontsize=9)\n"
        "ax.set_ylabel('Execution Time (ms) — lower is better')\n"
        "ax.set_ylim(0, bench_df['python_loop_ms'].max() * 1.25)\n"
        "ax.set_title('1,000,000-Row Benchmark: Python Loops vs. NumPy Vectorisation', fontweight='bold', pad=10)\n"
        "ax.legend()\n"
        "plt.tight_layout()\n"
        "fig.savefig(OUT_DIR / 'fig_w2d5_numpy_benchmark.png', bbox_inches='tight', dpi=150)\n"
        "plt.show()"
    ),
    md(
        "## 6. CIA Research Note — NumPy Broadcasting\n"
        "**Prompt:** *\"Explain NumPy broadcasting with a practical data analysis example.\"*\n"
        "- **Rule:** When operating on two arrays of different shapes, NumPy aligns dimensions from the **right**; dimensions are compatible when they are **equal** or one of them is **`1`**.\n"
        "- **Practical Example (used in Section 2 above):** Normalizing `arr_2d` of shape `(2044, 4)` by subtracting `col_min` of shape `(4,)` and dividing by `(col_max - col_min)` of shape `(4,)` automatically stretches the 1D column vectors across all `2,044` rows in C-speed without copying memory or writing slow Python loops.\n"
        "- **Why It Matters in Production:** Broadcasting enables clean z-score scaling, weighted KPI scoring, and discount/tax matrices across millions of rows with minimal RAM overhead."
    ),
]

nbf.write(nb, NB_PATH)
print("Created:", NB_PATH)
