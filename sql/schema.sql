-- ============================================================
-- schema.sql  -  Bluestock MF Capstone  -  Day 2
-- Star Schema: 2 dimension tables + 6 fact tables
-- Database: SQLite (bluestock_mf.db)
-- ============================================================

-- Drop tables in reverse dependency order (safe re-run)
DROP TABLE IF EXISTS fact_portfolio;
DROP TABLE IF EXISTS fact_aum;
DROP TABLE IF EXISTS fact_sip_industry;
DROP TABLE IF EXISTS fact_performance;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS fact_nav;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_fund;

-- ============================================================
-- DIMENSION TABLES
-- ============================================================

CREATE TABLE dim_fund (
    amfi_code            TEXT    PRIMARY KEY,
    fund_house           TEXT    NOT NULL,
    scheme_name          TEXT    NOT NULL,
    category             TEXT,           -- Equity / Debt / Hybrid
    sub_category         TEXT,           -- Large Cap / Mid Cap / etc.
    plan                 TEXT,           -- Regular / Direct
    launch_date          DATE,
    benchmark            TEXT,
    expense_ratio_pct    REAL,
    exit_load_pct        REAL,
    min_sip_amount       INTEGER,
    min_lumpsum_amount   INTEGER,
    fund_manager         TEXT,
    risk_category        TEXT,           -- Low / Moderate / High / Very High
    sebi_category_code   TEXT
);

CREATE TABLE dim_date (
    date_id     TEXT    PRIMARY KEY,     -- YYYY-MM-DD (used as FK)
    date        DATE    NOT NULL,
    year        INTEGER NOT NULL,
    month       INTEGER NOT NULL,
    quarter     INTEGER NOT NULL,
    month_name  TEXT    NOT NULL,
    day_of_week TEXT    NOT NULL,
    is_weekday  INTEGER NOT NULL        -- 1 = weekday, 0 = weekend
);

-- ============================================================
-- FACT TABLES
-- ============================================================

CREATE TABLE fact_nav (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code           TEXT    NOT NULL,
    nav_date            TEXT    NOT NULL,   -- FK -> dim_date.date_id
    nav                 REAL    NOT NULL CHECK (nav > 0),
    daily_return_pct    REAL,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code),
    FOREIGN KEY (nav_date)  REFERENCES dim_date (date_id),
    UNIQUE (amfi_code, nav_date)
);

CREATE TABLE fact_transactions (
    tx_id               TEXT    PRIMARY KEY,    -- generated: INVxxxxxx_YYYYMMDD_N
    investor_id         TEXT    NOT NULL,
    transaction_date    TEXT    NOT NULL,
    amfi_code           TEXT    NOT NULL,
    transaction_type    TEXT    NOT NULL CHECK (transaction_type IN ('SIP','Lumpsum','Redemption')),
    amount_inr          INTEGER NOT NULL CHECK (amount_inr > 0),
    state               TEXT,
    city                TEXT,
    city_tier           TEXT    CHECK (city_tier IN ('T30','B30')),
    age_group           TEXT,
    gender              TEXT    CHECK (gender IN ('Male','Female')),
    annual_income_lakh  REAL,
    payment_mode        TEXT,
    kyc_status          TEXT    CHECK (kyc_status IN ('Verified','Pending')),
    FOREIGN KEY (amfi_code)        REFERENCES dim_fund (amfi_code),
    FOREIGN KEY (transaction_date) REFERENCES dim_date (date_id)
);

CREATE TABLE fact_performance (
    amfi_code           TEXT    NOT NULL,
    as_of_date          TEXT    NOT NULL,
    return_1yr_pct      REAL,
    return_3yr_pct      REAL,
    return_5yr_pct      REAL,
    benchmark_3yr_pct   REAL,
    alpha               REAL,
    beta                REAL,
    sharpe_ratio        REAL,
    sortino_ratio       REAL,
    std_dev_ann_pct     REAL,
    max_drawdown_pct    REAL,
    aum_crore           REAL,
    expense_ratio_pct   REAL,
    morningstar_rating  INTEGER CHECK (morningstar_rating BETWEEN 1 AND 5),
    risk_grade          TEXT,
    PRIMARY KEY (amfi_code, as_of_date),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

CREATE TABLE fact_aum (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        TEXT    NOT NULL,
    fund_house  TEXT    NOT NULL,
    aum_lakh_crore  REAL,
    aum_crore       REAL,
    num_schemes     INTEGER,
    FOREIGN KEY (date) REFERENCES dim_date (date_id)
);

CREATE TABLE fact_sip_industry (
    month                       TEXT    PRIMARY KEY,    -- YYYY-MM
    sip_inflow_crore            REAL,
    active_sip_accounts_crore   REAL,
    new_sip_accounts_lakh       REAL,
    sip_aum_lakh_crore          REAL,
    yoy_growth_pct              REAL
);

CREATE TABLE fact_portfolio (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code           TEXT    NOT NULL,
    stock_symbol        TEXT,
    stock_name          TEXT,
    sector              TEXT,
    weight_pct          REAL    CHECK (weight_pct >= 0 AND weight_pct <= 100),
    market_value_cr     REAL,
    current_price_inr   REAL,
    portfolio_date      TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund (amfi_code)
);

-- Indexes for fast query performance
CREATE INDEX IF NOT EXISTS idx_nav_code_date     ON fact_nav (amfi_code, nav_date);
CREATE INDEX IF NOT EXISTS idx_nav_date          ON fact_nav (nav_date);
CREATE INDEX IF NOT EXISTS idx_txn_date          ON fact_transactions (transaction_date);
CREATE INDEX IF NOT EXISTS idx_txn_code          ON fact_transactions (amfi_code);
CREATE INDEX IF NOT EXISTS idx_txn_state         ON fact_transactions (state);
CREATE INDEX IF NOT EXISTS idx_txn_type          ON fact_transactions (transaction_type);
CREATE INDEX IF NOT EXISTS idx_perf_code         ON fact_performance (amfi_code);
CREATE INDEX IF NOT EXISTS idx_aum_house         ON fact_aum (fund_house);
CREATE INDEX IF NOT EXISTS idx_portfolio_code    ON fact_portfolio (amfi_code);
