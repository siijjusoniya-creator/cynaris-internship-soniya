"""Build a local SQLite DB from EduTrack CSVs and verify Week 1 SQL practice queries."""
import sqlite3
from pathlib import Path
import pandas as pd

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship")
DATA = BASE / "data"
SQL_DIR = BASE / "sql"
SQL_DIR.mkdir(parents=True, exist_ok=True)

db_path = DATA / "edutrack.db"
conn = sqlite3.connect(db_path)

students = pd.read_csv(DATA / "edutrack_students.csv")
interactions = pd.read_csv(DATA / "edutrack_interactions.csv")
enrollments = pd.read_csv(DATA / "enrollments_cleaned.csv")

students.to_sql("students", conn, if_exists="replace", index=False)
interactions.to_sql("interactions", conn, if_exists="replace", index=False)
enrollments.to_sql("enrollments_cohort", conn, if_exists="replace", index=False)

sql_script = """-- =============================================================================
-- Week 1 SQL Reference & Practice — EduTrack Schools Network (SQLite / ANSI SQL)
-- Intern: Soniya S · Data Analyst Intern (Cynaris Solutions)
-- Topics: Day 1 (SELECT/WHERE), Day 2 (JOINs), Day 3 (GROUP BY/HAVING), Day 4 (Subqueries & CTEs)
-- Database: data/edutrack.db (tables: students, interactions, enrollments_cohort)
-- =============================================================================

-- [Day 1] SELECT, FROM, WHERE: High-completion or high-scoring interactions
SELECT
    interaction_id,
    student_id,
    course_id,
    completion_pct,
    hours_spent,
    quiz_score,
    device
FROM interactions
WHERE completed = 'Yes'
  AND quiz_score >= 90
ORDER BY quiz_score DESC, hours_spent ASC
LIMIT 10;

-- [Day 1] Filter students in priority cities on Data Analyst / Analytics tracks
SELECT student_id, name, city, profile, joined_date
FROM students
WHERE city IN ('Bengaluru', 'Pune', 'Delhi')
  AND profile LIKE '%Analyt%'
ORDER BY city, joined_date
LIMIT 10;

-- [Day 2] INNER JOIN: Combine students and interactions for student progress view
SELECT
    s.student_id,
    s.city,
    s.profile,
    i.course_id,
    i.completion_pct,
    i.quiz_score,
    i.hours_spent,
    i.completed
FROM students s
INNER JOIN interactions i
    ON s.student_id = i.student_id
WHERE i.completed = 'No'
ORDER BY i.completion_pct ASC
LIMIT 10;

-- [Day 2] LEFT JOIN check: Verify all 500 students have interaction records
SELECT
    COUNT(DISTINCT s.student_id) AS total_students,
    COUNT(DISTINCT i.student_id) AS matched_students,
    SUM(CASE WHEN i.interaction_id IS NULL THEN 1 ELSE 0 END) AS unmatched_students
FROM students s
LEFT JOIN interactions i
    ON s.student_id = i.student_id;

-- [Day 3] GROUP BY & HAVING: Identify high-friction courses (completion rate < 50%)
SELECT
    course_id,
    COUNT(*) AS total_enrollments,
    ROUND(AVG(completion_pct), 1) AS avg_completion_pct,
    ROUND(AVG(CASE WHEN completed = 'Yes' THEN 100.0 ELSE 0.0 END), 1) AS completion_rate_pct,
    ROUND(AVG(hours_spent), 1) AS avg_hours_spent,
    ROUND(AVG(quiz_score), 1) AS avg_quiz_score
FROM interactions
GROUP BY course_id
HAVING AVG(CASE WHEN completed = 'Yes' THEN 100.0 ELSE 0.0 END) < 50.0
ORDER BY completion_rate_pct ASC;

-- [Day 3] City comparison summary (multi-table join + GROUP BY)
SELECT
    s.city,
    COUNT(DISTINCT s.student_id) AS students_cnt,
    COUNT(i.interaction_id) AS enrollments_cnt,
    ROUND(AVG(CASE WHEN i.completed = 'Yes' THEN 100.0 ELSE 0.0 END), 1) AS completion_rate_pct,
    ROUND(AVG(i.quiz_score), 1) AS avg_quiz_score,
    ROUND(AVG(i.rating), 2) AS avg_rating
FROM students s
INNER JOIN interactions i
    ON s.student_id = i.student_id
GROUP BY s.city
ORDER BY completion_rate_pct DESC;

-- [Day 4] Subquery: Courses with completion rate above the network average
SELECT
    course_id,
    ROUND(AVG(CASE WHEN completed = 'Yes' THEN 100.0 ELSE 0.0 END), 1) AS course_comp_rate
FROM interactions
GROUP BY course_id
HAVING AVG(CASE WHEN completed = 'Yes' THEN 100.0 ELSE 0.0 END) > (
    SELECT AVG(CASE WHEN completed = 'Yes' THEN 100.0 ELSE 0.0 END)
    FROM interactions
)
ORDER BY course_comp_rate DESC;

-- [Day 4] CTE: Early at-risk student candidates (low completion, low quiz, or missing quiz)
WITH student_metrics AS (
    SELECT
        s.student_id,
        s.city,
        s.profile,
        COUNT(i.interaction_id) AS courses_taken,
        ROUND(AVG(i.completion_pct), 1) AS avg_completion_pct,
        ROUND(AVG(COALESCE(i.quiz_score, 0)), 1) AS avg_quiz_incl_missing,
        SUM(CASE WHEN i.quiz_score IS NULL THEN 1 ELSE 0 END) AS missing_quiz_cnt
    FROM students s
    INNER JOIN interactions i
        ON s.student_id = i.student_id
    GROUP BY s.student_id, s.city, s.profile
)
SELECT
    student_id,
    city,
    profile,
    courses_taken,
    avg_completion_pct,
    avg_quiz_incl_missing,
    missing_quiz_cnt
FROM student_metrics
WHERE avg_completion_pct < 60
   OR missing_quiz_cnt >= 2
ORDER BY avg_completion_pct ASC, missing_quiz_cnt DESC
LIMIT 15;
"""

sql_path = SQL_DIR / "week1_edutrack_sql_practice.sql"
sql_path.write_text(sql_script, encoding="utf-8")

# Execute every statement in the script to verify 0 SQL errors
statements = [s.strip() for s in sql_script.split(";") if s.strip() and not all(line.strip().startswith("--") or not line.strip() for line in s.splitlines())]
for idx, stmt in enumerate(statements, 1):
    df = pd.read_sql_query(stmt, conn)
    print(f"Query {idx}: OK ({len(df)} rows x {df.shape[1]} cols)")

conn.close()
print(f"\nCreated SQLite DB: {db_path} ({db_path.stat().st_size:,} bytes)")
print(f"Created SQL script: {sql_path} ({sql_path.stat().st_size:,} bytes)")
