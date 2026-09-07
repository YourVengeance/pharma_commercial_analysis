-- =============================================================================
-- MediNova Pharmaceuticals — Physician Segmentation Analysis
-- =============================================================================
-- Business context: Segment physicians to optimize sales resource allocation.
-- Uses RFM-style analysis (Recency, Frequency, Monetary) adapted for pharma.
--
-- Segments:
--   Platinum  — High revenue, high frequency, recent activity
--   Gold      — Strong revenue OR growing engagement
--   Silver    — Moderate activity, potential for growth
--   Bronze    — Low activity, needs re-engagement or deprioritization
-- =============================================================================


-- ─────────────────────────────────────────────────────────────────────────────
-- Q1: Physician-Level KPIs (base metrics for segmentation)
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.doctor_id,
    d.doctor_name,
    d.specialty,
    d.region,
    d.city,
    d.segment AS original_segment,
    COUNT(s.sale_id)                                     AS total_orders,
    SUM(s.net_revenue)                                   AS total_revenue,
    SUM(s.units)                                         AS total_units,
    ROUND(SUM(s.net_revenue) * 1.0 / COUNT(s.sale_id), 0) AS avg_order_value,
    MIN(s.date)                                          AS first_order_date,
    MAX(s.date)                                          AS last_order_date,
    -- Days since last order (recency)
    CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) AS days_since_last_order
FROM doctors d
LEFT JOIN sales s ON d.doctor_id = s.doctor_id
GROUP BY d.doctor_id
ORDER BY total_revenue DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q2: RFM-Based Physician Segmentation
-- Business value: Classify physicians into actionable tiers
-- ─────────────────────────────────────────────────────────────────────────────
WITH physician_metrics AS (
    SELECT
        d.doctor_id,
        d.doctor_name,
        d.specialty,
        d.region,
        d.city,
        COUNT(s.sale_id)        AS order_count,
        SUM(s.net_revenue)      AS total_revenue,
        MAX(s.date)             AS last_order_date,
        CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) AS recency_days
    FROM doctors d
    LEFT JOIN sales s ON d.doctor_id = s.doctor_id
    GROUP BY d.doctor_id
),
rfm_scores AS (
    SELECT
        *,
        -- Recency score (1=worst, 4=best)
        CASE
            WHEN recency_days <= 30  THEN 4
            WHEN recency_days <= 90  THEN 3
            WHEN recency_days <= 180 THEN 2
            ELSE 1
        END AS recency_score,
        -- Frequency score
        CASE
            WHEN order_count >= 80 THEN 4
            WHEN order_count >= 50 THEN 3
            WHEN order_count >= 25 THEN 2
            ELSE 1
        END AS frequency_score,
        -- Monetary score
        CASE
            WHEN total_revenue >= 500000 THEN 4
            WHEN total_revenue >= 250000 THEN 3
            WHEN total_revenue >= 100000 THEN 2
            ELSE 1
        END AS monetary_score
    FROM physician_metrics
    WHERE total_revenue IS NOT NULL
)
SELECT
    doctor_id,
    doctor_name,
    specialty,
    region,
    city,
    order_count,
    total_revenue,
    recency_days,
    recency_score,
    frequency_score,
    monetary_score,
    (recency_score + frequency_score + monetary_score) AS rfm_total,
    CASE
        WHEN (recency_score + frequency_score + monetary_score) >= 10 THEN 'Platinum'
        WHEN (recency_score + frequency_score + monetary_score) >= 7  THEN 'Gold'
        WHEN (recency_score + frequency_score + monetary_score) >= 4  THEN 'Silver'
        ELSE 'Bronze'
    END AS physician_tier
