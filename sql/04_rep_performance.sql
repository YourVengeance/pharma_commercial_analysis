-- =============================================================================
-- MediNova Pharmaceuticals — Sales Rep Performance & Call Planning
-- =============================================================================
-- Business context: Evaluate sales force productivity, identify top/bottom
-- performers, and generate data-driven call planning recommendations.
-- Directly aligned with ProcDNA JD: call planning, incentive compensation,
-- sales analytics.
-- =============================================================================


-- ─────────────────────────────────────────────────────────────────────────────
-- Q1: Sales Rep Performance Scorecard
-- Business value: Comprehensive view of each rep's KPIs vs target
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    sr.rep_id,
    sr.rep_name,
    sr.region,
    sr.experience_years,
    sr.annual_target,
    COUNT(DISTINCT s.sale_id)        AS total_transactions,
    COUNT(DISTINCT s.doctor_id)      AS unique_physicians_served,
    SUM(s.net_revenue)               AS total_revenue,
    ROUND(SUM(s.net_revenue) * 100.0 / sr.annual_target, 1) AS target_achievement_pct,
    ROUND(SUM(s.net_revenue) * 1.0 / COUNT(DISTINCT s.doctor_id), 0) AS revenue_per_physician,
    RANK() OVER (ORDER BY SUM(s.net_revenue) DESC) AS revenue_rank,
    CASE
        WHEN SUM(s.net_revenue) * 100.0 / sr.annual_target >= 100 THEN 'Exceeded Target'
        WHEN SUM(s.net_revenue) * 100.0 / sr.annual_target >= 80  THEN 'On Track'
        WHEN SUM(s.net_revenue) * 100.0 / sr.annual_target >= 60  THEN 'Below Target'
        ELSE 'Critical'
    END AS performance_status
FROM sales_reps sr
LEFT JOIN sales s ON sr.rep_id = s.rep_id
GROUP BY sr.rep_id
ORDER BY total_revenue DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q2: Call Activity Analysis by Rep
-- Business value: Measure call volume and effectiveness per rep
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    sr.rep_id,
    sr.rep_name,
    sr.region,
    COUNT(c.call_id)                    AS total_calls,
    COUNT(DISTINCT c.doctor_id)         AS unique_doctors_called,
    ROUND(AVG(c.duration_minutes), 1)   AS avg_call_duration_min,
    SUM(CASE WHEN c.outcome = 'Positive' THEN 1 ELSE 0 END)    AS positive_calls,
    SUM(CASE WHEN c.outcome = 'Neutral' THEN 1 ELSE 0 END)     AS neutral_calls,
    SUM(CASE WHEN c.outcome = 'Negative' THEN 1 ELSE 0 END)    AS negative_calls,
    SUM(CASE WHEN c.outcome = 'No Contact' THEN 1 ELSE 0 END)  AS no_contact_calls,
    ROUND(
        SUM(CASE WHEN c.outcome = 'Positive' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(c.call_id), 0), 1
    ) AS positive_call_rate_pct
FROM sales_reps sr
LEFT JOIN calls c ON sr.rep_id = c.rep_id
GROUP BY sr.rep_id
ORDER BY positive_call_rate_pct DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q3: Revenue per Call — Sales Efficiency
-- Business value: Identify reps with highest revenue yield per call
-- ─────────────────────────────────────────────────────────────────────────────
WITH rep_revenue AS (
    SELECT rep_id, SUM(net_revenue) AS total_revenue
    FROM sales
    GROUP BY rep_id
),
rep_calls AS (
    SELECT rep_id, COUNT(call_id) AS total_calls
    FROM calls
    GROUP BY rep_id
)
SELECT
    sr.rep_id,
    sr.rep_name,
    sr.region,
    COALESCE(rr.total_revenue, 0)   AS total_revenue,
    COALESCE(rc.total_calls, 0)     AS total_calls,
    CASE
        WHEN COALESCE(rc.total_calls, 0) > 0
        THEN ROUND(COALESCE(rr.total_revenue, 0) * 1.0 / rc.total_calls, 0)
        ELSE 0
    END AS revenue_per_call,
    RANK() OVER (ORDER BY
        CASE
            WHEN COALESCE(rc.total_calls, 0) > 0
            THEN COALESCE(rr.total_revenue, 0) * 1.0 / rc.total_calls
            ELSE 0
        END DESC
    ) AS efficiency_rank
