"""
=============================================================================
MediNova Pharmaceuticals - Commercial Analytics & Insights
=============================================================================
End-to-end analysis of pharmaceutical commercial data using Python.

Sections:
  1. Data Loading & Cleaning
  2. Executive Summary KPIs
  3. Product Performance Analysis
  4. Regional Sales Analysis
  5. Monthly Trend Analysis
  6. Physician Segmentation (RFM)
  7. Sales Rep Performance & Call Planning
  8. Recommendations

Author: Prithvi Rajkumar
Tools: Python, Pandas, NumPy, Matplotlib, Seaborn, SQLite
=============================================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import sqlite3
import os
import warnings

warnings.filterwarnings('ignore')

# ── Style Configuration ──────────────────────────────────────────────────────
plt.rcParams.update({
    'figure.figsize': (12, 6),
    'figure.dpi': 150,
    'font.family': 'sans-serif',
    'font.size': 11,
    'axes.titlesize': 14,
    'axes.titleweight': 'bold',
    'axes.labelsize': 12,
    'axes.spines.top': False,
    'axes.spines.right': False,
})

# Color palette — professional pharma aesthetic
COLORS = {
    'primary': '#1B4F72',
    'secondary': '#2E86C1',
    'accent': '#E74C3C',
    'success': '#27AE60',
    'warning': '#F39C12',
    'muted': '#95A5A6',
}
PALETTE = ['#1B4F72', '#2E86C1', '#3498DB', '#E74C3C', '#27AE60', '#F39C12']
REGION_COLORS = {'North': '#E74C3C', 'South': '#2E86C1', 'East': '#27AE60', 'West': '#F39C12'}

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
RESULTS_DIR = os.path.join(BASE_DIR, 'results')
os.makedirs(RESULTS_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, 'medinova.db')


# =============================================================================
# 1. DATA LOADING & DATABASE CREATION
# =============================================================================
print("=" * 70)
print("SECTION 1: Data Loading & Database Setup")
print("=" * 70)

# Load CSVs
doctors = pd.read_csv(os.path.join(DATA_DIR, 'doctors.csv'))
products = pd.read_csv(os.path.join(DATA_DIR, 'products.csv'))
sales_reps = pd.read_csv(os.path.join(DATA_DIR, 'sales_reps.csv'))
sales = pd.read_csv(os.path.join(DATA_DIR, 'sales.csv'))
calls = pd.read_csv(os.path.join(DATA_DIR, 'calls.csv'))

# Convert dates
sales['date'] = pd.to_datetime(sales['date'])
calls['date'] = pd.to_datetime(calls['date'])
sales_reps['hire_date'] = pd.to_datetime(sales_reps['hire_date'])

print(f"Doctors:    {doctors.shape[0]:>8,} rows x {doctors.shape[1]} cols")
print(f"Products:   {products.shape[0]:>8,} rows x {products.shape[1]} cols")
print(f"Sales Reps: {sales_reps.shape[0]:>8,} rows x {sales_reps.shape[1]} cols")
print(f"Sales:      {sales.shape[0]:>8,} rows x {sales.shape[1]} cols")
print(f"Calls:      {calls.shape[0]:>8,} rows x {calls.shape[1]} cols")

# Create SQLite database for SQL queries
conn = sqlite3.connect(DB_PATH)
doctors.to_sql('doctors', conn, if_exists='replace', index=False)
products.to_sql('products', conn, if_exists='replace', index=False)
sales_reps.to_sql('sales_reps', conn, if_exists='replace', index=False)
sales.to_sql('sales', conn, if_exists='replace', index=False)
calls.to_sql('calls', conn, if_exists='replace', index=False)
print(f"\nSQLite database created: {DB_PATH}")

# Data quality check
print("\n--- Data Quality Check ---")
for name, df in [('doctors', doctors), ('products', products),
                  ('sales_reps', sales_reps), ('sales', sales), ('calls', calls)]:
    nulls = df.isnull().sum().sum()
    dupes = df.duplicated().sum()
    print(f"  {name:12s}: {nulls} nulls, {dupes} duplicate rows")


# =============================================================================
# 2. EXECUTIVE SUMMARY KPIs
# =============================================================================
print("\n" + "=" * 70)
print("SECTION 2: Executive Summary KPIs")
print("=" * 70)

total_revenue = sales['net_revenue'].sum()
total_gross = sales['gross_revenue'].sum()
total_units = sales['units'].sum()
total_transactions = len(sales)
unique_physicians = sales['doctor_id'].nunique()
active_reps = sales['rep_id'].nunique()
avg_order_value = total_revenue / total_transactions
total_discount = sales['discount_amount'].sum()

print(f"""
  Total Net Revenue:        Rs. {total_revenue:>15,.0f}
  Total Gross Revenue:      Rs. {total_gross:>15,.0f}
  Total Discount Given:     Rs. {total_discount:>15,.0f}
  Effective Discount Rate:      {total_discount/total_gross*100:>10.1f}%
  Total Units Sold:             {total_units:>10,}
  Total Transactions:           {total_transactions:>10,}
  Unique Physicians:            {unique_physicians:>10,}
  Active Sales Reps:            {active_reps:>10,}
  Avg Order Value:          Rs. {avg_order_value:>15,.0f}
  Revenue per Physician:    Rs. {total_revenue/unique_physicians:>15,.0f}
  Revenue per Rep:          Rs. {total_revenue/active_reps:>15,.0f}