FROM rfm_scores
ORDER BY rfm_total DESC, total_revenue DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q3: Segment Distribution Summary
-- Business value: Understand the composition of physician base
-- ─────────────────────────────────────────────────────────────────────────────
WITH physician_segments AS (
    SELECT
        d.doctor_id,
        COUNT(s.sale_id) AS orders,
        SUM(s.net_revenue) AS revenue,
        CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) AS recency,
        CASE
            WHEN (
                CASE WHEN CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) <= 30 THEN 4
                     WHEN CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) <= 90 THEN 3
                     WHEN CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) <= 180 THEN 2
                     ELSE 1 END
                +
                CASE WHEN COUNT(s.sale_id) >= 80 THEN 4
                     WHEN COUNT(s.sale_id) >= 50 THEN 3
                     WHEN COUNT(s.sale_id) >= 25 THEN 2
                     ELSE 1 END
                +
                CASE WHEN SUM(s.net_revenue) >= 500000 THEN 4
                     WHEN SUM(s.net_revenue) >= 250000 THEN 3
                     WHEN SUM(s.net_revenue) >= 100000 THEN 2
                     ELSE 1 END
            ) >= 10 THEN 'Platinum'
            WHEN (
                CASE WHEN CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) <= 30 THEN 4
                     WHEN CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) <= 90 THEN 3
                     WHEN CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) <= 180 THEN 2
                     ELSE 1 END
                +
                CASE WHEN COUNT(s.sale_id) >= 80 THEN 4
                     WHEN COUNT(s.sale_id) >= 50 THEN 3
                     WHEN COUNT(s.sale_id) >= 25 THEN 2
                     ELSE 1 END
                +
                CASE WHEN SUM(s.net_revenue) >= 500000 THEN 4
                     WHEN SUM(s.net_revenue) >= 250000 THEN 3
                     WHEN SUM(s.net_revenue) >= 100000 THEN 2
                     ELSE 1 END
            ) >= 7 THEN 'Gold'
            WHEN (
                CASE WHEN CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) <= 30 THEN 4
                     WHEN CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) <= 90 THEN 3
                     WHEN CAST(julianday('2026-08-31') - julianday(MAX(s.date)) AS INTEGER) <= 180 THEN 2
                     ELSE 1 END
                +
                CASE WHEN COUNT(s.sale_id) >= 80 THEN 4
                     WHEN COUNT(s.sale_id) >= 50 THEN 3
                     WHEN COUNT(s.sale_id) >= 25 THEN 2
                     ELSE 1 END
                +
                CASE WHEN SUM(s.net_revenue) >= 500000 THEN 4
                     WHEN SUM(s.net_revenue) >= 250000 THEN 3
                     WHEN SUM(s.net_revenue) >= 100000 THEN 2
                     ELSE 1 END
            ) >= 4 THEN 'Silver'
            ELSE 'Bronze'
        END AS tier
    FROM doctors d
    LEFT JOIN sales s ON d.doctor_id = s.doctor_id
    GROUP BY d.doctor_id
    HAVING revenue IS NOT NULL
)
SELECT
    tier,
    COUNT(*)                            AS physician_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM physician_segments), 1) AS pct_of_base,
    SUM(revenue)                        AS total_revenue,
    ROUND(SUM(revenue) * 100.0 / (SELECT SUM(revenue) FROM physician_segments), 1) AS pct_of_revenue,
    ROUND(AVG(revenue), 0)              AS avg_revenue,
    ROUND(AVG(orders), 1)               AS avg_orders
FROM physician_segments
GROUP BY tier
ORDER BY
    CASE tier WHEN 'Platinum' THEN 1 WHEN 'Gold' THEN 2 WHEN 'Silver' THEN 3 ELSE 4 END;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q4: Physician Engagement + Revenue Cross-Analysis
-- Business value: Find high-revenue docs with low engagement (opportunity)
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    d.doctor_id,
    d.doctor_name,
    d.specialty,
    d.region,
    SUM(s.net_revenue)                  AS total_revenue,
    COUNT(DISTINCT c.call_id)           AS total_calls_received,
    COUNT(DISTINCT CASE WHEN c.outcome = 'Positive' THEN c.call_id END) AS positive_calls,
    ROUND(
        COUNT(DISTINCT CASE WHEN c.outcome = 'Positive' THEN c.call_id END) * 100.0
        / NULLIF(COUNT(DISTINCT c.call_id), 0), 1
    ) AS positive_call_rate,
    CASE
        WHEN SUM(s.net_revenue) >= 300000 AND COUNT(DISTINCT c.call_id) < 20
        THEN 'HIGH REVENUE / LOW ENGAGEMENT - Increase call frequency'
        WHEN SUM(s.net_revenue) >= 300000 AND COUNT(DISTINCT c.call_id) >= 20
        THEN 'HIGH REVENUE / HIGH ENGAGEMENT - Maintain relationship'
        WHEN SUM(s.net_revenue) < 100000 AND COUNT(DISTINCT c.call_id) >= 20
        THEN 'LOW REVENUE / HIGH ENGAGEMENT - Review call effectiveness'
        ELSE 'Standard'
    END AS recommendation
FROM doctors d
LEFT JOIN sales s ON d.doctor_id = s.doctor_id
LEFT JOIN calls c ON d.doctor_id = c.doctor_id
GROUP BY d.doctor_id
HAVING total_revenue > 0
ORDER BY total_revenue DESC
LIMIT 50;
