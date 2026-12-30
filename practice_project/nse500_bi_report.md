# NSE500 SQL Business Intelligence Report — 10 Natural-Language Queries

**Practice Project MVP:** `SQL Business Intelligence with Vanna` *(Saved locally — NOT selected on portal)*  
**Dataset:** `practice_nse500_companies_synthetic.csv` (`500` companies × `11` columns, `0` nulls)  
**Database:** `nse500_analytics.db` (table: `nse500_companies`)

> **Using with Vanna AI later:** Train Vanna with the DDL below and pass your Groq/Gemini/OpenAI or local Ollama key — it will automatically translate natural-language questions into SQL identical to the 10 verified examples below.

```sql
CREATE TABLE nse500_companies (
  symbol TEXT, company_name TEXT, industry TEXT, market_cap_cr INTEGER,
  last_price_inr REAL, pe_ratio REAL, eps_inr REAL, roe_pct REAL,
  debt_to_equity REAL, high_52w REAL, low_52w REAL
);
```

## Q1. Which are the top 10 largest companies by market capitalisation?
```sql
SELECT symbol, company_name, industry, market_cap_cr, last_price_inr, pe_ratio
FROM nse500_companies
ORDER BY market_cap_cr DESC
LIMIT 10;
```

| symbol | company_name | industry | market_cap_cr | last_price_inr | pe_ratio |
| --- | --- | --- | --- | --- | --- |
| SYN467 | Synthetic Company 467 | Telecom | 619043 | 160.83 | 21.7 |
| SYN475 | Synthetic Company 475 | Telecom | 185169 | 623.26 | 15.8 |
| SYN246 | Synthetic Company 246 | Pharma | 166639 | 1397.44 | 27.3 |
| SYN194 | Synthetic Company 194 | Pharma | 112759 | 1029.07 | 25.6 |
| SYN465 | Synthetic Company 465 | Telecom | 98749 | 82.99 | 23.2 |
| SYN451 | Synthetic Company 451 | Metals | 98690 | 291.84 | 13.2 |
| SYN297 | Synthetic Company 297 | Telecom | 75130 | 686.36 | 26.4 |
| SYN087 | Synthetic Company 87 | Metals | 74658 | 412.98 | 4.8 |
| SYN037 | Synthetic Company 37 | Telecom | 66875 | 799.95 | 22.8 |
| SYN031 | Synthetic Company 31 | Banking | 66107 | 540.98 | 12.6 |

## Q2. How does total and average market cap compare across each industry?
```sql
SELECT industry, COUNT(*) AS company_cnt, SUM(market_cap_cr) AS total_mcap_cr,
       ROUND(AVG(market_cap_cr), 1) AS avg_mcap_cr, ROUND(AVG(pe_ratio), 1) AS avg_pe
FROM nse500_companies
GROUP BY industry
ORDER BY total_mcap_cr DESC;
```

| industry | company_cnt | total_mcap_cr | avg_mcap_cr | avg_pe |
| --- | --- | --- | --- | --- |
| Telecom | 58 | 1674403 | 28869.0 | 23.7 |
| Metals | 57 | 890092 | 15615.6 | 10.9 |
| Banking | 48 | 873900 | 18206.3 | 16.9 |
| Pharma | 45 | 786569 | 17479.3 | 25.1 |
| IT | 50 | 700626 | 14012.5 | 27.4 |
| Energy | 53 | 644796 | 12166.0 | 24.8 |
| Cement | 47 | 621831 | 13230.4 | 24.4 |
| FMCG | 61 | 619536 | 10156.3 | 45.1 |
| Auto | 43 | 562336 | 13077.6 | 22.3 |
| Chemicals | 38 | 315736 | 8308.8 | 23.6 |

## Q3. Which undervalued stocks have P/E below 15, ROE above 18%, and low debt (< 0.5)?
```sql
SELECT symbol, industry, market_cap_cr, pe_ratio, roe_pct, debt_to_equity
FROM nse500_companies
WHERE pe_ratio < 15 AND roe_pct > 18 AND debt_to_equity < 0.5
ORDER BY roe_pct DESC
LIMIT 15;
```