""")


# =============================================================================
# 3. PRODUCT PERFORMANCE ANALYSIS
# =============================================================================
print("=" * 70)
print("SECTION 3: Product Performance Analysis")
print("=" * 70)

product_perf = sales.merge(products, on='drug_id').groupby(['drug_id', 'drug_name', 'category']).agg(
    transactions=('sale_id', 'count'),
    units_sold=('units', 'sum'),
    gross_revenue=('gross_revenue', 'sum'),
    net_revenue=('net_revenue', 'sum'),
    avg_discount=('discount_pct', 'mean'),
).reset_index()
product_perf['revenue_share'] = product_perf['net_revenue'] / product_perf['net_revenue'].sum() * 100
product_perf = product_perf.sort_values('net_revenue', ascending=False)

print("\nProduct Performance Summary:")
print(product_perf[['drug_name', 'category', 'transactions', 'units_sold',
                      'net_revenue', 'revenue_share']].to_string(index=False))

# --- Chart: Revenue by Product ---
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Bar chart
bars = axes[0].barh(product_perf['drug_name'], product_perf['net_revenue'] / 1e6,
                     color=PALETTE[:5], edgecolor='white', height=0.5)
axes[0].set_xlabel('Net Revenue (Rs. Millions)')
axes[0].set_title('Revenue by Product')
axes[0].invert_yaxis()
for bar, val in zip(bars, product_perf['net_revenue']):
    axes[0].text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                 f'Rs. {val/1e6:.1f}M', va='center', fontsize=10)

# Pie chart
axes[1].pie(product_perf['revenue_share'], labels=product_perf['drug_name'],
            autopct='%1.1f%%', colors=PALETTE[:5], startangle=90,
            wedgeprops={'edgecolor': 'white', 'linewidth': 2})
axes[1].set_title('Revenue Share by Product')

plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, '01_product_performance.png'), bbox_inches='tight')
plt.close()
print("\n  >> Saved: results/01_product_performance.png")


# =============================================================================
# 4. REGIONAL SALES ANALYSIS
# =============================================================================
print("\n" + "=" * 70)
print("SECTION 4: Regional Sales Analysis")
print("=" * 70)

regional = sales.groupby('region').agg(
    physicians=('doctor_id', 'nunique'),
    reps=('rep_id', 'nunique'),
    transactions=('sale_id', 'count'),
    units=('units', 'sum'),
    net_revenue=('net_revenue', 'sum'),
).reset_index()
regional['rev_per_physician'] = regional['net_revenue'] / regional['physicians']
regional['rev_per_rep'] = regional['net_revenue'] / regional['reps']
regional = regional.sort_values('net_revenue', ascending=False)

print("\nRegional Performance:")
print(regional.to_string(index=False))

# --- Chart: Regional comparison ---
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

colors_list = [REGION_COLORS[r] for r in regional['region']]

axes[0].bar(regional['region'], regional['net_revenue'] / 1e6, color=colors_list, edgecolor='white')
axes[0].set_title('Total Revenue by Region')
axes[0].set_ylabel('Revenue (Rs. Millions)')
for i, (r, v) in enumerate(zip(regional['region'], regional['net_revenue'])):
    axes[0].text(i, v/1e6 + 0.5, f'Rs. {v/1e6:.1f}M', ha='center', fontweight='bold', fontsize=9)

axes[1].bar(regional['region'], regional['rev_per_physician'] / 1e3, color=colors_list, edgecolor='white')
axes[1].set_title('Revenue per Physician')
axes[1].set_ylabel('Rs. (Thousands)')

axes[2].bar(regional['region'], regional['rev_per_rep'] / 1e6, color=colors_list, edgecolor='white')
axes[2].set_title('Revenue per Rep')
axes[2].set_ylabel('Rs. (Millions)')

plt.suptitle('Regional Performance Comparison', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, '02_regional_analysis.png'), bbox_inches='tight')
plt.close()
print("  >> Saved: results/02_regional_analysis.png")


# =============================================================================
# 5. MONTHLY TREND ANALYSIS
# =============================================================================
print("\n" + "=" * 70)
print("SECTION 5: Monthly Revenue Trend Analysis")
print("=" * 70)

monthly = sales.groupby(sales['date'].dt.to_period('M')).agg(
    transactions=('sale_id', 'count'),
    units=('units', 'sum'),
    net_revenue=('net_revenue', 'sum'),
).reset_index()
monthly['date'] = monthly['date'].astype(str)
monthly['growth_pct'] = monthly['net_revenue'].pct_change() * 100

print("\nMonthly Revenue Trend (last 6 months):")
print(monthly.tail(6)[['date', 'transactions', 'net_revenue', 'growth_pct']].to_string(index=False))

# --- Chart: Monthly trend ---
fig, ax1 = plt.subplots(figsize=(14, 5))

x = range(len(monthly))
ax1.fill_between(x, monthly['net_revenue'] / 1e6, alpha=0.15, color=COLORS['primary'])
ax1.plot(x, monthly['net_revenue'] / 1e6, color=COLORS['primary'], linewidth=2.5, marker='o', markersize=5)
ax1.set_xlabel('Month')
ax1.set_ylabel('Net Revenue (Rs. Millions)', color=COLORS['primary'])
ax1.set_xticks(x)
ax1.set_xticklabels(monthly['date'], rotation=45, ha='right', fontsize=8)

ax2 = ax1.twinx()
colors_growth = ['#27AE60' if v >= 0 else '#E74C3C' for v in monthly['growth_pct'].fillna(0)]
ax2.bar(x, monthly['growth_pct'].fillna(0), alpha=0.3, color=colors_growth, width=0.4)
ax2.set_ylabel('MoM Growth %', color=COLORS['muted'])
ax2.axhline(y=0, color='gray', linestyle='--', alpha=0.3)

plt.title('Monthly Revenue Trend & Growth Rate', fontweight='bold', fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, '03_monthly_trend.png'), bbox_inches='tight')
plt.close()
print("  >> Saved: results/03_monthly_trend.png")

# Regional monthly breakdown
fig, ax = plt.subplots(figsize=(14, 5))
for region in ['North', 'South', 'East', 'West']:
    region_monthly = sales[sales['region'] == region].groupby(
        sales[sales['region'] == region]['date'].dt.to_period('M')
    )['net_revenue'].sum().reset_index()
    region_monthly['date'] = region_monthly['date'].astype(str)
    ax.plot(region_monthly['date'], region_monthly['net_revenue'] / 1e6,
            label=region, color=REGION_COLORS[region], linewidth=2, marker='o', markersize=3)

ax.set_xlabel('Month')
ax.set_ylabel('Net Revenue (Rs. Millions)')
ax.set_title('Regional Revenue Trends Over Time', fontweight='bold')
ax.legend(title='Region', frameon=True, fancybox=True)
plt.xticks(rotation=45, ha='right', fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, '04_regional_trends.png'), bbox_inches='tight')
plt.close()
print("  >> Saved: results/04_regional_trends.png")


# =============================================================================
# 6. PHYSICIAN SEGMENTATION (RFM ANALYSIS)
# =============================================================================
print("\n" + "=" * 70)
print("SECTION 6: Physician Segmentation (RFM Analysis)")
print("=" * 70)

reference_date = pd.Timestamp('2026-08-31')

physician_rfm = sales.groupby('doctor_id').agg(
    recency=('date', lambda x: (reference_date - x.max()).days),
    frequency=('sale_id', 'count'),
    monetary=('net_revenue', 'sum'),
).reset_index()

# RFM scoring (1-4 scale using quartiles)
physician_rfm['R_score'] = pd.qcut(physician_rfm['recency'], 4, labels=[4, 3, 2, 1]).astype(int)
physician_rfm['F_score'] = pd.qcut(physician_rfm['frequency'].rank(method='first'), 4, labels=[1, 2, 3, 4]).astype(int)
physician_rfm['M_score'] = pd.qcut(physician_rfm['monetary'].rank(method='first'), 4, labels=[1, 2, 3, 4]).astype(int)
physician_rfm['RFM_total'] = physician_rfm['R_score'] + physician_rfm['F_score'] + physician_rfm['M_score']

# Tier assignment
def assign_tier(score):
    if score >= 10: return 'Platinum'
    elif score >= 7: return 'Gold'
    elif score >= 4: return 'Silver'
    else: return 'Bronze'

physician_rfm['tier'] = physician_rfm['RFM_total'].apply(assign_tier)

# Merge with doctor info
physician_rfm = physician_rfm.merge(doctors[['doctor_id', 'doctor_name', 'specialty', 'region', 'city']], on='doctor_id')

# Summary
tier_summary = physician_rfm.groupby('tier').agg(
    count=('doctor_id', 'count'),
    total_revenue=('monetary', 'sum'),
    avg_revenue=('monetary', 'mean'),
    avg_orders=('frequency', 'mean'),
).reset_index()
tier_order = {'Platinum': 0, 'Gold': 1, 'Silver': 2, 'Bronze': 3}
tier_summary['sort'] = tier_summary['tier'].map(tier_order)
tier_summary = tier_summary.sort_values('sort').drop('sort', axis=1)
tier_summary['pct_of_physicians'] = tier_summary['count'] / tier_summary['count'].sum() * 100
tier_summary['pct_of_revenue'] = tier_summary['total_revenue'] / tier_summary['total_revenue'].sum() * 100

print("\nPhysician Tier Distribution:")
print(tier_summary.to_string(index=False))

# Key insight
platinum = tier_summary[tier_summary['tier'] == 'Platinum']
if not platinum.empty:
    print(f"\n  >> KEY INSIGHT: Platinum physicians ({platinum['pct_of_physicians'].values[0]:.1f}% of base) "
          f"generate {platinum['pct_of_revenue'].values[0]:.1f}% of total revenue.")

# --- Chart: Segmentation ---
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

tier_colors = {'Platinum': '#1B4F72', 'Gold': '#F39C12', 'Silver': '#95A5A6', 'Bronze': '#D35400'}

# Count by tier
axes[0].bar(tier_summary['tier'], tier_summary['count'],
            color=[tier_colors[t] for t in tier_summary['tier']], edgecolor='white')
axes[0].set_title('Physician Count by Tier')
axes[0].set_ylabel('Number of Physicians')
for i, (t, c) in enumerate(zip(tier_summary['tier'], tier_summary['count'])):
    axes[0].text(i, c + 3, str(c), ha='center', fontweight='bold')

# Revenue by tier
axes[1].bar(tier_summary['tier'], tier_summary['total_revenue'] / 1e6,
            color=[tier_colors[t] for t in tier_summary['tier']], edgecolor='white')
axes[1].set_title('Total Revenue by Tier')
axes[1].set_ylabel('Revenue (Rs. Millions)')

# Revenue per physician by tier
axes[2].bar(tier_summary['tier'], tier_summary['avg_revenue'] / 1e3,
            color=[tier_colors[t] for t in tier_summary['tier']], edgecolor='white')
axes[2].set_title('Avg Revenue per Physician')
axes[2].set_ylabel('Revenue (Rs. Thousands)')

plt.suptitle('Physician Segmentation - RFM Analysis', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, '05_physician_segmentation.png'), bbox_inches='tight')
plt.close()
print("  >> Saved: results/05_physician_segmentation.png")

# Specialty x Tier heatmap
spec_tier = physician_rfm.groupby(['specialty', 'tier']).agg(
    count=('doctor_id', 'count'),
    revenue=('monetary', 'sum'),
).reset_index()
pivot = spec_tier.pivot_table(values='count', index='specialty', columns='tier', fill_value=0)
pivot = pivot.reindex(columns=['Platinum', 'Gold', 'Silver', 'Bronze']).fillna(0).astype(int)

fig, ax = plt.subplots(figsize=(10, 6))
sns.heatmap(pivot, annot=True, fmt='d', cmap='YlOrRd', linewidths=0.5,
            cbar_kws={'label': 'Physician Count'}, ax=ax)
ax.set_title('Physician Tier Distribution by Specialty', fontweight='bold')
ax.set_xlabel('Tier')
ax.set_ylabel('Specialty')
plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, '06_specialty_tier_heatmap.png'), bbox_inches='tight')
plt.close()
print("  >> Saved: results/06_specialty_tier_heatmap.png")


# =============================================================================
# 7. SALES REP PERFORMANCE & CALL PLANNING
# =============================================================================
print("\n" + "=" * 70)
print("SECTION 7: Sales Rep Performance & Call Planning")
print("=" * 70)

# Rep scorecard
rep_revenue = sales.groupby('rep_id').agg(
    total_revenue=('net_revenue', 'sum'),
    transactions=('sale_id', 'count'),
    physicians=('doctor_id', 'nunique'),
).reset_index()

rep_calls_df = calls.groupby('rep_id').agg(
    total_calls=('call_id', 'count'),
    positive_calls=('outcome', lambda x: (x == 'Positive').sum()),
    avg_duration=('duration_minutes', 'mean'),
).reset_index()
rep_calls_df['positive_rate'] = rep_calls_df['positive_calls'] / rep_calls_df['total_calls'] * 100

rep_scorecard = sales_reps.merge(rep_revenue, on='rep_id', how='left').merge(rep_calls_df, on='rep_id', how='left')
rep_scorecard['achievement_pct'] = rep_scorecard['total_revenue'] / rep_scorecard['annual_target'] * 100
rep_scorecard['revenue_per_call'] = rep_scorecard['total_revenue'] / rep_scorecard['total_calls']
rep_scorecard['revenue_per_physician'] = rep_scorecard['total_revenue'] / rep_scorecard['physicians']

rep_scorecard['status'] = rep_scorecard['achievement_pct'].apply(
    lambda x: 'Exceeded' if x >= 100 else ('On Track' if x >= 80 else ('Below' if x >= 60 else 'Critical'))
)

print("\nTop 10 Sales Reps by Revenue:")
top_10 = rep_scorecard.nlargest(10, 'total_revenue')[
    ['rep_name', 'region', 'total_revenue', 'achievement_pct', 'total_calls', 'positive_rate', 'status']
]
print(top_10.to_string(index=False))

print("\nPerformance Distribution:")
print(rep_scorecard['status'].value_counts().to_string())

# --- Chart: Rep performance ---
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Achievement vs target
rep_sorted = rep_scorecard.sort_values('achievement_pct', ascending=True).tail(15)
colors_status = rep_sorted['achievement_pct'].apply(
    lambda x: '#27AE60' if x >= 100 else ('#F39C12' if x >= 80 else '#E74C3C')
)
axes[0].barh(rep_sorted['rep_name'], rep_sorted['achievement_pct'],
             color=colors_status.values, edgecolor='white', height=0.6)
axes[0].axvline(x=100, color='#333', linestyle='--', alpha=0.6, label='Target (100%)')
axes[0].set_xlabel('Target Achievement %')
axes[0].set_title('Top 15 Reps - Target Achievement')
axes[0].legend()

# Revenue per call (efficiency)
rep_eff = rep_scorecard.nlargest(15, 'revenue_per_call')
axes[1].barh(rep_eff['rep_name'], rep_eff['revenue_per_call'] / 1e3,
             color=COLORS['secondary'], edgecolor='white', height=0.6)
axes[1].set_xlabel('Revenue per Call (Rs. Thousands)')
axes[1].set_title('Top 15 Reps - Sales Efficiency')

plt.suptitle('Sales Representative Performance Analysis', fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, '07_rep_performance.png'), bbox_inches='tight')
plt.close()
print("  >> Saved: results/07_rep_performance.png")

# Call outcome distribution
fig, ax = plt.subplots(figsize=(8, 5))
outcome_dist = calls['outcome'].value_counts()
ax.pie(outcome_dist.values, labels=outcome_dist.index, autopct='%1.1f%%',
       colors=[COLORS['success'], COLORS['secondary'], COLORS['accent'], COLORS['muted']],
       wedgeprops={'edgecolor': 'white', 'linewidth': 2}, startangle=90)
ax.set_title('Call Outcome Distribution', fontweight='bold', fontsize=14)
plt.tight_layout()
plt.savefig(os.path.join(RESULTS_DIR, '08_call_outcomes.png'), bbox_inches='tight')
plt.close()
print("  >> Saved: results/08_call_outcomes.png")


# =============================================================================
# 8. KEY FINDINGS & RECOMMENDATIONS
# =============================================================================
print("\n" + "=" * 70)
print("SECTION 8: Key Findings & Business Recommendations")
print("=" * 70)

# Top product
top_product = product_perf.iloc[0]
# Top region
top_region = regional.iloc[0]
# Underperforming reps
critical_reps = rep_scorecard[rep_scorecard['status'] == 'Critical']

print(f"""
KEY FINDINGS
============

