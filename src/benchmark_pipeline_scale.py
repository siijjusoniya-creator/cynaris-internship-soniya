"""Performance profiling for src/edutrack_pipeline.py across scaled data volumes."""
from __future__ import annotations
import json
import sys
import time
import tracemalloc
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import edutrack_pipeline as pipe  # noqa: E402

REPORTS = ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)


def make_scaled_interactions(base_itr: pd.DataFrame, target_rows: int) -> pd.DataFrame:
    reps = int(np.ceil(target_rows / len(base_itr)))
    chunks = []
    for i in range(reps):
        c = base_itr.copy()
        c["interaction_id"] = [f"INT-{i * len(base_itr) + j + 1:06d}" for j in range(len(base_itr))]
        chunks.append(c)
    return pd.concat(chunks, ignore_index=True).iloc[:target_rows].copy()


def main() -> None:
    stu_raw, itr_raw, enr_raw = pipe.extract()
    sizes = [2_044, 10_000, 50_000, 100_000, 250_000]
    results = []

    for n in sizes:
        itr_scaled = make_scaled_interactions(itr_raw, n)
        tracemalloc.start()
        t0 = time.perf_counter()
        pipe.transform(stu_raw, itr_scaled, enr_raw)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        peak_mb = peak_bytes / (1024 * 1024)
        rows_per_sec = n / (elapsed_ms / 1000)
        results.append({
            "rows": n,
            "runtime_ms": round(elapsed_ms, 1),
            "throughput_rows_per_sec": int(rows_per_sec),
            "peak_memory_mb": round(peak_mb, 2),
        })
        print(f"Rows={n:>7,} | Runtime={elapsed_ms:>7.1f} ms | Throughput={rows_per_sec:>10,.0f} rows/s | Peak RAM={peak_mb:>6.2f} MB")

    out_json = REPORTS / "w3_performance_benchmark.json"
    out_json.write_text(json.dumps({"benchmark": results}, indent=2), encoding="utf-8")

    # Plot scaling curves
    df = pd.DataFrame(results)
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.3), dpi=160)
    axes[0].plot(df["rows"] / 1000, df["runtime_ms"], marker="o", linewidth=2.2, color="#4338ca")
    for _, r in df.iterrows():
        axes[0].text(r["rows"]/1000, r["runtime_ms"] + df["runtime_ms"].max()*0.04, f"{r['runtime_ms']:.0f} ms", ha="center", fontsize=7.5, fontweight="bold")
    axes[0].set_title("Transform Runtime vs. Row Volume", fontweight="bold")
    axes[0].set_xlabel("Dataset Size (Thousands of Rows)")
    axes[0].set_ylabel("Runtime (ms)")
    axes[0].set_ylim(0, df["runtime_ms"].max() * 1.22)

    axes[1].plot(df["rows"] / 1000, df["peak_memory_mb"], marker="s", linewidth=2.2, color="#0d9488")
    for _, r in df.iterrows():
        axes[1].text(r["rows"]/1000, r["peak_memory_mb"] + df["peak_memory_mb"].max()*0.04, f"{r['peak_memory_mb']:.1f} MB", ha="center", fontsize=7.5, fontweight="bold")
    axes[1].set_title("Peak Memory (tracemalloc) vs. Row Volume", fontweight="bold")
    axes[1].set_xlabel("Dataset Size (Thousands of Rows)")
    axes[1].set_ylabel("Peak Memory (MB)")
    axes[1].set_ylim(0, df["peak_memory_mb"].max() * 1.22)

    fig.suptitle("EduTrack ETL Pipeline — Scalability & Performance Profiling (2K → 250K Rows)", fontweight="bold", fontsize=11, y=0.98)
    fig.subplots_adjust(top=0.79, bottom=0.16, left=0.08, right=0.97, wspace=0.28)
    fig.savefig(REPORTS / "fig_w3_perf_benchmark.png", bbox_inches="tight", dpi=160)
    plt.close(fig)
    print("Saved benchmark JSON and chart successfully.")


if __name__ == "__main__":
    main()
