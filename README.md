# Mutual Fund Analysis — Python Data Analytics Project

## What this project does
Builds a complete data pipeline and analysis system for Indian mutual funds:
- Ingests data from CSV files and live mfapi.in API
- Stores and queries data using SQL
- Analyses returns, risk metrics, and fund comparisons
- Visualises findings in an interactive dashboard
- Produces a final report

## Project Structure
```
mutual_fund_analysis/
├── data/
│   ├── raw/           ← Original CSVs + live NAV files
│   └── processed/     ← Cleaned, transformed data
├── notebooks/         ← Jupyter notebooks for EDA
├── sql/               ← SQL schema and queries
├── dashboard/         ← Plotly/Dash dashboard code
├── reports/           ← Generated reports and summaries
├── generate_sample_data.py
├── data_ingestion.py
├── live_nav_fetch.py
└── requirements.txt
```

## Setup & Run (Day 1)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate all 10 sample datasets
python generate_sample_data.py

# 3. Load and validate all datasets
python data_ingestion.py

# 4. Fetch live NAV from mfapi.in (needs internet)
python live_nav_fetch.py
```

## Data Sources
- **mfapi.in** — Free public API for Indian mutual fund NAV history
- **10 CSV datasets** — fund_master, nav_history, aum_data, sip_data, benchmark_data, returns_data, risk_metrics, portfolio_holdings, fund_manager, expense_ratio_history
