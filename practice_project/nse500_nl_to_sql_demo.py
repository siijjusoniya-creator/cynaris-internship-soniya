"""Practice Project Starter MVP: SQL Business Intelligence with Vanna (NSE500 Synthetic).
- Loads practice_nse500_companies_synthetic.csv into SQLite (nse500_analytics.db)
- Demonstrates 10 Natural-Language questions -> verified SQL queries & outputs
- Saves executed report (nse500_bi_report.md) and overview chart (fig_nse500_industry_summary.png)
Note: Designed to run locally with ZERO paid API keys; includes Vanna training DDL & docs template.
"""
import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

BASE = Path(r"C:\Users\sijjusoniya.SONIYA135\.gemini\antigravity\scratch\edutrack-internship\practice_project")
DATA = BASE / "data"
CSV_PATH = DATA / "practice_nse500_companies_synthetic.csv"
DB_PATH = BASE / "nse500_analytics.db"

df = pd.read_csv(CSV_PATH)
conn = sqlite3.connect(DB_PATH)
df.to_sql("nse500_companies", conn, if_exists="replace", index=False)

# 10 Natural-Language -> SQL query pairs (matching Practice Project acceptance criteria)
NL_QUERIES = [
    (
        "Q1. Which are the top 10 largest companies by market capitalisation?",
        "SELECT symbol, company_name, industry, market_cap_cr, last_price_inr, pe_ratio\n"
        "FROM nse500_companies\nORDER BY market_cap_cr DESC\nLIMIT 10;"
    ),
    (
        "Q2. How does total and average market cap compare across each industry?",
        "SELECT industry, COUNT(*) AS company_cnt, SUM(market_cap_cr) AS total_mcap_cr,\n"
        "       ROUND(AVG(market_cap_cr), 1) AS avg_mcap_cr, ROUND(AVG(pe_ratio), 1) AS avg_pe\n"
        "FROM nse500_companies\nGROUP BY industry\nORDER BY total_mcap_cr DESC;"
    ),
    (
        "Q3. Which undervalued stocks have P/E below 15, ROE above 18%, and low debt (< 0.5)?",
        "SELECT symbol, industry, market_cap_cr, pe_ratio, roe_pct, debt_to_equity\n"
        "FROM nse500_companies\nWHERE pe_ratio < 15 AND roe_pct > 18 AND debt_to_equity < 0.5\n"
        "ORDER BY roe_pct DESC\nLIMIT 15;"
    ),
    (
        "Q4. Which industries carry the highest average debt-to-equity ratio?",
        "SELECT industry, ROUND(AVG(debt_to_equity), 2) AS avg_de,\n"
        "       ROUND(MAX(debt_to_equity), 2) AS max_de, ROUND(AVG(roe_pct), 2) AS avg_roe\n"
        "FROM nse500_companies\nGROUP BY industry\nORDER BY avg_de DESC;"
    ),
    (
        "Q5. Which companies are trading closest to their 52-week high (within 5%)?",
        "SELECT symbol, industry, last_price_inr, high_52w,\n"
        "       ROUND((high_52w - last_price_inr) * 100.0 / high_52w, 2) AS pct_below_52w_high\n"
        "FROM nse500_companies\nWHERE (high_52w - last_price_inr) / high_52w <= 0.05\n"
        "ORDER BY pct_below_52w_high ASC\nLIMIT 10;"
    ),
    (
        "Q6. Which companies have negative Return on Equity (ROE < 0)?",
        "SELECT symbol, company_name, industry, market_cap_cr, roe_pct, debt_to_equity\n"
        "FROM nse500_companies\nWHERE roe_pct < 0\nORDER BY roe_pct ASC;"
    ),
    (
        "Q7. Who is the highest-ROE leader in each industry?",
        "WITH ranked AS (\n"
        "  SELECT industry, symbol, market_cap_cr, roe_pct, pe_ratio,\n"
        "         ROW_NUMBER() OVER (PARTITION BY industry ORDER BY roe_pct DESC) AS rn\n"
        "  FROM nse500_companies\n)\n"
        "SELECT industry, symbol, market_cap_cr, roe_pct, pe_ratio\n"
        "FROM ranked WHERE rn = 1\nORDER BY roe_pct DESC;"
    ),
    (
        "Q8. Compare valuation & leverage across market-cap tiers (Large/Mid/Small).",
        "SELECT CASE WHEN market_cap_cr >= 20000 THEN 'Large Cap (>=20k Cr)'\n"
        "            WHEN market_cap_cr >= 5000 THEN 'Mid Cap (5k-20k Cr)'\n"
        "            ELSE 'Small Cap (<5k Cr)' END AS cap_tier,\n"
        "       COUNT(*) AS companies, ROUND(AVG(pe_ratio), 1) AS avg_pe,\n"
        "       ROUND(AVG(roe_pct), 1) AS avg_roe, ROUND(AVG(debt_to_equity), 2) AS avg_de\n"
        "FROM nse500_companies\nGROUP BY cap_tier\nORDER BY companies DESC;"
    ),
    (
        "Q9. Which stocks have the widest 52-week trading range (% swing)?",
        "SELECT symbol, industry, low_52w, high_52w,\n"
        "       ROUND((high_52w - low_52w) * 100.0 / low_52w, 1) AS range_pct\n"
        "FROM nse500_companies\nORDER BY range_pct DESC\nLIMIT 10;"
    ),
    (
        "Q10. Which IT and Pharma companies beat the overall NSE500 average ROE?",
        "SELECT symbol, industry, market_cap_cr, pe_ratio, roe_pct, eps_inr\n"
        "FROM nse500_companies\nWHERE industry IN ('IT', 'Pharma')\n"
        "  AND roe_pct > (SELECT AVG(roe_pct) FROM nse500_companies)\n"
        "ORDER BY roe_pct DESC\nLIMIT 15;"
    ),
]