1. PRODUCT PERFORMANCE
   - {top_product['drug_name']} is the top revenue driver ({top_product['revenue_share']:.1f}% share)
   - OncoShield has highest unit price (Rs. 8,500) but limited reach (oncology only)
   - GlucoStable has highest transaction volume - strong mass-market positioning

2. REGIONAL PERFORMANCE
   - {top_region['region']} leads with Rs. {top_region['net_revenue']/1e6:.1f}M in revenue
   - Revenue per physician varies significantly across regions
   - East region shows lowest absolute revenue - potential growth territory

3. PHYSICIAN SEGMENTATION
   - Platinum physicians ({tier_summary[tier_summary['tier']=='Platinum']['pct_of_physicians'].values[0]:.0f}% of base) 
     contribute {tier_summary[tier_summary['tier']=='Platinum']['pct_of_revenue'].values[0]:.0f}% of revenue
   - Significant opportunity in upgrading Gold physicians to Platinum
   - Cardiologists and General Physicians dominate the high-value tiers

4. SALES FORCE
   - {len(critical_reps)} reps are in Critical status (< 60% target achievement)
   - Average positive call rate: {rep_calls_df['positive_rate'].mean():.1f}%
   - Revenue per call varies 3-5x across reps - coaching opportunity

RECOMMENDATIONS
===============