| symbol | industry | market_cap_cr | pe_ratio | roe_pct | debt_to_equity |
| --- | --- | --- | --- | --- | --- |
| SYN048 | Metals | 22457 | 9.3 | 28.2 | 0.3 |
| SYN346 | Chemicals | 7406 | 14.1 | 23.8 | 0.39 |
| SYN344 | Metals | 5690 | 4.5 | 23.1 | 0.27 |
| SYN032 | Metals | 5144 | 7.3 | 22.0 | 0.47 |
| SYN277 | Metals | 13803 | 14.1 | 22.0 | 0.29 |
| SYN449 | Metals | 779 | 13.6 | 20.1 | 0.26 |
| SYN015 | Banking | 10258 | 10.9 | 20.0 | 0.39 |
| SYN016 | Banking | 2448 | 10.2 | 19.2 | 0.18 |

## Q4. Which industries carry the highest average debt-to-equity ratio?
```sql
SELECT industry, ROUND(AVG(debt_to_equity), 2) AS avg_de,
       ROUND(MAX(debt_to_equity), 2) AS max_de, ROUND(AVG(roe_pct), 2) AS avg_roe
FROM nse500_companies
GROUP BY industry
ORDER BY avg_de DESC;
```

| industry | avg_de | max_de | avg_roe |
| --- | --- | --- | --- |
| Auto | 0.7 | 1.97 | 15.89 |
| Telecom | 0.69 | 1.54 | 16.08 |
| Cement | 0.69 | 2.39 | 14.61 |
| Metals | 0.68 | 1.77 | 14.87 |
| FMCG | 0.67 | 1.75 | 15.24 |
| IT | 0.65 | 1.5 | 15.38 |
| Pharma | 0.61 | 1.31 | 14.5 |
| Banking | 0.6 | 1.54 | 14.93 |
| Energy | 0.58 | 1.55 | 15.77 |
| Chemicals | 0.56 | 1.11 | 14.21 |

## Q5. Which companies are trading closest to their 52-week high (within 5%)?
```sql
SELECT symbol, industry, last_price_inr, high_52w,
       ROUND((high_52w - last_price_inr) * 100.0 / high_52w, 2) AS pct_below_52w_high
FROM nse500_companies
WHERE (high_52w - last_price_inr) / high_52w <= 0.05
ORDER BY pct_below_52w_high ASC
LIMIT 10;
```

| symbol | industry | last_price_inr | high_52w | pct_below_52w_high |
| --- | --- | --- | --- | --- |
| SYN136 | Telecom | 107.76 | 110.11 | 2.13 |
| SYN400 | Metals | 360.6 | 369.15 | 2.32 |
| SYN016 | Banking | 532.82 | 545.61 | 2.34 |
| SYN455 | IT | 1778.13 | 1821.22 | 2.37 |
| SYN236 | Pharma | 316.04 | 324.08 | 2.48 |
| SYN291 | Banking | 343.67 | 353.05 | 2.66 |
| SYN474 | IT | 787.6 | 809.47 | 2.7 |
| SYN266 | Pharma | 1129.99 | 1166.81 | 3.16 |
| SYN401 | Chemicals | 470.46 | 485.91 | 3.18 |
| SYN039 | Metals | 353.38 | 365.24 | 3.25 |

## Q6. Which companies have negative Return on Equity (ROE < 0)?
```sql
SELECT symbol, company_name, industry, market_cap_cr, roe_pct, debt_to_equity
FROM nse500_companies
WHERE roe_pct < 0
ORDER BY roe_pct ASC;
```

| symbol | company_name | industry | market_cap_cr | roe_pct | debt_to_equity |
| --- | --- | --- | --- | --- | --- |
| SYN138 | Synthetic Company 138 | Cement | 20994 | -6.0 | 1.13 |
| SYN359 | Synthetic Company 359 | Chemicals | 1410 | -3.1 | 0.25 |
| SYN165 | Synthetic Company 165 | Energy | 24615 | -2.9 | 1.29 |
| SYN324 | Synthetic Company 324 | Telecom | 5823 | -2.7 | 0.78 |
| SYN116 | Synthetic Company 116 | Auto | 2663 | -1.6 | 0.1 |

## Q7. Who is the highest-ROE leader in each industry?
```sql
WITH ranked AS (
  SELECT industry, symbol, market_cap_cr, roe_pct, pe_ratio,
         ROW_NUMBER() OVER (PARTITION BY industry ORDER BY roe_pct DESC) AS rn
  FROM nse500_companies
)
SELECT industry, symbol, market_cap_cr, roe_pct, pe_ratio
FROM ranked WHERE rn = 1
ORDER BY roe_pct DESC;
```

