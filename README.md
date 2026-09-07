# Pharma Commercial Analytics & Sales Intelligence

> End-to-end commercial analytics solution for a pharmaceutical company, analyzing sales performance, physician engagement, sales-rep productivity, and call planning using **SQL**, **Python**, **Excel**, and **Power BI**.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite-green?logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.0+-yellow?logo=pandas&logoColor=white)
![Power BI](https://img.shields.io/badge/Power_BI-Dashboard-orange?logo=powerbi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## Business Problem

**MediNova Pharmaceuticals** is a fictional pharmaceutical company selling 5 drugs across 4 regions in India through 40 sales representatives serving 500+ physicians.

The commercial leadership team needs answers to critical business questions:

- Which products and regions drive the most revenue?
- How should we segment physicians for optimal resource allocation?
- Which sales reps are exceeding targets, and who needs coaching?
- How should we plan sales calls to maximize revenue per visit?
- What incentive compensation tiers are appropriate based on performance?

This project delivers a complete analytics pipeline — from raw data to actionable business recommendations.

---

## Project Architecture

```
Pharma-Commercial-Analytics/
│
├── data/                          # Synthetic pharmaceutical datasets
│   ├── generate_data.py           # Data generation script (25K+ rows)
│   ├── doctors.csv                # 500 physicians across specialties
│   ├── products.csv               # 5 pharmaceutical products
│   ├── sales_reps.csv             # 40 sales representatives
│   ├── sales.csv                  # 25,000 transactional sales records
│   └── calls.csv                  # 15,000 sales call records
│
├── sql/                           # SQL analysis queries
│   ├── 01_schema.sql              # Database schema & table definitions
│   ├── 02_sales_analysis.sql      # Sales performance analysis (8 queries)
│   ├── 03_physician_segmentation.sql  # RFM-based physician segmentation
│   └── 04_rep_performance.sql     # Sales rep performance & call planning
│
├── python/                        # Python analytics
│   └── commercial_analysis.py     # End-to-end analysis with visualizations
│
├── results/                       # Analysis outputs
│   ├── *.png                      # Visualization charts
│   └── *.csv                      # Processed analysis data
│
├── excel/                         # Excel analysis workbook
├── powerbi/                       # Power BI dashboard file
└── README.md
```

---

## Dataset Overview

| Table | Rows | Description |
|-------|------|-------------|
| `doctors` | 500 | Physician profiles with specialty, region, and segment |
| `products` | 5 | Drug portfolio with categories and pricing |
| `sales_reps` | 40 | Sales force with targets and territories |
| `sales` | 25,000 | Transactional sales records (Jan 2025 – Aug 2026) |
| `calls` | 15,000 | Sales call logs with outcomes and duration |
| **Total** | **40,545** | |

### Data Relationships
```
products ──┐
           ├── sales ──┐
doctors ───┤           ├── (analysis)
           ├── calls ──┘
sales_reps ┘
```

---

## Key Analyses

### 1. Product Performance
- Revenue breakdown by product and category
- Revenue share analysis
- Discount impact assessment
- Product growth trajectory

### 2. Regional Sales Analysis
- Revenue by region (North, South, East, West)
- Revenue per physician and per rep benchmarking
- Year-over-year growth comparison
- Territory-level KPI tracking

### 3. Monthly Trend Analysis
- Revenue trend with month-over-month growth rates
- Seasonal pattern identification
- Regional trend comparison

### 4. Physician Segmentation (RFM Analysis)
Physicians are classified into tiers based on:
- **Recency** — How recently did they purchase?
- **Frequency** — How often do they order?
- **Monetary** — How much revenue do they generate?

| Tier | Description | Recommended Action |
|------|-------------|-------------------|
| **Platinum** | High R + F + M | Maintain & protect relationship |
| **Gold** | Strong overall | Upgrade to Platinum |
| **Silver** | Moderate activity | Targeted engagement |
| **Bronze** | Low activity | Re-evaluate or deprioritize |

### 5. Sales Rep Performance
- Target achievement analysis
- Revenue per call efficiency
- Call outcome analysis (Positive/Neutral/Negative/No Contact)
- Performance band classification

### 6. Call Planning Recommendations
- Tiered call frequency by physician value
- Data-driven territory prioritization
- Incentive compensation model

---

## SQL Highlights

The project includes **20+ SQL queries** covering:

```sql
-- Example: Year-over-Year Growth Analysis using CTEs
WITH yearly_revenue AS (
    SELECT
        region,
        CASE WHEN date < '2026-01-01' THEN '2025' ELSE '2026' END AS year,
        SUM(net_revenue) AS revenue
    FROM sales
    GROUP BY region, year
)
SELECT
    y25.region,
    y25.revenue AS revenue_2025,
    ROUND(y26.revenue * 12.0 / 8, 0) AS revenue_2026_annualized,
    ROUND((y26.revenue * 12.0 / 8 - y25.revenue) * 100.0 / y25.revenue, 1) AS yoy_growth_pct
FROM yearly_revenue y25
JOIN yearly_revenue y26 ON y25.region = y26.region
WHERE y25.year = '2025' AND y26.year = '2026';
```

**SQL concepts used:**
- JOINs (INNER, LEFT)
- GROUP BY with aggregate functions (SUM, COUNT, AVG)
- Common Table Expressions (CTEs)
- Window Functions (RANK, ROW_NUMBER)
- CASE statements for conditional logic
- Subqueries
- Date functions

---

## Python Analysis

Built with: **Pandas**, **NumPy**, **Matplotlib**, **Seaborn**, **SQLite3**

The analysis pipeline:
1. **Data Loading** — CSV import with type conversion and quality checks
2. **Executive KPIs** — Revenue, units, transactions, physician reach
3. **Product Analysis** — Revenue share, discount impact, growth
4. **Regional Analysis** — Territory comparison with per-rep metrics
5. **Trend Analysis** — Monthly revenue with MoM growth rates
6. **RFM Segmentation** — Quartile-based scoring and tier assignment
7. **Rep Scorecard** — Achievement %, efficiency, call quality
8. **Recommendations** — Data-driven business insights

---

## How to Run

### Prerequisites
```bash
pip install pandas numpy matplotlib seaborn
```

### Step 1: Generate Data
```bash
cd data
python generate_data.py
```

### Step 2: Run Python Analysis
```bash
python python/commercial_analysis.py
```
This creates:
- SQLite database (`data/medinova.db`)
- Visualization charts (`results/*.png`)
- Processed CSV files (`results/*.csv`)

### Step 3: Run SQL Queries
Open the SQLite database in any SQL client (DB Browser for SQLite, DBeaver, etc.):
```bash
# Or use command line
sqlite3 data/medinova.db < sql/02_sales_analysis.sql
```

### Step 4: Power BI Dashboard
1. Open Power BI Desktop
2. Import CSV files from `results/` folder
3. Build visualizations following the dashboard structure

---

## Key Business Recommendations

1. **Call Planning**: Implement tiered call frequency — Platinum physicians (weekly), Gold (bi-weekly), Silver (monthly)
2. **Territory Optimization**: Investigate East region underperformance; consider adding reps
3. **Incentive Compensation**: Link 20% of incentive to call quality metrics, not just revenue
4. **Growth Opportunities**: Cross-sell CardioMax + GlucoStable to overlapping physician base
5. **Physician Development**: Focus resources on upgrading Gold physicians to Platinum tier

---

## Tools & Technologies

| Tool | Usage |
|------|-------|
| **Python** | Data processing, analysis, visualization |
| **SQL (SQLite)** | Data extraction, joins, aggregation, CTEs, window functions |
| **Pandas** | DataFrame operations, groupby, merge, pivot tables |
| **Matplotlib/Seaborn** | Publication-quality charts and heatmaps |
| **Microsoft Excel** | Pivot tables, VLOOKUP, summary reports |
| **Power BI** | Interactive dashboards with drill-down filters |

---

## Author

**Prithvi Rajkumar**
- B.Tech in Electronics & Communication Engineering, PES University
- [GitHub](https://github.com/YourVengeance)
- [LinkedIn](https://linkedin.com/in/prithvirajkumar)

---

## License

This project is licensed under the MIT License. The dataset is entirely synthetic and does not contain any real commercial or patient data.
