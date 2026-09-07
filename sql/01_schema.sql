-- =============================================================================
-- MediNova Pharmaceuticals — Database Schema & Data Loading
-- =============================================================================
-- This script creates the SQLite database schema and loads CSV data.
-- Run this first before any analysis queries.
-- =============================================================================

-- Drop existing tables if they exist
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS calls;
DROP TABLE IF EXISTS doctors;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS sales_reps;

-- =============================================================================
-- TABLE: products
-- =============================================================================
CREATE TABLE products (
    drug_id       TEXT PRIMARY KEY,
    drug_name     TEXT NOT NULL,
    category      TEXT NOT NULL,
    unit_price    INTEGER NOT NULL
);

-- =============================================================================
-- TABLE: doctors
-- =============================================================================
CREATE TABLE doctors (
    doctor_id           TEXT PRIMARY KEY,
    doctor_name         TEXT NOT NULL,
    specialty           TEXT NOT NULL,
    city                TEXT NOT NULL,
    region              TEXT NOT NULL,
    segment             TEXT NOT NULL CHECK (segment IN ('A', 'B', 'C')),
    experience_years    INTEGER,
    avg_monthly_patients INTEGER
);

-- =============================================================================
-- TABLE: sales_reps
-- =============================================================================
CREATE TABLE sales_reps (
    rep_id           TEXT PRIMARY KEY,
    rep_name         TEXT NOT NULL,
    region           TEXT NOT NULL,
    experience_years INTEGER,
    annual_target    INTEGER NOT NULL,
    hire_date        TEXT
);

-- =============================================================================
-- TABLE: sales
-- =============================================================================
CREATE TABLE sales (
    sale_id        TEXT PRIMARY KEY,
    date           TEXT NOT NULL,
    month          TEXT NOT NULL,
    quarter        TEXT NOT NULL,
    doctor_id      TEXT NOT NULL REFERENCES doctors(doctor_id),
    drug_id        TEXT NOT NULL REFERENCES products(drug_id),
    rep_id         TEXT NOT NULL REFERENCES sales_reps(rep_id),
    units          INTEGER NOT NULL,
    unit_price     INTEGER NOT NULL,
    gross_revenue  INTEGER NOT NULL,
    discount_pct   INTEGER DEFAULT 0,
    discount_amount INTEGER DEFAULT 0,
    net_revenue    INTEGER NOT NULL,
    region         TEXT NOT NULL
);

-- =============================================================================
-- TABLE: calls
-- =============================================================================
CREATE TABLE calls (
    call_id           TEXT PRIMARY KEY,
    date              TEXT NOT NULL,
    rep_id            TEXT NOT NULL REFERENCES sales_reps(rep_id),
    doctor_id         TEXT NOT NULL REFERENCES doctors(doctor_id),
    outcome           TEXT NOT NULL,
    duration_minutes  INTEGER DEFAULT 0,
    products_discussed INTEGER DEFAULT 0,
    region            TEXT NOT NULL
);

-- =============================================================================
-- Create indexes for performance
-- =============================================================================
CREATE INDEX idx_sales_date ON sales(date);
CREATE INDEX idx_sales_month ON sales(month);
CREATE INDEX idx_sales_doctor ON sales(doctor_id);
CREATE INDEX idx_sales_drug ON sales(drug_id);
CREATE INDEX idx_sales_rep ON sales(rep_id);
CREATE INDEX idx_sales_region ON sales(region);
CREATE INDEX idx_calls_date ON calls(date);
CREATE INDEX idx_calls_rep ON calls(rep_id);
CREATE INDEX idx_calls_doctor ON calls(doctor_id);