| industry | symbol | market_cap_cr | roe_pct | pe_ratio |
| --- | --- | --- | --- | --- |
| Banking | SYN291 | 7881 | 35.5 | 14.1 |
| Cement | SYN371 | 7723 | 33.3 | 20.5 |
| Telecom | SYN081 | 35009 | 32.4 | 29.5 |
| Auto | SYN334 | 8122 | 32.3 | 31.6 |
| IT | SYN094 | 3612 | 30.1 | 34.2 |
| FMCG | SYN318 | 11025 | 28.8 | 36.8 |
| Pharma | SYN096 | 3092 | 28.7 | 31.3 |
| Metals | SYN048 | 22457 | 28.2 | 9.3 |
| Chemicals | SYN124 | 6453 | 27.9 | 30.1 |
| Energy | SYN182 | 1827 | 27.3 | 26.2 |

## Q8. Compare valuation & leverage across market-cap tiers (Large/Mid/Small).
```sql
SELECT CASE WHEN market_cap_cr >= 20000 THEN 'Large Cap (>=20k Cr)'
            WHEN market_cap_cr >= 5000 THEN 'Mid Cap (5k-20k Cr)'
            ELSE 'Small Cap (<5k Cr)' END AS cap_tier,
       COUNT(*) AS companies, ROUND(AVG(pe_ratio), 1) AS avg_pe,
       ROUND(AVG(roe_pct), 1) AS avg_roe, ROUND(AVG(debt_to_equity), 2) AS avg_de
FROM nse500_companies
GROUP BY cap_tier
ORDER BY companies DESC;
```

| cap_tier | companies | avg_pe | avg_roe | avg_de |
| --- | --- | --- | --- | --- |
| Mid Cap (5k-20k Cr) | 213 | 25.5 | 15.2 | 0.64 |
| Small Cap (<5k Cr) | 175 | 24.4 | 15.4 | 0.66 |
| Large Cap (>=20k Cr) | 112 | 23.7 | 14.8 | 0.62 |

## Q9. Which stocks have the widest 52-week trading range (% swing)?
```sql
SELECT symbol, industry, low_52w, high_52w,
       ROUND((high_52w - low_52w) * 100.0 / low_52w, 1) AS range_pct
FROM nse500_companies
ORDER BY range_pct DESC
LIMIT 10;
```

| symbol | industry | low_52w | high_52w | range_pct |
| --- | --- | --- | --- | --- |
| SYN161 | Chemicals | 216.03 | 538.69 | 149.4 |
| SYN105 | Auto | 171.47 | 424.88 | 147.8 |
| SYN254 | Energy | 671.86 | 1662.13 | 147.4 |
| SYN323 | Banking | 470.79 | 1160.21 | 146.4 |
| SYN271 | IT | 268.37 | 654.55 | 143.9 |
| SYN146 | IT | 179.72 | 438.18 | 143.8 |
| SYN084 | Energy | 291.24 | 703.54 | 141.6 |
| SYN130 | FMCG | 289.49 | 688.41 | 137.8 |
| SYN028 | FMCG | 648.07 | 1530.47 | 136.2 |
| SYN396 | FMCG | 631.75 | 1481.53 | 134.5 |

## Q10. Which IT and Pharma companies beat the overall NSE500 average ROE?
```sql
SELECT symbol, industry, market_cap_cr, pe_ratio, roe_pct, eps_inr
FROM nse500_companies
WHERE industry IN ('IT', 'Pharma')
  AND roe_pct > (SELECT AVG(roe_pct) FROM nse500_companies)
ORDER BY roe_pct DESC
LIMIT 15;
```

| symbol | industry | market_cap_cr | pe_ratio | roe_pct | eps_inr |
| --- | --- | --- | --- | --- | --- |
| SYN094 | IT | 3612 | 34.2 | 30.1 | 39.05 |
| SYN096 | Pharma | 3092 | 31.3 | 28.7 | 6.71 |
| SYN294 | IT | 460 | 32.4 | 28.4 | 21.93 |
| SYN397 | IT | 43775 | 32.0 | 27.1 | 7.58 |
| SYN260 | IT | 539 | 27.0 | 26.3 | 19.59 |
| SYN363 | Pharma | 6382 | 24.8 | 26.3 | 44.79 |
| SYN125 | IT | 9518 | 27.5 | 23.6 | 71.34 |
| SYN036 | Pharma | 30372 | 30.6 | 23.5 | 6.09 |
| SYN228 | Pharma | 94 | 29.1 | 23.5 | 10.5 |
| SYN246 | Pharma | 166639 | 27.3 | 23.2 | 51.19 |
*Showing top 10 of 15 rows.*
