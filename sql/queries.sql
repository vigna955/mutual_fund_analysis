-- ============================================================
-- queries.sql  -  Bluestock MF Capstone  -  Day 2
-- 10 Analytical SQL Queries
-- Run against: data/db/bluestock_mf.db
-- ============================================================


-- ============================================================
-- QUERY 1: Top 5 funds by AUM (from scheme_performance)
-- ============================================================
-- Business question: Which are the largest funds by assets managed?
SELECT
    f.fund_house,
    f.scheme_name,
    f.category,
    p.aum_crore,
    ROUND(p.aum_crore / 1000, 2)  AS aum_thousand_cr,
    p.expense_ratio_pct,
    p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;


-- ============================================================
-- QUERY 2: Average NAV per month for each fund house (2024)
-- ============================================================
-- Business question: How did average NAV move month by month in 2024?
SELECT
    f.fund_house,
    d.year,
    d.month,
    d.month_name,
    ROUND(AVG(n.nav), 2)  AS avg_nav,
    COUNT(*)              AS trading_days
FROM fact_nav n
JOIN dim_fund f ON n.amfi_code = f.amfi_code
JOIN dim_date d ON n.nav_date  = d.date_id
WHERE d.year = 2024
GROUP BY f.fund_house, d.year, d.month, d.month_name
ORDER BY f.fund_house, d.month;


-- ============================================================
-- QUERY 3: SIP inflow Year-on-Year growth
-- ============================================================
-- Business question: How fast are SIP inflows growing each year?
SELECT
    SUBSTR(month, 1, 4)           AS year,
    ROUND(SUM(sip_inflow_crore), 2) AS total_sip_inflow_crore,
    ROUND(AVG(sip_inflow_crore), 2) AS avg_monthly_sip_crore,
    ROUND(AVG(yoy_growth_pct), 2)   AS avg_yoy_growth_pct,
    MAX(sip_inflow_crore)           AS peak_monthly_inflow
FROM fact_sip_industry
GROUP BY year
ORDER BY year;


-- ============================================================
-- QUERY 4: Total transaction amount by state (SIP only)
-- ============================================================
-- Business question: Which states contribute most SIP investment?
SELECT
    state,
    city_tier,
    COUNT(*)                          AS num_transactions,
    ROUND(SUM(amount_inr) / 1e7, 2)  AS total_invested_cr,
    ROUND(AVG(amount_inr), 0)         AS avg_sip_amount,
    COUNT(DISTINCT investor_id)        AS unique_investors
FROM fact_transactions
WHERE transaction_type = 'SIP'
GROUP BY state, city_tier
ORDER BY total_invested_cr DESC;


-- ============================================================
-- QUERY 5: Funds with expense_ratio < 1% (value funds)
-- ============================================================
-- Business question: Which funds offer the best value (low cost)?
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.plan,
    f.expense_ratio_pct,
    p.sharpe_ratio,
    p.return_3yr_pct,
    p.aum_crore
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
WHERE f.expense_ratio_pct < 1.0
ORDER BY f.expense_ratio_pct ASC;


-- ============================================================
-- QUERY 6: Top 5 best performing funds by 3-year return
-- ============================================================
-- Business question: Who delivered the best 3-year CAGR?
SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    p.return_3yr_pct,
    p.benchmark_3yr_pct,
    ROUND(p.return_3yr_pct - p.benchmark_3yr_pct, 2) AS excess_return,
    p.sharpe_ratio,
    p.max_drawdown_pct
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.return_3yr_pct DESC
LIMIT 5;


-- ============================================================
-- QUERY 7: AUM growth by fund house over years
-- ============================================================
-- Business question: How has each AMC's AUM grown quarter by quarter?
SELECT
    fund_house,
    date,
    aum_lakh_crore,
    aum_crore,
    LAG(aum_crore) OVER (PARTITION BY fund_house ORDER BY date)  AS prev_aum,
    ROUND(
        (aum_crore - LAG(aum_crore) OVER (PARTITION BY fund_house ORDER BY date))
        / LAG(aum_crore) OVER (PARTITION BY fund_house ORDER BY date) * 100,
    2) AS qoq_growth_pct
FROM fact_aum
ORDER BY fund_house, date;


-- ============================================================
-- QUERY 8: Investor demographics - avg SIP by age group
-- ============================================================
-- Business question: Which age group invests the most via SIP?
SELECT
    age_group,
    gender,
    COUNT(*)                        AS num_transactions,
    COUNT(DISTINCT investor_id)     AS unique_investors,
    ROUND(AVG(amount_inr), 0)       AS avg_sip_amount,
    ROUND(SUM(amount_inr) / 1e7, 2) AS total_invested_cr
FROM fact_transactions
WHERE transaction_type = 'SIP'
GROUP BY age_group, gender
ORDER BY age_group, gender;


-- ============================================================
-- QUERY 9: Funds beating their benchmark (positive alpha)
-- ============================================================
-- Business question: Which funds are genuinely beating the market?
SELECT
    f.scheme_name,
    f.fund_house,
    f.category,
    p.return_3yr_pct,
    p.benchmark_3yr_pct,
    p.alpha,
    p.beta,
    p.sharpe_ratio,
    CASE
        WHEN p.alpha > 2   THEN 'Strong Outperformer'
        WHEN p.alpha > 0   THEN 'Mild Outperformer'
        WHEN p.alpha = 0   THEN 'Matches Benchmark'
        ELSE                    'Underperformer'
    END AS performance_label
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.alpha DESC;


-- ============================================================
-- QUERY 10: Top 5 sector concentrations in portfolio holdings
-- ============================================================
-- Business question: What sectors dominate mutual fund portfolios?
SELECT
    ph.sector,
    COUNT(DISTINCT ph.amfi_code)    AS funds_holding,
    COUNT(*)                        AS num_holdings,
    ROUND(AVG(ph.weight_pct), 2)    AS avg_weight_pct,
    ROUND(SUM(ph.weight_pct), 2)    AS total_weight_pct,
    ROUND(MAX(ph.weight_pct), 2)    AS max_weight_pct
FROM fact_portfolio ph
GROUP BY ph.sector
ORDER BY total_weight_pct DESC
LIMIT 5;
