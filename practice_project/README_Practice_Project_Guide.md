# Practice Project Selection Guide & Local Starter (`NOT selected on portal`)

**Intern:** Soniya S · Data Analyst Intern (Cynaris Solutions)  
**Important:** Selection on `/candidate/project/select` is **permanent**, so **nothing was selected or posted on your portal**. Review the comparison below, then pick one manually when ready.

---

## Comparison of the 3 Practice Project Options

| Option | Core Tools | Fit for Data Analyst Track | API Key / Infra Needed | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **1. SQL Business Intelligence with Vanna** | Python, SQL/SQLite, Vanna AI (text-to-SQL), NSE500 CSV | **Best match** — builds directly on Week 1 SQL (`JOIN`, `GROUP BY`, CTEs) and BI dashboards | Optional LLM key (works with local Ollama or mock/rule-based SQL demo) | **⭐ Recommended** |
| **2. ML Pipeline with MLflow** | MLflow, DVC, FastAPI, scikit-learn | More ML Engineering focused than core Data Analyst | Local server + FastAPI deployment | Good stretch option |
| **3. AI Data Platform — CIA + PandasAI** | PandasAI, CIA, CSV automation | Strong analyst fit, overlaps with client project | Requires external LLM API key (Groq/Gemini) | Good #2 option |

---

## Recommended Choice: **SQL Business Intelligence with Vanna**
- Directly showcases **SQL + Python + BI + Natural-Language Querying** in your portfolio.
- Pairs cleanly with the provided **`practice_nse500_companies_synthetic.csv`** dataset.
- Local starter MVP saved in this folder (`practice_project/`):
  - `data/practice_nse500_companies_synthetic.csv` — downloaded practice dataset
  - `nse500_analytics.db` — SQLite database ready for querying
  - `nse500_nl_to_sql_demo.py` — working 10 natural-language-question → SQL query showcase (zero paid API key needed to run & demo!)
  - `nse500_bi_report.md` — executed outputs & executive takeaways from all 10 analytical queries
