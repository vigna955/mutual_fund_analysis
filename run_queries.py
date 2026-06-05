"""
run_queries.py  -  Day 2 Task 6
=================================
Runs all 10 analytical SQL queries against bluestock_mf.db
and prints formatted results to terminal + saves to reports/
"""

import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path("data/db/bluestock_mf.db")
REPORTS = Path("reports")
REPORTS.mkdir(exist_ok=True)

if not DB_PATH.exists():
    print("ERROR: bluestock_mf.db not found. Run db_load.py first.")
    exit(1)

conn = sqlite3.connect(DB_PATH)

QUERIES = {
    "Q1 - Top 5 Funds by AUM": """
        SELECT f.fund_house, f.scheme_name, f.category,
               p.aum_crore, p.expense_ratio_pct, p.morningstar_rating
        FROM fact_performance p
        JOIN dim_fund f ON p.amfi_code = f.amfi_code
        ORDER BY p.aum_crore DESC LIMIT 5
    """,

    "Q2 - Avg NAV per Month (2024)": """
        SELECT f.fund_house, d.month_name, ROUND(AVG(n.nav),2) AS avg_nav,
               COUNT(*) AS trading_days
        FROM fact_nav n
        JOIN dim_fund f ON n.amfi_code = f.amfi_code
        JOIN dim_date d ON n.nav_date  = d.date_id
        WHERE d.year = 2024
        GROUP BY f.fund_house, d.month
        ORDER BY f.fund_house, d.month LIMIT 20
    """,

    "Q3 - SIP Inflow YoY Growth": """
        SELECT SUBSTR(month,1,4) AS year,
               ROUND(SUM(sip_inflow_crore),2)  AS total_sip_crore,
               ROUND(AVG(sip_inflow_crore),2)  AS avg_monthly_crore,
               ROUND(AVG(yoy_growth_pct),2)    AS avg_yoy_growth_pct,
               MAX(sip_inflow_crore)            AS peak_monthly
        FROM fact_sip_industry
        GROUP BY year ORDER BY year
    """,

    "Q4 - SIP Transactions by State": """
        SELECT state, city_tier,
               COUNT(*)                         AS num_txns,
               ROUND(SUM(amount_inr)/1e7, 2)   AS total_cr,
               ROUND(AVG(amount_inr), 0)        AS avg_sip_amt,
               COUNT(DISTINCT investor_id)       AS unique_investors
        FROM fact_transactions
        WHERE transaction_type = 'SIP'
        GROUP BY state, city_tier
        ORDER BY total_cr DESC LIMIT 15
    """,

    "Q5 - Funds with Expense Ratio < 1%": """
        SELECT f.amfi_code, f.scheme_name, f.fund_house, f.plan,
               f.expense_ratio_pct, p.sharpe_ratio, p.return_3yr_pct
        FROM dim_fund f
        JOIN fact_performance p ON f.amfi_code = p.amfi_code
        WHERE f.expense_ratio_pct < 1.0
        ORDER BY f.expense_ratio_pct ASC
    """,

    "Q6 - Top 5 Funds by 3-Year Return": """
        SELECT f.scheme_name, f.fund_house, p.return_3yr_pct,
               p.benchmark_3yr_pct,
               ROUND(p.return_3yr_pct - p.benchmark_3yr_pct, 2) AS excess_return,
               p.sharpe_ratio, p.max_drawdown_pct
        FROM fact_performance p
        JOIN dim_fund f ON p.amfi_code = f.amfi_code
        ORDER BY p.return_3yr_pct DESC LIMIT 5
    """,

    "Q7 - AUM Growth by Fund House": """
        SELECT fund_house, date, aum_lakh_crore, aum_crore
        FROM fact_aum
        ORDER BY fund_house, date LIMIT 20
    """,

    "Q8 - Avg SIP Amount by Age Group": """
        SELECT age_group, gender,
               COUNT(*)                       AS num_txns,
               COUNT(DISTINCT investor_id)    AS unique_investors,
               ROUND(AVG(amount_inr), 0)      AS avg_sip_amt,
               ROUND(SUM(amount_inr)/1e7, 2)  AS total_cr
        FROM fact_transactions
        WHERE transaction_type = 'SIP'
        GROUP BY age_group, gender
        ORDER BY age_group, gender
    """,

    "Q9 - Funds Beating Benchmark (Alpha)": """
        SELECT f.scheme_name, f.fund_house, f.category,
               p.return_3yr_pct, p.benchmark_3yr_pct, p.alpha, p.beta,
               CASE
                   WHEN p.alpha > 2 THEN 'Strong Outperformer'
                   WHEN p.alpha > 0 THEN 'Mild Outperformer'
                   ELSE 'Underperformer'
               END AS label
        FROM fact_performance p
        JOIN dim_fund f ON p.amfi_code = f.amfi_code
        ORDER BY p.alpha DESC
    """,

    "Q10 - Top Sectors in Portfolio Holdings": """
        SELECT sector,
               COUNT(DISTINCT amfi_code)   AS funds_holding,
               COUNT(*)                    AS num_holdings,
               ROUND(AVG(weight_pct), 2)   AS avg_weight_pct,
               ROUND(SUM(weight_pct), 2)   AS total_weight_pct
        FROM fact_portfolio
        GROUP BY sector
        ORDER BY total_weight_pct DESC LIMIT 5
    """,
}

print("=" * 70)
print("DAY 2 - SQL QUERY RESULTS")
print("=" * 70)

report_lines = ["DAY 2 - SQL QUERY RESULTS\n" + "=" * 70 + "\n"]

for title, sql in QUERIES.items():
    print(f"\n{'─'*70}")
    print(f"  {title}")
    print(f"{'─'*70}")
    df = pd.read_sql_query(sql, conn)
    print(df.to_string(index=False))
    report_lines.append(f"\n{title}\n{'-'*60}")
    report_lines.append(df.to_string(index=False))

conn.close()

with open(REPORTS / "sql_query_results.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(report_lines))

print(f"\n\nResults saved to reports/sql_query_results.txt")
print("=" * 70)
print("run_queries.py complete")
print("=" * 70)
