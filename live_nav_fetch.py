"""
live_nav_fetch.py  —  Day 1 Tasks 4 & 5
========================================
Task 4 : Fetch live NAV for HDFC Top 100 Direct (125497) from mfapi.in
Task 5 : Fetch NAV for 5 more key schemes, save CSVs

Run this on YOUR machine (needs internet access to mfapi.in)
"""

import requests
import pandas as pd
import time
import os

RAW = "data/raw"
os.makedirs(RAW, exist_ok=True)

# ── Schemes to fetch ──────────────────────────────────────────────────────────
SCHEMES = {
    125497: "HDFC Top 100 Direct Growth",
    119551: "SBI Bluechip Direct Growth",
    120503: "ICICI Prudential Bluechip Direct Growth",
    118632: "Nippon India Large Cap Direct Growth",
    119092: "Axis Bluechip Direct Growth",
    120841: "Kotak Bluechip Direct Growth",
}

BASE_URL = "https://api.mfapi.in/mf"


def fetch_nav(code, name, retries=3, delay=0.5):
    """
    Fetch NAV history for one scheme from mfapi.in
    Returns a DataFrame or None if all retries fail.

    The API returns JSON like:
    {
      "status": "SUCCESS",
      "meta": { "fund_house": "...", "scheme_name": "...", ... },
      "data": [ {"date": "02-06-2026", "nav": "1045.23"}, ... ]
    }
    """
    url = f"{BASE_URL}/{code}"
    print(f"\n{'─'*60}")
    print(f"Fetching [{code}]  {name}")
    print(f"  URL: {url}")

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            if data.get("status") != "SUCCESS":
                print(f"  ⚠  API returned status: {data.get('status')}")
                return None

            # ── Parse meta ───────────────────────────────────────────────────
            meta = data.get("meta", {})
            print(f" Fund House  : {meta.get('fund_house', 'N/A')}")
            print(f" Category    : {meta.get('scheme_category', 'N/A')}")
            print(f" Scheme Name : {meta.get('scheme_name', 'N/A')}")

            # ── Parse NAV data ───────────────────────────────────────────────
            records = data.get("data", [])
            df = pd.DataFrame(records)                       # columns: date, nav
            df["amfi_code"] = code
            df["scheme_name"] = meta.get("scheme_name", name)
            df["fund_house"] = meta.get("fund_house", "")
            df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
            df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
            df = df.sort_values("date").reset_index(drop=True)

            latest = df.iloc[-1]
            print(f"  Date range  : {df['date'].min().date()} → {df['date'].max().date()}")
            print(f"  Records     : {len(df):,}")
            print(f"  Latest NAV  : ₹{latest['nav']:.4f}  ({latest['date'].date()})")

            return df

        except requests.exceptions.ConnectionError:
            print(f"  Attempt {attempt}/{retries}: Connection error.")
        except requests.exceptions.Timeout:
            print(f"  Attempt {attempt}/{retries}: Timeout.")
        except requests.exceptions.HTTPError as e:
            print(f"  Attempt {attempt}/{retries}: HTTP error — {e}")
        except Exception as e:
            print(f"  Attempt {attempt}/{retries}: Unexpected error — {e}")

        if attempt < retries:
            time.sleep(delay)

    return None


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("LIVE NAV FETCH — mfapi.in")
print("=" * 60)

all_frames = []

for code, name in SCHEMES.items():
    df = fetch_nav(code, name)
    if df is not None:
        # Save individual CSV
        out_path = f"{RAW}/live_nav_{code}.csv"
        df.to_csv(out_path, index=False)
        print(f"  Saved → {out_path}")
        all_frames.append(df)
    else:
        print(f"  ⚠   Skipped {code} — could not fetch data.")

    time.sleep(0.5)   # polite rate limiting

# ── Save combined CSV ─────────────────────────────────────────────────────────
if all_frames:
    combined = pd.concat(all_frames, ignore_index=True)
    combined_path = f"{RAW}/live_nav_combined.csv"
    combined.to_csv(combined_path, index=False)
    print(f"\n{'─'*60}")
    print(f" Combined CSV saved → {combined_path}")
    print(f"   Total records : {len(combined):,}")
    print(f"   Schemes       : {combined['amfi_code'].nunique()}")
    print(f"   Columns       : {list(combined.columns)}")
else:
    print("\n⚠  No data fetched. Check your internet connection and try again.")

print("\n" + "=" * 60)
print("live_nav_fetch.py complete")
print("=" * 60)
