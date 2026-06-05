# Data Dictionary — Bluestock MF Capstone
## Day 2 | Bluestock Fintech Pvt. Ltd.

---

## Table of Contents
1. [dim_fund](#1-dim_fund--01_fund_mastercsv)
2. [fact_nav](#2-fact_nav--02_nav_historycsv)
3. [fact_aum](#3-fact_aum--03_aum_by_fund_housecsv)
4. [fact_sip_industry](#4-fact_sip_industry--04_monthly_sip_inflowscsv)
5. [fact_category_inflows](#5-05_category_inflowscsv)
6. [industry_folio_count](#6-06_industry_folio_countcsv)
7. [fact_performance](#7-fact_performance--07_scheme_performancecsv)
8. [fact_transactions](#8-fact_transactions--08_investor_transactionscsv)
9. [fact_portfolio](#9-fact_portfolio--09_portfolio_holdingscsv)
10. [benchmark_indices](#10-10_benchmark_indicescsv)
11. [dim_date](#11-dim_date-generated)

---

## 1. dim_fund — 01_fund_master.csv
**Description:** Master reference table for all 40 mutual fund schemes. One row per scheme.
**Source:** AMFI India public data, mfapi.in
**Rows:** 40

| Column | Type | Example | Business Definition |
|---|---|---|---|
| amfi_code | TEXT (PK) | 119551 | Unique AMFI-assigned 6-digit scheme code. Used as primary key across all tables. |
| fund_house | TEXT | SBI Mutual Fund | Name of the Asset Management Company (AMC) that manages the scheme. |
| scheme_name | TEXT | SBI Bluechip Fund - Regular Plan - Growth | Full official AMFI scheme name including plan and option. |
| category | TEXT | Equity | Broad SEBI category: Equity / Debt / Hybrid. |
| sub_category | TEXT | Large Cap | SEBI sub-category: Large Cap / Mid Cap / Small Cap / Liquid / etc. |
| plan | TEXT | Regular | Regular (higher expense, distributor commission) or Direct (lower expense, no commission). |
| launch_date | DATE | 2006-02-14 | Date the scheme was open for subscription. Format: YYYY-MM-DD. |
| benchmark | TEXT | NIFTY 100 TRI | Official benchmark index the fund is measured against. TRI = Total Return Index (includes dividends). |
| expense_ratio_pct | REAL | 1.54 | Annual fee charged by AMC as % of AUM. SEBI cap: 2.25% for equity. Valid range: 0.1–2.5%. |
| exit_load_pct | REAL | 1.0 | Penalty % charged on redemption before lock-in period. 0 for Liquid and Index funds. |
| min_sip_amount | INTEGER | 500 | Minimum SIP instalment amount in INR. |
| min_lumpsum_amount | INTEGER | 1000 | Minimum one-time investment amount in INR. |
| fund_manager | TEXT | Sohini Andani | Name of the primary portfolio manager responsible for investment decisions. |
| risk_category | TEXT | Moderate | SEBI-mandated risk label: Low / Low to Moderate / Moderate / Moderately High / High / Very High. |
| sebi_category_code | TEXT | EC01 | Internal SEBI classification code. EC=Equity, DC=Debt, HC=Hybrid. EC01=Large Cap, EC03=Small Cap, DC01=Liquid. |

---

## 2. fact_nav — 02_nav_history.csv
**Description:** Daily Net Asset Value (NAV) for all 40 schemes from Jan 2022 to May 2026. Business days only (weekends/holidays forward-filled during cleaning).
**Source:** mfapi.in REST API (GET /mf/{amfi_code})
**Rows (raw):** ~46,000 | **Rows (clean, with ffill):** ~48,000+

| Column | Type | Example | Business Definition |
|---|---|---|---|
| amfi_code | TEXT (FK) | 119551 | Foreign key to dim_fund. Links NAV record to scheme metadata. |
| date | DATE | 2022-01-03 | Business date for this NAV value. Format: YYYY-MM-DD. |
| nav | REAL | 54.3856 | Net Asset Value in INR per unit. Represents the per-unit market value of the fund. NAV > 0 always. |
| daily_return_pct | REAL | 0.2341 | Percentage change in NAV from previous trading day. Formula: (NAV_t / NAV_t-1 - 1) × 100. Null for first row per scheme. |

---

## 3. fact_aum — 03_aum_by_fund_house.csv
**Description:** Quarterly Assets Under Management for 10 fund houses from Q1 2022 to Q4 2025.
**Source:** AMFI India quarterly reports
**Rows:** 90

| Column | Type | Example | Business Definition |
|---|---|---|---|
| date | DATE | 2022-03-31 | Quarter-end date for this AUM snapshot. Format: YYYY-MM-DD. |
| fund_house | TEXT | SBI Mutual Fund | Asset Management Company name. |
| aum_lakh_crore | REAL | 6.05 | AUM in lakh crore INR (1 lakh crore = Rs.1 trillion). Used for industry-level comparisons. |
| aum_crore | REAL | 605000 | AUM in crore INR. Equivalent to aum_lakh_crore × 100,000. Used for fund-level comparisons. |
| num_schemes | INTEGER | 186 | Total number of schemes operated by the fund house at this date. |

---

## 4. fact_sip_industry — 04_monthly_sip_inflows.csv
**Description:** Monthly industry-wide SIP (Systematic Investment Plan) inflow statistics published by AMFI.
**Source:** AMFI Monthly Notes (amfiindia.com/research-information/amfi-monthly)
**Rows:** 48 (Jan 2022 – Dec 2025)

| Column | Type | Example | Business Definition |
|---|---|---|---|
| month | TEXT (PK) | 2022-01 | Year-month of the SIP data. Format: YYYY-MM. Primary key. |
| sip_inflow_crore | REAL | 11517 | Total SIP amount collected industry-wide in Rs. crore for that month. Dec 2025 all-time high: Rs.31,002 crore. |
| active_sip_accounts_crore | REAL | 4.91 | Number of SIP accounts that made a contribution that month, in crore (10 million units). |
| new_sip_accounts_lakh | REAL | 9.1 | New SIP registrations in that month in lakh (100,000 units). |
| sip_aum_lakh_crore | REAL | 4.8 | Total assets attributable to SIP investments, in lakh crore INR. |
| yoy_growth_pct | REAL | 28.4 | Year-on-year growth % in sip_inflow_crore vs same month prior year. Null for first 12 months. |

---

## 5. 05_category_inflows.csv
**Description:** Monthly net inflows by SEBI fund category for FY 2024-25.
**Source:** AMFI India monthly data
**Rows:** ~144

| Column | Type | Example | Business Definition |
|---|---|---|---|
| month | TEXT | 2024-04 | Year-month of inflow data. Format: YYYY-MM. |
| category | TEXT | Large Cap | SEBI fund category (Large Cap / Mid Cap / Small Cap / ELSS / Liquid / etc.). |
| net_inflow_crore | REAL | 2413.0 | Net inflows = Purchases minus Redemptions for this category in Rs. crore. Negative = net outflow. |

---

## 6. 06_industry_folio_count.csv
**Description:** Total mutual fund investor folios (accounts) over time, broken by fund type.
**Source:** AMFI India published milestones, Business Standard
**Rows:** 21

| Column | Type | Example | Business Definition |
|---|---|---|---|
| month | DATE | 2022-01 | Year-month of folio count snapshot. |
| total_folios_crore | REAL | 13.26 | Total investor folios across all fund types in crore. Dec 2025: 26.12 crore. |
| equity_folios_crore | REAL | 9.28 | Folios in equity schemes. Largest segment. |
| debt_folios_crore | REAL | 1.86 | Folios in debt/fixed income schemes. |
| hybrid_folios_crore | REAL | 0.80 | Folios in hybrid schemes (mix of equity + debt). |
| others_folios_crore | REAL | 1.33 | Folios in solution-oriented, index, and other scheme types. |

---

## 7. fact_performance — 07_scheme_performance.csv
**Description:** Computed performance and risk metrics for all 40 schemes as of Dec 2025.
**Source:** Computed from NAV history; risk metrics use standard industry formulas.
**Rows:** 40

| Column | Type | Example | Business Definition |
|---|---|---|---|
| amfi_code | TEXT (FK) | 119551 | Foreign key to dim_fund. |
| as_of_date | DATE | 2025-12-31 | Date as of which these metrics were computed. |
| return_1yr_pct | REAL | 12.42 | Absolute return over 1 year in %. |
| return_3yr_pct | REAL | 12.36 | CAGR (Compounded Annual Growth Rate) over 3 years in %. Formula: (NAV_end/NAV_start)^(1/3) - 1. |
| return_5yr_pct | REAL | 14.45 | CAGR over 5 years in %. |
| benchmark_3yr_pct | REAL | 11.49 | 3-year CAGR of the fund's official benchmark index (e.g. Nifty 100 TRI). |
| alpha | REAL | 0.87 | Excess return over benchmark. alpha = return_3yr_pct - benchmark_3yr_pct. Positive = outperformance. |
| beta | REAL | 0.89 | Sensitivity to market movements. Beta=1 means fund moves exactly with market. <1 = less volatile. |
| sharpe_ratio | REAL | 0.88 | Risk-adjusted return. Formula: (Rp - Rf) / StdDev(Rp) × sqrt(252). Rf = 6.5% (RBI repo rate). Higher is better. >1 is good. |
| sortino_ratio | REAL | 1.29 | Like Sharpe but penalises only downside volatility. Formula: (Rp - Rf) / DownsideStd × sqrt(252). |
| std_dev_ann_pct | REAL | 14.0 | Annualised standard deviation of daily returns in %. Measures total volatility. |
| max_drawdown_pct | REAL | -21.7 | Worst peak-to-trough decline in NAV during the period. Always negative. Smaller absolute value = better downside protection. |
| aum_crore | REAL | 14288 | Assets Under Management in Rs. crore at as_of_date. |
| expense_ratio_pct | REAL | 1.54 | Annual fee as % of AUM. Same as dim_fund.expense_ratio_pct. |
| morningstar_rating | INTEGER | 4 | 1-5 star rating. Simulated based on Sharpe ratio quintile. 5 = top 10% of peers. |
| risk_grade | TEXT | Moderate | SEBI risk label. Same as dim_fund.risk_category. |

---

## 8. fact_transactions — 08_investor_transactions.csv
**Description:** Simulated SIP, Lumpsum and Redemption transactions for 5,000 investors. Uses real geographic and demographic distributions from AMFI data.
**Source:** Synthetically generated; geographic/demographic distributions from AMFI India.
**Rows:** ~32,000

| Column | Type | Example | Business Definition |
|---|---|---|---|
| investor_id | TEXT | INV003054 | Unique investor identifier. Format: INVxxxxxx (6-digit zero-padded number). |
| transaction_date | DATE | 2024-01-01 | Date of the transaction. Format: YYYY-MM-DD. |
| amfi_code | TEXT (FK) | 119092 | Fund in which the transaction was made. FK to dim_fund. |
| transaction_type | TEXT | SIP | Type of transaction. Enum: SIP / Lumpsum / Redemption. |
| amount_inr | INTEGER | 1834 | Transaction amount in Indian Rupees. Always > 0. |
| state | TEXT | Telangana | Indian state where the investor is registered. 12 states covered. |
| city | TEXT | Hyderabad | Investor's city. |
| city_tier | TEXT | T30 | T30 = Top 30 cities (metro/urban). B30 = Beyond Top 30 (semi-urban/rural). Per AMFI classification. |
| age_group | TEXT | 56+ | Investor's age bracket: 18-25 / 26-35 / 36-45 / 46-55 / 56+. |
| gender | TEXT | Female | Investor's gender: Male / Female. |
| annual_income_lakh | REAL | 77.1 | Investor's annual income in Rs. lakh. |
| payment_mode | TEXT | UPI | Payment method: UPI / Net Banking / Mandate / Cheque. |
| kyc_status | TEXT | Verified | KYC completion status. Enum: Verified (92%) / Pending (8%). SEBI mandates KYC for all MF investments. |

---

## 9. fact_portfolio — 09_portfolio_holdings.csv
**Description:** Top equity stock holdings for each fund as of Dec 2025. Shows what stocks a fund owns and at what weight.
**Source:** AMFI monthly portfolio disclosure (mandated for all equity funds).
**Rows:** ~320

| Column | Type | Example | Business Definition |
|---|---|---|---|
| amfi_code | TEXT (FK) | 119551 | Foreign key to dim_fund. |
| stock_symbol | TEXT | POWERGRID | NSE stock ticker symbol. |
| stock_name | TEXT | Power Grid Corporation | Full company name. |
| sector | TEXT | Utilities | BSE/NSE sector classification: Banking / IT / FMCG / Pharma / Auto / etc. |
| weight_pct | REAL | 13.85 | Stock's weight as % of fund's total portfolio. All weights for a fund should sum to ~100%. |
| market_value_cr | REAL | 737.09 | Market value of the holding in Rs. crore at portfolio_date. |
| current_price_inr | REAL | 6011.08 | Stock price in INR at portfolio_date. |
| portfolio_date | DATE | 2025-12-31 | Date of the portfolio snapshot. All records are as of Dec 2025. |

---

## 10. 10_benchmark_indices.csv
**Description:** Daily closing values for 6 benchmark indices used to evaluate fund performance.
**Source:** NSE India (Nifty indices), BSE India (BSE SmallCap), CRISIL (Liquid & Gilt)
**Rows:** ~8,000

| Column | Type | Example | Business Definition |
|---|---|---|---|
| date | DATE | 2022-01-03 | Trading date. Format: YYYY-MM-DD. |
| index_name | TEXT | NIFTY50 | Index identifier: NIFTY50 / NIFTY100 / NIFTY_MIDCAP150 / BSE_SMALLCAP / CRISIL_LIQUID / CRISIL_GILT. |
| close_value | REAL | 17492.79 | Closing index value on that date. Used to compute benchmark returns for Alpha/Beta calculations. |

---

## 11. dim_date (Generated)
**Description:** Date dimension table generated by db_load.py covering Jan 2022 to May 2026. Used for time-based joins and grouping.
**Rows:** ~1,612

| Column | Type | Example | Business Definition |
|---|---|---|---|
| date_id | TEXT (PK) | 2022-01-03 | Primary key. Format: YYYY-MM-DD. Used as FK in fact_nav and fact_transactions. |
| date | DATE | 2022-01-03 | Same as date_id, stored as DATE type for sorting. |
| year | INTEGER | 2022 | Calendar year. |
| month | INTEGER | 1 | Month number (1–12). |
| quarter | INTEGER | 1 | Quarter number (1–4). |
| month_name | TEXT | January | Full month name. |
| day_of_week | TEXT | Monday | Full day name. |
| is_weekday | INTEGER | 1 | 1 = Monday–Friday, 0 = Saturday/Sunday. Used to filter trading days. |

---

## Notes on Units
| Metric | Unit | Scale |
|---|---|---|
| NAV | INR per unit | Absolute value (e.g. Rs. 54.38) |
| AUM (scheme level) | Rs. Crore | 1 crore = 10 million INR |
| AUM (industry level) | Rs. Lakh Crore | 1 lakh crore = 1 trillion INR |
| SIP Inflow | Rs. Crore | Monthly aggregate |
| Folios | Crore | 1 crore = 10 million accounts |
| Returns | % | Annualised where noted |
| Expense Ratio | % per annum | Annual fee as % of AUM |

---

*Last updated: Day 2 — Bluestock Fintech Capstone | Data Analyst Intern*
