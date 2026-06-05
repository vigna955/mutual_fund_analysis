"""
db_load.py  -  Day 2 Tasks 4 & 5
==================================
Task 4 : Create SQLite star schema (runs schema.sql)
Task 5 : Load all cleaned datasets into bluestock_mf.db
         Verify row counts match source CSVs
"""

import pandas as pd
import sqlite3
import os
from pathlib import Path
from datetime import datetime

DB_PATH   = Path("data/db/bluestock_mf.db")
PROCESSED = Path("data/processed")
SQL_DIR   = Path("sql")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# Remove old DB so schema is always fresh
if DB_PATH.exists():
    DB_PATH.unlink()

print("=" * 65)
print("DAY 2 - DATABASE LOAD")
print("=" * 65)


# =========================================================================
# TASK 4 - Create schema
# =========================================================================
print("\nTask 4 - Creating SQLite schema...")

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
conn.execute("PRAGMA journal_mode = WAL")

with open(SQL_DIR / "schema.sql", "r") as f:
    conn.executescript(f.read())

conn.commit()
print(f"  Schema created   : {DB_PATH}")

tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
).fetchall()
print(f"  Tables created   : {[t[0] for t in tables]}")


# =========================================================================
# HELPER: populate dim_date from a date range
# =========================================================================
def build_dim_date(conn, start="2022-01-01", end="2026-05-31"):
    dates = pd.date_range(start, end, freq="D")
    dim = pd.DataFrame({
        "date_id":    dates.strftime("%Y-%m-%d"),
        "date":       dates.strftime("%Y-%m-%d"),
        "year":       dates.year,
        "month":      dates.month,
        "quarter":    dates.quarter,
        "month_name": dates.strftime("%B"),
        "day_of_week":dates.strftime("%A"),
        "is_weekday": (dates.dayofweek < 5).astype(int),
    })
    dim.to_sql("dim_date", conn, if_exists="append", index=False)
    return len(dim)


# =========================================================================
# TASK 5 - Load all datasets
# =========================================================================
print("\nTask 5 - Loading cleaned data into SQLite...")
print("-" * 65)

row_counts = {}

# ── dim_date ──────────────────────────────────────────────────────────────
n = build_dim_date(conn)
row_counts["dim_date"] = n
print(f"  dim_date             loaded: {n:>7,} rows")

# ── dim_fund ──────────────────────────────────────────────────────────────
fm = pd.read_csv(PROCESSED / "clean_fund_master.csv")
fm["amfi_code"] = fm["amfi_code"].astype(str)
for col in fm.select_dtypes(include="datetime64"):
    fm[col] = fm[col].astype(str)
fm.to_sql("dim_fund", conn, if_exists="append", index=False)
row_counts["dim_fund"] = len(fm)
print(f"  dim_fund             loaded: {len(fm):>7,} rows")

# ── fact_nav ──────────────────────────────────────────────────────────────
nav = pd.read_csv(PROCESSED / "clean_nav_history.csv")
nav["amfi_code"] = nav["amfi_code"].astype(str)
nav["date"] = pd.to_datetime(nav["date"]).dt.strftime("%Y-%m-%d")
nav_db = nav.rename(columns={"date": "nav_date"})
# Add surrogate tx_id not needed for nav - just load
nav_db.to_sql("fact_nav", conn, if_exists="append", index=False)
row_counts["fact_nav"] = len(nav_db)
print(f"  fact_nav             loaded: {len(nav_db):>7,} rows")

# ── fact_transactions ─────────────────────────────────────────────────────
txn = pd.read_csv(PROCESSED / "clean_investor_transactions.csv")
txn["amfi_code"] = txn["amfi_code"].astype(str)
txn["transaction_date"] = pd.to_datetime(txn["transaction_date"]).dt.strftime("%Y-%m-%d")

# Generate unique tx_id: investor_id + date + row index
txn = txn.reset_index()
txn["tx_id"] = txn["investor_id"] + "_" + txn["transaction_date"] + "_" + txn["index"].astype(str)
txn.drop(columns=["index"], inplace=True)

txn.to_sql("fact_transactions", conn, if_exists="append", index=False)
row_counts["fact_transactions"] = len(txn)
print(f"  fact_transactions    loaded: {len(txn):>7,} rows")

# ── fact_performance ──────────────────────────────────────────────────────
perf = pd.read_csv(PROCESSED / "clean_scheme_performance.csv")
perf["amfi_code"] = perf["amfi_code"].astype(str)
perf["as_of_date"] = "2025-12-31"
# Keep only columns that match the schema
keep_cols = [
    "amfi_code", "as_of_date", "return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
    "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio", "sortino_ratio",
    "std_dev_ann_pct", "max_drawdown_pct", "aum_crore", "expense_ratio_pct",
    "morningstar_rating", "risk_grade"
]
perf[keep_cols].to_sql("fact_performance", conn, if_exists="append", index=False)
row_counts["fact_performance"] = len(perf)
print(f"  fact_performance     loaded: {len(perf):>7,} rows")

# ── fact_aum ──────────────────────────────────────────────────────────────
aum = pd.read_csv(PROCESSED / "clean_aum_by_fund_house.csv")
aum["date"] = pd.to_datetime(aum["date"]).dt.strftime("%Y-%m-%d")
aum.to_sql("fact_aum", conn, if_exists="append", index=False)
row_counts["fact_aum"] = len(aum)
print(f"  fact_aum             loaded: {len(aum):>7,} rows")

# ── fact_sip_industry ─────────────────────────────────────────────────────
sip = pd.read_csv(PROCESSED / "clean_monthly_sip_inflows.csv")
sip["month"] = pd.to_datetime(sip["month"]).dt.strftime("%Y-%m")
sip.to_sql("fact_sip_industry", conn, if_exists="append", index=False)
row_counts["fact_sip_industry"] = len(sip)
print(f"  fact_sip_industry    loaded: {len(sip):>7,} rows")

# ── fact_portfolio ────────────────────────────────────────────────────────
port = pd.read_csv(PROCESSED / "clean_portfolio_holdings.csv")
port["amfi_code"] = port["amfi_code"].astype(str)
port["portfolio_date"] = pd.to_datetime(port["portfolio_date"]).dt.strftime("%Y-%m-%d")
port.to_sql("fact_portfolio", conn, if_exists="append", index=False)
row_counts["fact_portfolio"] = len(port)
print(f"  fact_portfolio       loaded: {len(port):>7,} rows")

conn.commit()


# =========================================================================
# VERIFICATION - Row counts
# =========================================================================
print("\n" + "-" * 65)
print("VERIFICATION - Row counts")
print("-" * 65)
print(f"  {'Table':<28} {'Loaded':>10}  {'DB Count':>10}  {'Match':>6}")
print(f"  {'-'*28}  {'-'*10}  {'-'*10}  {'-'*6}")

all_ok = True
for table, expected in row_counts.items():
    actual = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    match = "OK" if actual == expected else "FAIL"
    if match == "FAIL":
        all_ok = False
    print(f"  {table:<28} {expected:>10,}  {actual:>10,}  {match:>6}")

print()
if all_ok:
    print("  All row counts match. Database load successful!")
else:
    print("  Some counts do not match - check the warnings above.")

db_size_kb = DB_PATH.stat().st_size // 1024
print(f"\n  Database file : {DB_PATH}")
print(f"  Database size : {db_size_kb:,} KB")
conn.close()

print("\n" + "=" * 65)
print("db_load.py complete")
print("=" * 65)
