"""
data_cleaning.py  -  Day 2 Tasks 1, 2, 3
==========================================
Task 1 : Clean nav_history.csv
Task 2 : Clean investor_transactions.csv
Task 3 : Clean scheme_performance.csv
+ Pass-through cleaning for all remaining 7 CSVs

Reads from  : data/raw/
Writes to   : data/processed/
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path

RAW       = Path("data/raw")
PROCESSED = Path("data/processed")
PROCESSED.mkdir(parents=True, exist_ok=True)

issues = []   # collect all anomalies for the final report

def log(msg):
    print(msg)
    issues.append(msg)

print("=" * 65)
print("DAY 2 - DATA CLEANING")
print("=" * 65)


# =========================================================================
# TASK 1 - Clean nav_history.csv
# =========================================================================
print("\n" + "-" * 65)
print("TASK 1 - Cleaning nav_history.csv")
print("-" * 65)

nav = pd.read_csv(RAW / "02_nav_history.csv")
print(f"  Raw shape        : {nav.shape}")

# 1a. Parse dates
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
bad_dates = nav["date"].isna().sum()
if bad_dates:
    log(f"  WARNING: {bad_dates} unparseable dates dropped from nav_history")
    nav.dropna(subset=["date"], inplace=True)
else:
    print(f"  Dates parsed     : OK (all valid)")

# 1b. Sort by amfi_code + date
nav.sort_values(["amfi_code", "date"], inplace=True)
nav.reset_index(drop=True, inplace=True)
print(f"  Sorted           : by amfi_code + date")

# 1c. Forward-fill missing NAV for weekends/holidays
#     Re-index each scheme to a full business-day calendar then ffill
full_bdays = pd.bdate_range(nav["date"].min(), nav["date"].max())
frames = []
for code, grp in nav.groupby("amfi_code"):
    grp = grp.set_index("date").reindex(full_bdays)
    grp["amfi_code"] = code
    grp["nav"] = grp["nav"].ffill()
    frames.append(grp)

nav_full = pd.concat(frames).reset_index().rename(columns={"index": "date"})
filled = len(nav_full) - len(nav)
print(f"  Forward-filled   : {filled} missing business-day rows added")

# 1d. Remove duplicates
dupes = nav_full.duplicated(subset=["amfi_code", "date"]).sum()
if dupes:
    log(f"  WARNING: {dupes} duplicate rows removed from nav_history")
    nav_full.drop_duplicates(subset=["amfi_code", "date"], inplace=True)
else:
    print(f"  Duplicates       : 0")

# 1e. Validate NAV > 0
invalid_nav = (nav_full["nav"] <= 0).sum()
if invalid_nav:
    log(f"  WARNING: {invalid_nav} rows with NAV <= 0 removed")
    nav_full = nav_full[nav_full["nav"] > 0]
else:
    print(f"  NAV > 0 check    : OK (all valid)")

# 1f. Compute daily return
nav_full["daily_return_pct"] = (
    nav_full.groupby("amfi_code")["nav"]
    .pct_change()
    .mul(100)
    .round(4)
)

nav_full.to_csv(PROCESSED / "clean_nav_history.csv", index=False)
print(f"  Clean shape      : {nav_full.shape}")
print(f"  Saved            : data/processed/clean_nav_history.csv")


# =========================================================================
# TASK 2 - Clean investor_transactions.csv
# =========================================================================
print("\n" + "-" * 65)
print("TASK 2 - Cleaning investor_transactions.csv")
print("-" * 65)

txn = pd.read_csv(RAW / "08_investor_transactions.csv")
print(f"  Raw shape        : {txn.shape}")

# 2a. Parse dates
txn["transaction_date"] = pd.to_datetime(txn["transaction_date"], errors="coerce")
bad = txn["transaction_date"].isna().sum()
if bad:
    log(f"  WARNING: {bad} unparseable transaction dates dropped")
    txn.dropna(subset=["transaction_date"], inplace=True)
else:
    print(f"  Dates parsed     : OK")

# 2b. Standardise transaction_type  (handles Sip/sip/SIP -> SIP etc.)
TYPE_MAP = {
    "sip": "SIP", "lumpsum": "Lumpsum", "lump sum": "Lumpsum",
    "redemption": "Redemption", "redeem": "Redemption"
}
before_map = txn["transaction_type"].str.strip().str.lower()
txn["transaction_type"] = before_map.map(TYPE_MAP)

invalid_types = txn["transaction_type"].isna().sum()
if invalid_types:
    log(f"  WARNING: {invalid_types} unrecognised transaction_type values set to NaN and dropped")
    txn.dropna(subset=["transaction_type"], inplace=True)

print(f"  transaction_type : standardised -> {txn['transaction_type'].unique().tolist()}")
print(f"  Value counts     : {txn['transaction_type'].value_counts().to_dict()}")

# 2c. Validate amount > 0
bad_amt = (txn["amount_inr"] <= 0).sum()
if bad_amt:
    log(f"  WARNING: {bad_amt} rows with amount_inr <= 0 removed")
    txn = txn[txn["amount_inr"] > 0]
else:
    print(f"  amount_inr > 0   : OK ({len(txn)} valid rows)")

# 2d. KYC status check
VALID_KYC = {"Verified", "Pending"}
bad_kyc = ~txn["kyc_status"].isin(VALID_KYC)
if bad_kyc.sum():
    log(f"  WARNING: {bad_kyc.sum()} invalid KYC status values found")
else:
    print(f"  kyc_status enum  : OK - values: {txn['kyc_status'].unique().tolist()}")

# 2e. Null check
nulls = txn.isnull().sum()
if nulls.any():
    log(f"  WARNING: Nulls found:\n{nulls[nulls>0]}")
else:
    print(f"  Null check       : OK (no nulls)")

# 2f. Remove duplicates
dupes = txn.duplicated().sum()
if dupes:
    log(f"  WARNING: {dupes} duplicate transaction rows removed")
    txn.drop_duplicates(inplace=True)
else:
    print(f"  Duplicates       : 0")

txn.to_csv(PROCESSED / "clean_investor_transactions.csv", index=False)
print(f"  Clean shape      : {txn.shape}")
print(f"  Saved            : data/processed/clean_investor_transactions.csv")


# =========================================================================
# TASK 3 - Clean scheme_performance.csv
# =========================================================================
print("\n" + "-" * 65)
print("TASK 3 - Cleaning scheme_performance.csv")
print("-" * 65)

perf = pd.read_csv(RAW / "07_scheme_performance.csv")
print(f"  Raw shape        : {perf.shape}")

RETURN_COLS = [
    "return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
    "benchmark_3yr_pct", "alpha", "beta",
    "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct"
]

# 3a. Coerce all return/metric columns to numeric
for col in RETURN_COLS:
    before = perf[col].dtype
    perf[col] = pd.to_numeric(perf[col], errors="coerce")
    non_numeric = perf[col].isna().sum()
    if non_numeric:
        log(f"  WARNING: {col} - {non_numeric} non-numeric values coerced to NaN")

print(f"  Numeric coercion : OK for all {len(RETURN_COLS)} metric columns")

# 3b. Flag negative Sharpe ratios (not remove - just flag)
neg_sharpe = perf[perf["sharpe_ratio"] < 0][["amfi_code", "scheme_name", "sharpe_ratio"]]
if not neg_sharpe.empty:
    log(f"  FLAG: {len(neg_sharpe)} schemes with negative Sharpe ratio:")
    for _, row in neg_sharpe.iterrows():
        log(f"    [{row['amfi_code']}] {row['scheme_name'][:40]} - Sharpe: {row['sharpe_ratio']}")
else:
    print(f"  Sharpe ratio     : All positive/zero")

# 3c. Validate expense_ratio range (0.1% to 2.5%)
out_of_range = perf[
    (perf["expense_ratio_pct"] < 0.1) | (perf["expense_ratio_pct"] > 2.5)
][["amfi_code", "scheme_name", "expense_ratio_pct"]]
if not out_of_range.empty:
    log(f"  WARNING: {len(out_of_range)} schemes with expense_ratio outside 0.1-2.5%:")
    for _, row in out_of_range.iterrows():
        log(f"    [{row['amfi_code']}] {row['scheme_name'][:40]} - ER: {row['expense_ratio_pct']}")
else:
    er_min = perf["expense_ratio_pct"].min()
    er_max = perf["expense_ratio_pct"].max()
    print(f"  Expense ratio    : All in range (min={er_min}, max={er_max})")

# 3d. Max drawdown should be negative
positive_dd = perf[perf["max_drawdown_pct"] > 0]
if not positive_dd.empty:
    log(f"  FLAG: {len(positive_dd)} schemes with positive max_drawdown - should be negative")
else:
    print(f"  Max drawdown     : All negative (correct)")

# 3e. Null check
nulls = perf.isnull().sum()
if nulls.any():
    log(f"  WARNING: Nulls found:\n{nulls[nulls>0]}")
else:
    print(f"  Null check       : OK")

perf.to_csv(PROCESSED / "clean_scheme_performance.csv", index=False)
print(f"  Clean shape      : {perf.shape}")
print(f"  Saved            : data/processed/clean_scheme_performance.csv")


# =========================================================================
# PASS-THROUGH CLEANING - Remaining 7 CSVs
# =========================================================================
print("\n" + "-" * 65)
print("PASS-THROUGH CLEANING - Remaining 7 datasets")
print("-" * 65)

OTHER_FILES = {
    "01_fund_master.csv":          "clean_fund_master.csv",
    "03_aum_by_fund_house.csv":    "clean_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv":  "clean_monthly_sip_inflows.csv",
    "05_category_inflows.csv":     "clean_category_inflows.csv",
    "06_industry_folio_count.csv": "clean_industry_folio_count.csv",
    "09_portfolio_holdings.csv":   "clean_portfolio_holdings.csv",
    "10_benchmark_indices.csv":    "clean_benchmark_indices.csv",
}

for raw_file, clean_file in OTHER_FILES.items():
    df = pd.read_csv(RAW / raw_file)

    # Parse any date columns
    for col in df.columns:
        if "date" in col.lower() or col == "month":
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # Drop full duplicates
    before = len(df)
    df.drop_duplicates(inplace=True)
    if len(df) < before:
        log(f"  WARNING: {raw_file} - {before - len(df)} duplicates removed")

    # Strip whitespace from string columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    df.to_csv(PROCESSED / clean_file, index=False)
    print(f"  {raw_file:<35} -> {clean_file}  {df.shape}")


# =========================================================================
# SUMMARY REPORT
# =========================================================================
print("\n" + "=" * 65)
print("CLEANING SUMMARY")
print("=" * 65)
if not [i for i in issues if "WARNING" in i or "FLAG" in i]:
    print("  All datasets clean - no issues found.")
else:
    for i in issues:
        print(i)

print("\nAll 10 cleaned CSVs saved to data/processed/")
print("=" * 65)