FROM sales_reps sr
LEFT JOIN rep_revenue rr ON sr.rep_id = rr.rep_id
LEFT JOIN rep_calls rc ON sr.rep_id = rc.rep_id
ORDER BY revenue_per_call DESC;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q4: Call Planning Recommendations
-- Business value: Suggest optimal call frequency for each physician
--                 based on revenue potential and current engagement
-- ─────────────────────────────────────────────────────────────────────────────
WITH physician_value AS (
    SELECT
        d.doctor_id,
        d.doctor_name,
        d.specialty,
        d.region,
        SUM(s.net_revenue) AS total_revenue,
        COUNT(s.sale_id)   AS order_count,
        -- Revenue rank within region
        RANK() OVER (PARTITION BY d.region ORDER BY SUM(s.net_revenue) DESC) AS region_rank
    FROM doctors d
    JOIN sales s ON d.doctor_id = s.doctor_id
    GROUP BY d.doctor_id
),
physician_calls AS (
    SELECT
        doctor_id,
        COUNT(call_id) AS total_calls,
        COUNT(DISTINCT rep_id) AS reps_calling
    FROM calls
    GROUP BY doctor_id
)
SELECT
    pv.doctor_id,
    pv.doctor_name,
    pv.specialty,
    pv.region,
    pv.total_revenue,
    pv.order_count,
    pv.region_rank,
    COALESCE(pc.total_calls, 0) AS current_calls,
    -- Recommended monthly call frequency based on value
    CASE
        WHEN pv.region_rank <= 10 THEN 4   -- Top 10 in region: weekly
        WHEN pv.region_rank <= 30 THEN 2   -- Top 30: bi-weekly
        WHEN pv.region_rank <= 60 THEN 1   -- Top 60: monthly
        ELSE 0                              -- Others: as needed
    END AS recommended_monthly_calls,
    CASE
        WHEN pv.region_rank <= 10 THEN 'Tier 1 - Weekly visits'
        WHEN pv.region_rank <= 30 THEN 'Tier 2 - Bi-weekly visits'
        WHEN pv.region_rank <= 60 THEN 'Tier 3 - Monthly visits'
        ELSE 'Tier 4 - Quarterly review'
    END AS call_plan_recommendation
FROM physician_value pv
LEFT JOIN physician_calls pc ON pv.doctor_id = pc.doctor_id
ORDER BY pv.region, pv.region_rank;


-- ─────────────────────────────────────────────────────────────────────────────
-- Q5: Incentive Compensation Model
-- Business value: Calculate performance-based incentive tiers
-- ─────────────────────────────────────────────────────────────────────────────
SELECT
    sr.rep_id,
    sr.rep_name,
    sr.region,
    sr.annual_target,
    SUM(s.net_revenue) AS actual_revenue,
    ROUND(SUM(s.net_revenue) * 100.0 / sr.annual_target, 1) AS achievement_pct,
    CASE
        WHEN SUM(s.net_revenue) * 100.0 / sr.annual_target >= 120 THEN 'Exceeds (120%+)'
        WHEN SUM(s.net_revenue) * 100.0 / sr.annual_target >= 100 THEN 'Meets (100-119%)'
        WHEN SUM(s.net_revenue) * 100.0 / sr.annual_target >= 80  THEN 'Approaching (80-99%)'
        ELSE 'Below (< 80%)'
    END AS performance_band,
    CASE
        WHEN SUM(s.net_revenue) * 100.0 / sr.annual_target >= 120
        THEN ROUND(sr.annual_target * 0.15, 0)  -- 15% bonus
        WHEN SUM(s.net_revenue) * 100.0 / sr.annual_target >= 100
        THEN ROUND(sr.annual_target * 0.10, 0)  -- 10% bonus
        WHEN SUM(s.net_revenue) * 100.0 / sr.annual_target >= 80
        THEN ROUND(sr.annual_target * 0.05, 0)  -- 5% bonus
        ELSE 0
    END AS estimated_incentive,
    RANK() OVER (ORDER BY SUM(s.net_revenue) * 100.0 / sr.annual_target DESC) AS rank
FROM sales_reps sr
LEFT JOIN sales s ON sr.rep_id = s.rep_id
GROUP BY sr.rep_id
ORDER BY achievement_pct DESC;