1. CALL PLANNING
   - Implement tiered call frequency: Platinum (weekly) > Gold (bi-weekly) > Silver (monthly)
   - Redirect calls from Bronze physicians to high-potential Gold physicians
   - Focus on converting Neutral call outcomes to Positive through better detailing

2. TERRITORY OPTIMIZATION
   - Investigate East region's underperformance - potential need for more reps
   - Cross-sell CardioMax and GlucoStable to General Physicians (overlapping target)
   - Expand OncoShield reach to Pulmonologists (adjacent specialty)

3. INCENTIVE COMPENSATION
   - Reward top-performing reps with accelerated incentives above 120% achievement
   - Create special incentives for reps who convert Gold physicians to Platinum
   - Link 20% of incentive to call quality metrics (positive rate, duration)

4. GROWTH OPPORTUNITIES
   - Target high-revenue, low-engagement physicians for increased call frequency
   - Focus new physician acquisition in Cardiology and Endocrinology
   - Seasonal inventory planning: Q3/Q4 show higher demand patterns
""")


# =============================================================================
# EXPORT SUMMARY DATA FOR POWER BI / EXCEL
# =============================================================================
print("=" * 70)
print("Exporting analysis data for Power BI / Excel...")
print("=" * 70)

# Export key analysis results
product_perf.to_csv(os.path.join(RESULTS_DIR, 'product_performance.csv'), index=False)
regional.to_csv(os.path.join(RESULTS_DIR, 'regional_performance.csv'), index=False)
monthly.to_csv(os.path.join(RESULTS_DIR, 'monthly_trends.csv'), index=False)
physician_rfm.to_csv(os.path.join(RESULTS_DIR, 'physician_segmentation.csv'), index=False)
tier_summary.to_csv(os.path.join(RESULTS_DIR, 'tier_summary.csv'), index=False)
rep_scorecard.to_csv(os.path.join(RESULTS_DIR, 'rep_scorecard.csv'), index=False)

print("  [OK] product_performance.csv")
print("  [OK] regional_performance.csv")
print("  [OK] monthly_trends.csv")
print("  [OK] physician_segmentation.csv")
print("  [OK] tier_summary.csv")
print("  [OK] rep_scorecard.csv")

# Close DB connection
conn.close()

print(f"\n{'=' * 70}")
print("ANALYSIS COMPLETE")
print(f"Results saved to: {RESULTS_DIR}")
print(f"Database saved to: {DB_PATH}")
print(f"{'=' * 70}")
