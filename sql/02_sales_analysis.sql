-- =============================================================================
-- MediNova Pharmaceuticals — Sales Performance Analysis
-- =============================================================================
-- Key business questions answered:
--   1. Total revenue and units sold by product
--   2. Regional performance comparison
--   3. Monthly/quarterly revenue trends
--   4. Top-performing products by growth rate
--   5. Revenue distribution by discount brackets
-- =============================================================================


-- ─────────────────────────────────────────────────────────────────────────────
-- Q1: Overall Revenue Summary by Product
-- Business value: Identify which drugs drive the most revenue
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    p.drug_name,
    p.category,
    COUNT(s.sale_id)        AS total_transactions,
    SUM(s.units)            AS total_units_sold,
    SUM(s.gross_revenue)    AS total_gross_revenue,
    SUM(s.net_revenue)      AS total_net_revenue,
    ROUND(AVG(s.discount_pct), 1) AS avg_discount_pct,
    ROUND(SUM(s.net_revenue) * 100.0 / (SELECT SUM(net_revenue) FROM sales), 1) AS revenue_share_pct
FROM sales s
JOIN products p ON s.drug_id = p.drug_id
GROUP BY p.drug_id, p.drug_name, p.category
ORDER BY total_net_revenue DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q2: Regional Revenue Performance
-- Business value: Compare region-level performance for territory planning
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    s.region,
    COUNT(DISTINCT s.doctor_id) AS active_physicians,
    COUNT(DISTINCT s.rep_id)    AS active_reps,
    COUNT(s.sale_id)            AS total_transactions,
    SUM(s.units)                AS total_units,
    SUM(s.net_revenue)          AS total_net_revenue,
    ROUND(SUM(s.net_revenue) * 1.0 / COUNT(DISTINCT s.doctor_id), 0) AS revenue_per_physician,
    ROUND(SUM(s.net_revenue) * 1.0 / COUNT(DISTINCT s.rep_id), 0)    AS revenue_per_rep
FROM sales s
GROUP BY s.region
ORDER BY total_net_revenue DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q3: Monthly Revenue Trend
-- Business value: Identify seasonal patterns and growth trajectory
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    s.month,
    COUNT(s.sale_id)     AS transactions,
    SUM(s.units)         AS units_sold,
    SUM(s.net_revenue)   AS net_revenue,
    ROUND(SUM(s.net_revenue) * 1.0 / COUNT(s.sale_id), 0) AS avg_transaction_value
FROM sales s
GROUP BY s.month
ORDER BY s.month;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q4: Quarterly Revenue by Product
-- Business value: Track product-level growth across quarters
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    s.quarter,
    s.month,
    p.drug_name,
    SUM(s.net_revenue) AS net_revenue
FROM sales s
JOIN products p ON s.drug_id = p.drug_id
WHERE s.date >= '2025-01-01'
GROUP BY s.quarter, s.month, p.drug_name
ORDER BY s.month, p.drug_name;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q5: Year-over-Year Revenue Growth by Region
-- Business value: Identify fastest and slowest growing territories
-- ─────────────────────────────────────────────────────────────────────────────
WITH yearly_revenue AS (
    SELECT
        region,
        CASE
            WHEN date < '2026-01-01' THEN '2025'
            ELSE '2026'
        END AS year,
        SUM(net_revenue) AS revenue
    FROM sales
    GROUP BY region, year
)
SELECT
    y25.region,
    y25.revenue  AS revenue_2025,
    y26.revenue  AS revenue_2026_ytd,
    -- Annualize 2026 (8 months of data) for fair comparison
    ROUND(y26.revenue * 12.0 / 8, 0) AS revenue_2026_annualized,
    ROUND((y26.revenue * 12.0 / 8 - y25.revenue) * 100.0 / y25.revenue, 1) AS yoy_growth_pct
FROM yearly_revenue y25
JOIN yearly_revenue y26 ON y25.region = y26.region
WHERE y25.year = '2025' AND y26.year = '2026'
ORDER BY yoy_growth_pct DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q6: Top 20 Revenue-Generating Physicians
-- Business value: Identify key accounts for prioritization
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.doctor_id,
    d.doctor_name,
    d.specialty,
    d.city,
    d.region,
    d.segment,
    COUNT(s.sale_id)     AS total_orders,
    SUM(s.units)         AS total_units,
    SUM(s.net_revenue)   AS total_revenue,
    ROUND(SUM(s.net_revenue) * 1.0 / COUNT(s.sale_id), 0) AS avg_order_value
FROM sales s
JOIN doctors d ON s.doctor_id = d.doctor_id
GROUP BY d.doctor_id
ORDER BY total_revenue DESC
LIMIT 20;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q7: Revenue by Specialty
-- Business value: Understand which medical specialties drive the most value
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.specialty,
    COUNT(DISTINCT d.doctor_id) AS physician_count,
    SUM(s.net_revenue)          AS total_revenue,
    ROUND(SUM(s.net_revenue) * 1.0 / COUNT(DISTINCT d.doctor_id), 0) AS revenue_per_physician,
    ROUND(SUM(s.net_revenue) * 100.0 / (SELECT SUM(net_revenue) FROM sales), 1) AS revenue_share_pct
FROM sales s
JOIN doctors d ON s.doctor_id = d.doctor_id
GROUP BY d.specialty
ORDER BY total_revenue DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q8: Discount Impact Analysis
-- Business value: Evaluate whether higher discounts correlate with more sales
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    s.discount_pct,
    COUNT(s.sale_id)       AS transaction_count,
    SUM(s.units)           AS total_units,
    SUM(s.gross_revenue)   AS gross_revenue,
    SUM(s.discount_amount) AS total_discount_given,
    SUM(s.net_revenue)     AS net_revenue,
    ROUND(SUM(s.discount_amount) * 100.0 / SUM(s.gross_revenue), 1) AS effective_discount_rate
FROM sales s
GROUP BY s.discount_pct
ORDER BY s.discount_pct;
