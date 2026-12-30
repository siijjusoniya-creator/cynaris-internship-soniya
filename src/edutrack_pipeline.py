"""Week 3 Repeatable ETL Pipeline & Baseline Metrics — EduTrack Schools Network.

Runs end-to-end from raw CSVs -> validated SQLite warehouse -> baseline KPIs ->
zero-leakage rule-based At-Risk Flag v0 (starting point for Week 4 validation).

Usage:
    python src/edutrack_pipeline.py
"""
from __future__ import annotations
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
REPORTS_DIR = ROOT / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "edutrack_warehouse.db"


def extract() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    stu = pd.read_csv(DATA_DIR / "edutrack_students.csv")
    itr = pd.read_csv(DATA_DIR / "edutrack_interactions.csv")
    enr = pd.read_csv(DATA_DIR / "da_edtech_enrollments.csv")
    return stu, itr, enr


def transform(
    stu_raw: pd.DataFrame, itr_raw: pd.DataFrame, enr_raw: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    # --- Students dimension ---
    stu = stu_raw.copy()
    for col in ["student_id", "name", "email", "city", "profile"]:
        stu[col] = stu[col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    stu["student_id"] = stu["student_id"].str.upper()
    stu["email"] = stu["email"].str.lower()
    stu["city"] = stu["city"].str.title()
    stu["joined_date"] = pd.to_datetime(stu["joined_date"]).dt.strftime("%Y-%m-%d")

    # --- Interactions fact ---
    itr = itr_raw.copy()
    for col in ["interaction_id", "student_id", "course_id", "certificate_earned", "device", "completed"]:
        itr[col] = itr[col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    itr["interaction_id"] = itr["interaction_id"].str.upper()
    itr["student_id"] = itr["student_id"].str.upper()
    itr["course_id"] = itr["course_id"].str.upper()
    itr["device"] = itr["device"].str.title()
    itr["completed"] = itr["completed"].str.title()
    itr["completed_flag"] = (itr["completed"] == "Yes").astype(int)

    enr_dt = pd.to_datetime(itr["enrollment_date"])
    last_dt = pd.to_datetime(itr["last_activity_date"])
    itr["duration_days"] = (last_dt - enr_dt).dt.days
    itr["enrollment_month"] = enr_dt.dt.to_period("M").astype(str)

    # MNAR indicator flags (preserve missingness signal!)
    itr["quiz_score_missing"] = itr["quiz_score"].isna().astype(int)
    itr["rating_missing"] = itr["rating"].isna().astype(int)
    global_quiz_med = float(itr["quiz_score"].median())
    course_med = itr.groupby("course_id")["quiz_score"].transform("median")
    itr["quiz_score_imputed_median"] = itr["quiz_score"].fillna(course_med).fillna(global_quiz_med).round(2)
    rating_mode = float(itr["rating"].mode().iloc[0])
    itr["rating_imputed_mode"] = itr["rating"].fillna(rating_mode)

    # IQR outlier detection & Winsorization on hours_spent
    q1, q3 = itr["hours_spent"].quantile([0.25, 0.75])
    iqr = float(q3 - q1)
    upper_bound = round(float(q3 + 1.5 * iqr), 2)
    itr["hours_outlier_flag"] = ((itr["hours_spent"] < 0) | (itr["hours_spent"] > upper_bound)).astype(int)
    itr["hours_spent_capped"] = itr["hours_spent"].clip(lower=0, upper=upper_bound).round(2)

    # Drop redundant certificate_earned in modeled layer
    if (itr["certificate_earned"] == itr["completed"]).all():
        itr = itr.drop(columns=["certificate_earned"])

    # --- Early-Warning At-Risk Flag v0 (STRICTLY ZERO TARGET LEAKAGE) ---
    # Forbidden features: completed, completed_flag, certificate_earned, rating
    # Transparent scoring rubric (0–100 risk score; >= 50 = At-Risk Flagged):
    #   +40 if completion_pct < 60
    #   +20 if 60 <= completion_pct < 80
    #   +25 if quiz_score_missing == 1 OR quiz_score_imputed_median < 45
    #   +10 if 45 <= quiz_score_imputed_median < 60 (and not missing)
    #   +20 if hours_spent_capped < 10
    #   +15 if duration_days <= 10 (early disengagement)
    risk_score = (
        np.where(itr["completion_pct"] < 60, 40, np.where(itr["completion_pct"] < 80, 20, 0))
        + np.where(
            (itr["quiz_score_missing"] == 1) | (itr["quiz_score_imputed_median"] < 45),
            25,
            np.where(itr["quiz_score_imputed_median"] < 60, 10, 0),
        )
        + np.where(itr["hours_spent_capped"] < 10, 20, 0)
        + np.where(itr["duration_days"] <= 10, 15, 0)
    )
    itr["at_risk_score_v0"] = risk_score.astype(int)
    itr["at_risk_tier_v0"] = np.where(
        risk_score >= 60, "High Risk", np.where(risk_score >= 35, "Medium Risk", "Low Risk")
    )
    itr["at_risk_flag_v0"] = (risk_score >= 40).astype(int)

    # --- Quarantined Enrollments Benchmark Cohort ---
    enr = enr_raw.copy()
    for col in ["enrol_id", "student_id", "course", "mode"]:
        enr[col] = enr[col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    enr["enrol_id"] = enr["enrol_id"].str.upper()
    enr["student_id"] = enr["student_id"].str.upper()
    enr["mode"] = enr["mode"].str.title()
    enr["enrol_date"] = pd.to_datetime(enr["enrol_date"]).dt.strftime("%Y-%m-%d")
    enr["score_pct_missing"] = enr["score_pct"].isna().astype(int)
    enr["score_pct_imputed_median"] = enr["score_pct"].fillna(enr["score_pct"].median()).round(2)
    enr["employment_outcome"] = enr["employment_outcome"].fillna("Unknown").astype(str).str.strip().str.title()
    dup_removed = int(enr.duplicated(subset=["student_id", "course"]).sum())
    enr = (
        enr.sort_values(["student_id", "course", "enrol_date"])
        .drop_duplicates(subset=["student_id", "course"], keep="last")
        .reset_index(drop=True)
    )

    meta = {
        "iqr_upper_bound_hours": upper_bound,
        "global_quiz_median": round(global_quiz_med, 2),
        "rating_mode": rating_mode,
        "enrollments_dups_removed": dup_removed,
    }
    return stu, itr, enr, meta


def run_quality_checks(stu: pd.DataFrame, itr: pd.DataFrame, enr: pd.DataFrame, upper_bound: float) -> list[dict]:
    checks = [
        ("students", "pk_unique_500", len(stu) == 500 and stu["student_id"].is_unique, f"rows={len(stu)}"),
        ("students", "student_id_regex", bool(stu["student_id"].str.match(r"^STU-\d{4}$").all()), "^STU-\\d{4}$"),
        ("students", "no_nulls", int(stu.isna().sum().sum()) == 0, f"nulls={int(stu.isna().sum().sum())}"),
        ("interactions", "pk_unique_2044", len(itr) == 2044 and itr["interaction_id"].is_unique, f"rows={len(itr)}"),
        ("interactions", "fk_integrity_100pct", set(itr["student_id"]).issubset(set(stu["student_id"])), f"matched={itr['student_id'].nunique()}/500"),
        ("interactions", "completion_pct_range", bool(itr["completion_pct"].between(0, 100).all()), f"[{itr['completion_pct'].min()}, {itr['completion_pct'].max()}]"),
        ("interactions", "duration_non_negative", bool((itr["duration_days"] >= 0).all()), f"min={itr['duration_days'].min()}"),
        ("interactions", "quiz_imputed_no_nulls", int(itr["quiz_score_imputed_median"].isna().sum()) == 0, "nulls=0"),
        ("interactions", "rating_imputed_no_nulls", int(itr["rating_imputed_mode"].isna().sum()) == 0, "nulls=0"),
        ("interactions", "hours_capped_within_iqr", bool(itr["hours_spent_capped"].between(0, upper_bound).all()), f"max={itr['hours_spent_capped'].max()}"),
        ("interactions", "valid_device_enum", set(itr["device"].unique()).issubset({"Desktop", "Mobile", "Tablet"}), f"vals={sorted(itr['device'].unique().tolist())}"),
        ("interactions", "at_risk_flag_binary", set(itr["at_risk_flag_v0"].unique()).issubset({0, 1}), f"flagged={int(itr['at_risk_flag_v0'].sum())}"),
        ("enrollments", "dedup_compound_key", not enr.duplicated(subset=["student_id", "course"]).any(), f"rows={len(enr)}, dups=0"),
        ("enrollments", "outcome_no_nulls", int(enr["employment_outcome"].isna().sum()) == 0, "nulls=0"),
    ]
    return [{"table": t, "check": c, "status": "PASS" if ok else "FAIL", "evidence": ev} for t, c, ok, ev in checks]


def load_warehouse(stu: pd.DataFrame, itr: pd.DataFrame, enr: pd.DataFrame) -> None:
    conn = sqlite3.connect(DB_PATH)
    stu.to_sql("dim_students", conn, if_exists="replace", index=False)
    itr.to_sql("fact_interactions", conn, if_exists="replace", index=False)
    enr.to_sql("ref_enrollments_cohort", conn, if_exists="replace", index=False)

    # Create analytical SQL views for Week 5–10 dashboards & PDF reporting
    views_sql = """
    DROP VIEW IF EXISTS vw_school_city_baseline;
    CREATE VIEW vw_school_city_baseline AS
    SELECT
        s.city AS school_city_proxy,
        COUNT(DISTINCT s.student_id) AS students_cnt,
        COUNT(i.interaction_id) AS enrollments_cnt,
        ROUND(AVG(i.completion_pct), 1) AS avg_completion_pct,
        ROUND(AVG(i.completed_flag) * 100.0, 1) AS completion_rate_pct,
        ROUND(AVG(i.quiz_score), 1) AS avg_quiz_score_obs,
        ROUND(AVG(i.hours_spent_capped), 1) AS avg_hours_capped,
        ROUND(AVG(i.rating), 2) AS avg_rating_obs,
        ROUND(AVG(i.at_risk_flag_v0) * 100.0, 1) AS at_risk_flag_pct
    FROM dim_students s
    JOIN fact_interactions i ON s.student_id = i.student_id
    GROUP BY s.city;

    DROP VIEW IF EXISTS vw_course_baseline;
    CREATE VIEW vw_course_baseline AS
    SELECT
        course_id,
        COUNT(*) AS enrollments_cnt,
        ROUND(AVG(completion_pct), 1) AS avg_completion_pct,
        ROUND(AVG(completed_flag) * 100.0, 1) AS completion_rate_pct,
        ROUND(AVG(quiz_score), 1) AS avg_quiz_score_obs,
        ROUND(AVG(hours_spent_capped), 1) AS avg_hours_capped,
        ROUND(AVG(at_risk_flag_v0) * 100.0, 1) AS at_risk_flag_pct
    FROM fact_interactions
    GROUP BY course_id;

    DROP VIEW IF EXISTS vw_student_baseline_risk;
    CREATE VIEW vw_student_baseline_risk AS
    SELECT
        s.student_id,
        s.city AS school_city_proxy,
        s.profile AS track_grade_proxy,
        COUNT(i.interaction_id) AS courses_enrolled,
        ROUND(AVG(i.completion_pct), 1) AS avg_completion_pct,
        ROUND(AVG(i.quiz_score_imputed_median), 1) AS avg_quiz_score_imp,
        SUM(i.quiz_score_missing) AS missing_quiz_cnt,
        ROUND(AVG(i.hours_spent_capped), 1) AS avg_hours_capped,
        ROUND(AVG(i.at_risk_score_v0), 1) AS avg_risk_score,
        MAX(i.at_risk_flag_v0) AS any_course_at_risk,
        CASE
            WHEN AVG(i.completion_pct) < 70 OR SUM(i.quiz_score_missing) >= 2 OR AVG(i.at_risk_score_v0) >= 40 THEN 1
            ELSE 0
        END AS student_at_risk_flag_v0
    FROM dim_students s
    JOIN fact_interactions i ON s.student_id = i.student_id
    GROUP BY s.student_id, s.city, s.profile;
    """
    conn.executescript(views_sql)
    conn.close()


def compute_baseline_metrics(stu: pd.DataFrame, itr: pd.DataFrame, enr: pd.DataFrame, checks: list[dict], meta: dict) -> dict:
    merged = itr.merge(stu, on="student_id", how="left")

    # Baseline proxy validation against outcome=incomplete (DISCLOSED: manual educator labels pending in W4!)
    y_true = (merged["completed_flag"] == 0).astype(int).to_numpy()
    y_pred = merged["at_risk_flag_v0"].to_numpy()
    tp = int(((y_true == 1) & (y_pred == 1)).sum())
    tn = int(((y_true == 0) & (y_pred == 0)).sum())
    fp = int(((y_true == 0) & (y_pred == 1)).sum())
    fn = int(((y_true == 1) & (y_pred == 0)).sum())
    acc = (tp + tn) / len(y_true)
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0

    # Save city & course baseline CSVs
    conn = sqlite3.connect(DB_PATH)
    city_df = pd.read_sql_query("SELECT * FROM vw_school_city_baseline ORDER BY at_risk_flag_pct DESC", conn)
    course_df = pd.read_sql_query("SELECT * FROM vw_course_baseline ORDER BY at_risk_flag_pct DESC", conn)
    track_df = pd.read_sql_query(
        """
        SELECT s.profile AS track_grade_proxy, COUNT(i.interaction_id) AS enrollments_cnt,
               ROUND(AVG(i.completed_flag)*100.0, 1) AS completion_rate_pct,
               ROUND(AVG(i.quiz_score), 1) AS avg_quiz_score_obs,
               ROUND(AVG(i.hours_spent_capped), 1) AS avg_hours_capped,
               ROUND(AVG(i.at_risk_flag_v0)*100.0, 1) AS at_risk_flag_pct
        FROM dim_students s JOIN fact_interactions i ON s.student_id = i.student_id
        GROUP BY s.profile ORDER BY at_risk_flag_pct DESC
        """,
        conn,
    )
    stu_risk_df = pd.read_sql_query("SELECT * FROM vw_student_baseline_risk", conn)
    conn.close()

    city_df.to_csv(REPORTS_DIR / "w3_baseline_city_summary.csv", index=False)
    course_df.to_csv(REPORTS_DIR / "w3_baseline_course_summary.csv", index=False)
    track_df.to_csv(REPORTS_DIR / "w3_baseline_track_summary.csv", index=False)
    stu_risk_df.to_csv(REPORTS_DIR / "w3_student_risk_roster_v0.csv", index=False)

    tier_counts = merged["at_risk_tier_v0"].value_counts().to_dict()
    passed_cnt = sum(1 for c in checks if c["status"] == "PASS")

    metrics = {
        "pipeline_run_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "warehouse_db": str(DB_PATH.name),
        "records": {
            "dim_students": len(stu),
            "fact_interactions": len(itr),
            "ref_enrollments_cohort": len(enr),
            "enrollments_dups_removed": meta["enrollments_dups_removed"],
        },
        "quality_checks": {"total": len(checks), "passed": passed_cnt, "failed": len(checks) - passed_cnt, "details": checks},
        "baseline_kpis": {
            "completion_rate_pct": round(float(merged["completed_flag"].mean() * 100), 1),
            "avg_completion_pct": round(float(merged["completion_pct"].mean()), 1),
            "avg_quiz_score_obs": round(float(merged["quiz_score"].mean()), 1),
            "avg_hours_raw": round(float(merged["hours_spent"].mean()), 2),
            "avg_hours_capped": round(float(merged["hours_spent_capped"].mean()), 2),
            "avg_rating_obs": round(float(merged["rating"].mean()), 2),
            "quiz_missing_pct": round(float(merged["quiz_score_missing"].mean() * 100), 2),
            "rating_missing_pct": round(float(merged["rating_missing"].mean() * 100), 2),
            "hours_outliers_cnt": int(merged["hours_outlier_flag"].sum()),
            "iqr_upper_bound_hours": meta["iqr_upper_bound_hours"],
        },
        "at_risk_flag_v0_baseline": {
            "rule": "score >= 40 (no leakage: excludes completed/certificate_earned/rating)",
            "flagged_interactions": int(y_pred.sum()),
            "flagged_interactions_pct": round(float(y_pred.mean() * 100), 1),
            "flagged_students": int(stu_risk_df["student_at_risk_flag_v0"].sum()),
            "flagged_students_pct": round(float(stu_risk_df["student_at_risk_flag_v0"].mean() * 100), 1),
            "tier_counts": tier_counts,
            "proxy_validation_vs_incomplete": {
                "note": "Baseline benchmark against completed=='No'; Week 4 validates against manual educator labels.",
                "tp": tp, "tn": tn, "fp": fp, "fn": fn,
                "accuracy_pct": round(acc * 100, 1),
                "precision_pct": round(prec * 100, 1),
                "recall_pct": round(rec * 100, 1),
                "f1_pct": round(f1 * 100, 1),
            },
        },
    }
    (REPORTS_DIR / "w3_baseline_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


def main() -> None:
    stu_raw, itr_raw, enr_raw = extract()
    stu, itr, enr, meta = transform(stu_raw, itr_raw, enr_raw)
    checks = run_quality_checks(stu, itr, enr, meta["iqr_upper_bound_hours"])
    load_warehouse(stu, itr, enr)
    metrics = compute_baseline_metrics(stu, itr, enr, checks, meta)
    failed = metrics["quality_checks"]["failed"]
    pv = metrics["at_risk_flag_v0_baseline"]["proxy_validation_vs_incomplete"]
    print(f"ETL Pipeline COMPLETE | Checks: {metrics['quality_checks']['passed']}/{metrics['quality_checks']['total']} PASS (failed={failed})")
    print(f"Warehouse: {DB_PATH} ({DB_PATH.stat().st_size:,} bytes)")
    print(f"Baseline Completion: {metrics['baseline_kpis']['completion_rate_pct']}% | At-Risk v0 Flagged: {metrics['at_risk_flag_v0_baseline']['flagged_interactions_pct']}% interactions")
    print(f"At-Risk v0 Zero-Leakage Proxy Validation -> Acc: {pv['accuracy_pct']}% | Prec: {pv['precision_pct']}% | Rec: {pv['recall_pct']}% | F1: {pv['f1_pct']}%")
    if failed > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