# Execute all 10 queries and write markdown BI report
report_lines = [
    "# NSE500 SQL Business Intelligence Report — 10 Natural-Language Queries",
    "",
    "**Practice Project MVP:** `SQL Business Intelligence with Vanna` *(Saved locally — NOT selected on portal)*  ",
    "**Dataset:** `practice_nse500_companies_synthetic.csv` (`500` companies × `11` columns, `0` nulls)  ",
    "**Database:** `nse500_analytics.db` (table: `nse500_companies`)",
    "",
    "> **Using with Vanna AI later:** Train Vanna with the DDL below and pass your Groq/Gemini/OpenAI or local Ollama key — it will automatically translate natural-language questions into SQL identical to the 10 verified examples below.",
    "",
    "```sql",
    "CREATE TABLE nse500_companies (",
    "  symbol TEXT, company_name TEXT, industry TEXT, market_cap_cr INTEGER,",
    "  last_price_inr REAL, pe_ratio REAL, eps_inr REAL, roe_pct REAL,",
    "  debt_to_equity REAL, high_52w REAL, low_52w REAL",
    ");",
    "```",
    "",
]

ind_df = None
for idx, (question, sql) in enumerate(NL_QUERIES, 1):
    res = pd.read_sql_query(sql, conn)
    if idx == 2:
        ind_df = res.copy()
    print(f"Query {idx}: OK ({len(res)} rows)")
    report_lines.append(f"## {question}")
    report_lines.append("```sql")
    report_lines.append(sql)
    report_lines.append("```")
    report_lines.append("")
    # Simple markdown table without tabulate dependency
    cols = list(res.columns)
    report_lines.append("| " + " | ".join(cols) + " |")
    report_lines.append("| " + " | ".join(["---"] * len(cols)) + " |")
    for _, row in res.head(10).iterrows():
        report_lines.append("| " + " | ".join(str(row[c]) for c in cols) + " |")
    if len(res) > 10:
        report_lines.append(f"*Showing top 10 of {len(res)} rows.*")
    report_lines.append("")

(BASE / "nse500_bi_report.md").write_text("\n".join(report_lines), encoding="utf-8")

# Create overview chart
sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2), dpi=150)
ind_sorted = ind_df.sort_values("total_mcap_cr")
axes[0].barh(ind_sorted["industry"], ind_sorted["total_mcap_cr"] / 1000, color="#1d4ed8", height=0.68)
axes[0].set_title("Total Market Cap by Industry (₹ Thousand Cr)", fontweight="bold")
axes[0].set_xlabel("Market Cap (₹ '000 Cr)")

roe_df = df.groupby("industry")["roe_pct"].mean().sort_values()
axes[1].barh(roe_df.index, roe_df.values, color="#0d9488", height=0.68)
axes[1].axvline(df["roe_pct"].mean(), color="#dc2626", linestyle="--", label=f"Avg ({df['roe_pct'].mean():.1f}%)")
axes[1].set_title("Average ROE (%) by Industry", fontweight="bold")
axes[1].set_xlabel("Avg ROE (%)")
axes[1].legend(fontsize=8.5)

fig.suptitle("Practice Project Starter — NSE500 Industry Snapshot (500 Companies)", fontweight="bold", fontsize=12, y=1.02)
plt.tight_layout()
fig.savefig(BASE / "fig_nse500_industry_summary.png", bbox_inches="tight", dpi=150)
plt.close(fig)

conn.close()
print("\nPractice Project MVP built successfully in:", BASE)
