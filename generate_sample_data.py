"""
generate_sample_data.py
Generates all 10 sample CSV datasets for the Mutual Fund Analysis project.
Run this ONCE before running data_ingestion.py
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)
RAW = "data/raw"
os.makedirs(RAW, exist_ok=True)

FUND_HOUSES = [
    "HDFC Mutual Fund", "SBI Mutual Fund", "ICICI Prudential Mutual Fund",
    "Nippon India Mutual Fund", "Axis Mutual Fund", "Kotak Mahindra Mutual Fund",
    "Mirae Asset Mutual Fund", "UTI Mutual Fund", "DSP Mutual Fund", "Aditya Birla Sun Life Mutual Fund"
]
CATEGORIES    = ["Equity", "Debt", "Hybrid", "Index", "Solution Oriented"]
SUB_CATS      = ["Large Cap", "Mid Cap", "Small Cap", "Multi Cap", "Flexi Cap",
                 "ELSS", "Liquid", "Short Duration", "Corporate Bond", "Gilt",
                 "Aggressive Hybrid", "Balanced Advantage", "Arbitrage",
                 "Nifty 50 Index", "Sensex Index", "Retirement", "Children",
                 "Sectoral/Thematic"]
RISK_GRADES   = ["Low", "Low to Moderate", "Moderate", "Moderately High", "High", "Very High"]

# ── 1. fund_master ────────────────────────────────────────────────────────────
n = 186
amfi_codes = np.arange(100001, 100001 + n)
fund_master = pd.DataFrame({
    "amfi_code":       amfi_codes,
    "scheme_name":     [f"Scheme {i} Direct Growth" for i in range(n)],
    "fund_house":      np.random.choice(FUND_HOUSES, n),
    "category":        np.random.choice(CATEGORIES, n),
    "sub_category":    np.random.choice(SUB_CATS, n),
    "risk_grade":      np.random.choice(RISK_GRADES, n),
    "launch_date":     pd.date_range("2000-01-01", periods=n, freq="60D").strftime("%Y-%m-%d"),
    "aum_cr":          np.round(np.random.uniform(100, 50000, n), 2),
    "expense_ratio":   np.round(np.random.uniform(0.1, 2.5, n), 2),
})
fund_master.to_csv(f"{RAW}/fund_master.csv", index=False)
print(f"fund_master.csv        → {fund_master.shape}")

# ── 2. nav_history (30 schemes × ~1300 days) ─────────────────────────────────
dates = pd.date_range("2019-01-01", "2024-12-31", freq="B")
rows = []
for code in amfi_codes[:30]:
    nav = 100.0
    for d in dates:
        nav *= (1 + np.random.normal(0.0003, 0.008))
        nav = max(nav, 1.0)
        rows.append({"amfi_code": code, "date": d.strftime("%Y-%m-%d"), "nav": round(nav, 4)})
nav_history = pd.DataFrame(rows)
nav_history.to_csv(f"{RAW}/nav_history.csv", index=False)
print(f"nav_history.csv        → {nav_history.shape}")

# ── 3. aum_data ───────────────────────────────────────────────────────────────
months = pd.date_range("2020-01-01", "2024-12-01", freq="MS")
aum_rows = []
for code in amfi_codes[:50]:
    aum = np.random.uniform(500, 20000)
    for m in months:
        aum *= (1 + np.random.normal(0.01, 0.03))
        aum_rows.append({"amfi_code": code, "month": m.strftime("%Y-%m"), "aum_cr": round(aum, 2)})
aum_data = pd.DataFrame(aum_rows)
aum_data.to_csv(f"{RAW}/aum_data.csv", index=False)
print(f"aum_data.csv           → {aum_data.shape}")

# ── 4. sip_data ───────────────────────────────────────────────────────────────
sip_data = pd.DataFrame({
    "investor_id":   np.arange(1, 1001),
    "amfi_code":     np.random.choice(amfi_codes[:30], 1000),
    "sip_amount":    np.random.choice([500, 1000, 2000, 5000, 10000], 1000),
    "start_date":    pd.to_datetime(
                         np.random.choice(pd.date_range("2019-01-01", "2022-12-01"), 1000)
                     ).strftime("%Y-%m-%d"),
    "frequency":     np.random.choice(["Monthly", "Quarterly"], 1000),
    "status":        np.random.choice(["Active", "Paused", "Stopped"], 1000, p=[0.7, 0.1, 0.2]),
})
sip_data.to_csv(f"{RAW}/sip_data.csv", index=False)
print(f"sip_data.csv           → {sip_data.shape}")

# ── 5. benchmark_data (Nifty 50 + Sensex) ────────────────────────────────────
bench_rows = []
for idx_name, start in [("Nifty 50", 12000), ("Sensex", 40000)]:
    val = float(start)
    for d in dates:
        val *= (1 + np.random.normal(0.0003, 0.009))
        bench_rows.append({"index_name": idx_name, "date": d.strftime("%Y-%m-%d"), "close": round(val, 2)})
benchmark_data = pd.DataFrame(bench_rows)
benchmark_data.to_csv(f"{RAW}/benchmark_data.csv", index=False)
print(f"benchmark_data.csv     → {benchmark_data.shape}")

# ── 6. returns_data ───────────────────────────────────────────────────────────
returns_data = pd.DataFrame({
    "amfi_code":   np.random.choice(amfi_codes[:30], 300),
    "period":      np.random.choice(["1M", "3M", "6M", "1Y", "3Y", "5Y"], 300),
    "return_pct":  np.round(np.random.normal(12, 8, 300), 2),
    "category_avg":np.round(np.random.normal(10, 5, 300), 2),
})
returns_data.to_csv(f"{RAW}/returns_data.csv", index=False)
print(f"returns_data.csv       → {returns_data.shape}")

# ── 7. risk_metrics ───────────────────────────────────────────────────────────
risk_metrics = pd.DataFrame({
    "amfi_code":      amfi_codes[:30],
    "std_dev":        np.round(np.random.uniform(5, 25, 30), 2),
    "sharpe_ratio":   np.round(np.random.uniform(0.3, 2.5, 30), 3),
    "beta":           np.round(np.random.uniform(0.5, 1.5, 30), 3),
    "alpha":          np.round(np.random.uniform(-3, 8, 30), 3),
    "max_drawdown":   np.round(np.random.uniform(-40, -5, 30), 2),
    "sortino_ratio":  np.round(np.random.uniform(0.4, 3.0, 30), 3),
})
risk_metrics.to_csv(f"{RAW}/risk_metrics.csv", index=False)
print(f"risk_metrics.csv       → {risk_metrics.shape}")

# ── 8. portfolio_holdings ─────────────────────────────────────────────────────
stocks = ["Reliance", "TCS", "HDFC Bank", "Infosys", "ICICI Bank",
          "L&T", "Bharti Airtel", "ITC", "Kotak Bank", "Axis Bank",
          "HUL", "Sun Pharma", "Maruti", "Titan", "Bajaj Finance"]
hold_rows = []
for code in amfi_codes[:20]:
    chosen = np.random.choice(stocks, size=np.random.randint(5, 12), replace=False)
    weights = np.random.dirichlet(np.ones(len(chosen))) * 100
    for stock, wt in zip(chosen, weights):
        hold_rows.append({"amfi_code": code, "stock": stock, "weight_pct": round(wt, 2),
                          "sector": np.random.choice(["IT", "Finance", "Energy", "FMCG", "Auto", "Pharma"])})
portfolio_holdings = pd.DataFrame(hold_rows)
portfolio_holdings.to_csv(f"{RAW}/portfolio_holdings.csv", index=False)
print(f"portfolio_holdings.csv → {portfolio_holdings.shape}")

# ── 9. fund_manager ───────────────────────────────────────────────────────────
fund_manager = pd.DataFrame({
    "amfi_code":      amfi_codes[:50],
    "manager_name":   np.random.choice(
                          ["Prashant Jain", "Neelesh Surana", "Jinesh Gopani",
                           "R. Janakiraman", "Shreyash Devalkar", "Harsha Upadhyaya",
                           "Sohini Andani", "Nilesh Shah", "Sankaran Naren"], 50),
    "experience_yrs": np.random.randint(5, 30, 50),
    "managing_since": pd.date_range("2010-01-01", periods=50, freq="120D").strftime("%Y-%m-%d"),
})
fund_manager.to_csv(f"{RAW}/fund_manager.csv", index=False)
print(f"fund_manager.csv       → {fund_manager.shape}")

# ── 10. expense_ratio_history ─────────────────────────────────────────────────
er_rows = []
for code in amfi_codes[:40]:
    er = round(np.random.uniform(0.5, 2.5), 2)
    for yr in range(2019, 2025):
        er = max(0.1, er + round(np.random.uniform(-0.1, 0.05), 2))
        er_rows.append({"amfi_code": code, "year": yr, "expense_ratio": round(er, 2)})
expense_ratio_history = pd.DataFrame(er_rows)
expense_ratio_history.to_csv(f"{RAW}/expense_ratio_history.csv", index=False)
print(f"expense_ratio_history.csv → {expense_ratio_history.shape}")

print("\nAll 10 datasets generated in data/raw/")
