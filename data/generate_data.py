"""
MediNova Pharmaceuticals — Synthetic Commercial Data Generator
Generates realistic pharmaceutical sales data for Business Analytics project.

Tables generated:
  - doctors.csv       (~500 physicians across specialties and regions)
  - products.csv      (5 pharmaceutical products)
  - sales_reps.csv    (~40 sales representatives)
  - calls.csv         (~15,000 sales call records)
  - sales.csv         (~25,000 transactional sales records)

Author: Prithvi Rajkumar
"""

import random
import csv
import os
from datetime import datetime, timedelta

random.seed(42)  # Reproducibility

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# =============================================================================
# CONFIGURATION
# =============================================================================

REGIONS = {
    "North": ["Delhi", "Lucknow", "Jaipur", "Chandigarh", "Dehradun"],
    "South": ["Bangalore", "Chennai", "Hyderabad", "Kochi", "Coimbatore"],
    "West":  ["Mumbai", "Pune", "Ahmedabad", "Surat", "Nagpur"],
    "East":  ["Kolkata", "Patna", "Bhubaneswar", "Guwahati", "Ranchi"],
}

SPECIALTIES = [
    "Cardiologist", "Oncologist", "Neurologist", "General Physician",
    "Endocrinologist", "Pulmonologist", "Orthopedic", "Dermatologist",
    "Gastroenterologist", "Psychiatrist",
]

# Specialty distribution weights (some specialties are more common)
SPECIALTY_WEIGHTS = [12, 8, 8, 25, 7, 7, 10, 8, 8, 7]

PRODUCTS = [
    {
        "drug_id": "DR01", "drug_name": "CardioMax",
        "category": "Cardiology", "unit_price": 3200,
        "target_specialties": ["Cardiologist", "General Physician", "Endocrinologist"],
    },
    {
        "drug_id": "DR02", "drug_name": "NeuroZen",
        "category": "Neurology", "unit_price": 2800,
        "target_specialties": ["Neurologist", "Psychiatrist", "General Physician"],
    },
    {
        "drug_id": "DR03", "drug_name": "OncoShield",
        "category": "Oncology", "unit_price": 8500,
        "target_specialties": ["Oncologist", "Pulmonologist"],
    },
    {
        "drug_id": "DR04", "drug_name": "GlucoStable",
        "category": "Endocrinology", "unit_price": 1800,
        "target_specialties": ["Endocrinologist", "General Physician", "Cardiologist"],
    },
    {
        "drug_id": "DR05", "drug_name": "PulmoRelief",
        "category": "Pulmonology", "unit_price": 2200,
        "target_specialties": ["Pulmonologist", "General Physician", "Orthopedic"],
    },
]

CALL_OUTCOMES = ["Positive", "Neutral", "Negative", "No Contact"]
CALL_OUTCOME_WEIGHTS = [35, 30, 15, 20]

SEGMENTS = ["A", "B", "C"]  # High, Medium, Low value

# Date range: Jan 2025 – Aug 2026
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2026, 8, 31)

# Seasonal multipliers (month index 1-12)
SEASONAL_FACTORS = {
    1: 0.85, 2: 0.90, 3: 1.05, 4: 1.10, 5: 1.00, 6: 0.95,
    7: 0.88, 8: 0.92, 9: 1.08, 10: 1.15, 11: 1.12, 12: 1.00,
}


# =============================================================================
# GENERATE DOCTORS
# =============================================================================
def generate_doctors(n=500):
    doctors = []
    for i in range(1, n + 1):
        region = random.choice(list(REGIONS.keys()))
        city = random.choice(REGIONS[region])
        specialty = random.choices(SPECIALTIES, weights=SPECIALTY_WEIGHTS, k=1)[0]
        segment = random.choices(SEGMENTS, weights=[20, 40, 40], k=1)[0]
        experience = random.randint(2, 35)
        monthly_patients = random.randint(80, 600)

        doctors.append({
            "doctor_id": f"D{i:04d}",
            "doctor_name": f"Dr. {random.choice(['Sharma', 'Patel', 'Reddy', 'Kumar', 'Singh', 'Gupta', 'Nair', 'Das', 'Mehta', 'Rao', 'Joshi', 'Iyer', 'Chopra', 'Bhat', 'Verma', 'Mishra', 'Banerjee', 'Pillai', 'Shah', 'Saxena'])} {random.choice(['A', 'B', 'C', 'D', 'E', 'K', 'M', 'N', 'P', 'R', 'S', 'V'])}.",
            "specialty": specialty,
            "city": city,
            "region": region,
            "segment": segment,
            "experience_years": experience,
            "avg_monthly_patients": monthly_patients,
        })
    return doctors


# =============================================================================
# GENERATE SALES REPS
# =============================================================================
def generate_sales_reps(n=40):
    reps = []
    rep_names = [
        "Arjun Mehta", "Priya Sharma", "Rohan Patel", "Sneha Reddy",
        "Vikram Singh", "Ananya Das", "Karthik Nair", "Meera Iyer",
        "Rahul Gupta", "Divya Joshi", "Aditya Rao", "Pooja Verma",
        "Nikhil Chopra", "Shreya Banerjee", "Amit Kumar", "Kavita Shah",
        "Sanjay Mishra", "Rashmi Pillai", "Deepak Saxena", "Tanvi Bhat",
        "Manish Tiwari", "Sunita Pandey", "Rajesh Malhotra", "Nisha Kapoor",
        "Suresh Venkat", "Aparna Hegde", "Vijay Thakur", "Geeta Kulkarni",
        "Harish Menon", "Lakshmi Subramanian", "Ravi Agarwal", "Sonia Dutta",
        "Prakash Naidu", "Bhavna Chauhan", "Mohan Srinivasan", "Rekha Goyal",
        "Ashok Deshmukh", "Pallavi Jain", "Dinesh Rathore", "Isha Choudhary",
    ]

    regions_list = list(REGIONS.keys())
    for i in range(1, n + 1):
        region = regions_list[(i - 1) % len(regions_list)]
        experience = random.randint(1, 12)
        # Target based on experience and region
        base_target = random.randint(1500000, 3500000)
        target = int(base_target * (1 + experience * 0.05))

        reps.append({
            "rep_id": f"R{i:03d}",
            "rep_name": rep_names[i - 1] if i <= len(rep_names) else f"Rep {i}",
            "region": region,
            "experience_years": experience,
            "annual_target": target,
            "hire_date": (START_DATE - timedelta(days=experience * 365 + random.randint(0, 180))).strftime("%Y-%m-%d"),
        })
    return reps


# =============================================================================
# GENERATE SALES
# =============================================================================
def generate_sales(doctors, reps, products, n=25000):
    sales = []
    product_map = {p["drug_id"]: p for p in products}

    # Assign doctors to reps (by region)
    region_reps = {}
    for r in reps:
        region_reps.setdefault(r["region"], []).append(r["rep_id"])

    region_doctors = {}
    for d in doctors:
        region_doctors.setdefault(d["region"], []).append(d)

    total_days = (END_DATE - START_DATE).days

    for i in range(1, n + 1):
        # Random date
        day_offset = random.randint(0, total_days)
        sale_date = START_DATE + timedelta(days=day_offset)
        month = sale_date.month
        seasonal = SEASONAL_FACTORS.get(month, 1.0)

        # Pick region, then doctor from that region
        region = random.choice(list(REGIONS.keys()))
        if not region_doctors.get(region):
            continue
        doctor = random.choice(region_doctors[region])

        # Pick product — weighted toward specialty-aligned drugs
        aligned_products = [p for p in products if doctor["specialty"] in p["target_specialties"]]
        if aligned_products and random.random() < 0.75:
            product = random.choice(aligned_products)
        else:
            product = random.choice(products)

        # Pick rep from same region
        rep_id = random.choice(region_reps.get(region, [reps[0]["rep_id"]]))

        # Units — influenced by segment, seasonal, and product category
        segment_mult = {"A": 1.8, "B": 1.0, "C": 0.5}[doctor["segment"]]
        base_units = random.randint(5, 60)
        units = max(1, int(base_units * segment_mult * seasonal))

        # Revenue
        revenue = units * product["unit_price"]

        # Discount (segment A gets less discount, C gets more)
        discount_pct = random.choices(
            [0, 5, 10, 15, 20],
            weights={
                "A": [50, 30, 15, 5, 0],
                "B": [30, 30, 25, 10, 5],
                "C": [10, 20, 30, 25, 15],
            }[doctor["segment"]],
            k=1,
        )[0]
        discount_amount = int(revenue * discount_pct / 100)
        net_revenue = revenue - discount_amount

        sales.append({
            "sale_id": f"S{i:06d}",
            "date": sale_date.strftime("%Y-%m-%d"),
            "month": sale_date.strftime("%Y-%m"),
            "quarter": f"Q{(sale_date.month - 1) // 3 + 1}",
            "doctor_id": doctor["doctor_id"],
            "drug_id": product["drug_id"],
            "rep_id": rep_id,
            "units": units,
            "unit_price": product["unit_price"],
            "gross_revenue": revenue,
            "discount_pct": discount_pct,
            "discount_amount": discount_amount,
            "net_revenue": net_revenue,
            "region": region,
        })

    # Sort by date
    sales.sort(key=lambda x: x["date"])
    # Re-index
    for idx, s in enumerate(sales, 1):
        s["sale_id"] = f"S{idx:06d}"

    return sales


# =============================================================================
# GENERATE CALLS
# =============================================================================
def generate_calls(doctors, reps, n=15000):
    calls = []
    region_reps = {}
    for r in reps:
        region_reps.setdefault(r["region"], []).append(r["rep_id"])

    region_doctors = {}
    for d in doctors:
        region_doctors.setdefault(d["region"], []).append(d["doctor_id"])

    total_days = (END_DATE - START_DATE).days

    for i in range(1, n + 1):
        day_offset = random.randint(0, total_days)
        call_date = START_DATE + timedelta(days=day_offset)

        # Skip weekends for realism
        if call_date.weekday() >= 5:
            call_date += timedelta(days=(7 - call_date.weekday()))

        region = random.choice(list(REGIONS.keys()))
        rep_id = random.choice(region_reps.get(region, [reps[0]["rep_id"]]))
        doctor_id = random.choice(region_doctors.get(region, [doctors[0]["doctor_id"]]))

        outcome = random.choices(CALL_OUTCOMES, weights=CALL_OUTCOME_WEIGHTS, k=1)[0]
        duration_mins = random.randint(5, 45) if outcome != "No Contact" else 0
        products_discussed = random.randint(1, 3) if outcome != "No Contact" else 0

        calls.append({
            "call_id": f"C{i:06d}",
            "date": call_date.strftime("%Y-%m-%d"),
            "rep_id": rep_id,
            "doctor_id": doctor_id,
            "outcome": outcome,
            "duration_minutes": duration_mins,
            "products_discussed": products_discussed,
            "region": region,
        })

    calls.sort(key=lambda x: x["date"])
    for idx, c in enumerate(calls, 1):
        c["call_id"] = f"C{idx:06d}"

    return calls


# =============================================================================
# WRITE CSV
# =============================================================================
def write_csv(filename, data, fieldnames):
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"  [OK] {filename}: {len(data):,} rows")
    return filepath


# =============================================================================
# MAIN
# =============================================================================
def main():
    print("=" * 60)
    print("MediNova Pharmaceuticals — Data Generation")
    print("=" * 60)
    print()

    print("Generating doctors...")
    doctors = generate_doctors(500)

    print("Generating sales representatives...")
    reps = generate_sales_reps(40)

    print("Generating products...")
    products = PRODUCTS

    print("Generating sales transactions...")
    sales = generate_sales(doctors, reps, products, 25000)

    print("Generating call records...")
    calls = generate_calls(doctors, reps, 15000)

    print()
    print("Writing CSV files...")

    write_csv("doctors.csv", doctors,
              ["doctor_id", "doctor_name", "specialty", "city", "region",
               "segment", "experience_years", "avg_monthly_patients"])

    write_csv("products.csv", [
        {"drug_id": p["drug_id"], "drug_name": p["drug_name"],
         "category": p["category"], "unit_price": p["unit_price"]}
        for p in products
    ], ["drug_id", "drug_name", "category", "unit_price"])

    write_csv("sales_reps.csv", reps,
              ["rep_id", "rep_name", "region", "experience_years",
               "annual_target", "hire_date"])

    write_csv("sales.csv", sales,
              ["sale_id", "date", "month", "quarter", "doctor_id", "drug_id",
               "rep_id", "units", "unit_price", "gross_revenue", "discount_pct",
               "discount_amount", "net_revenue", "region"])

    write_csv("calls.csv", calls,
              ["call_id", "date", "rep_id", "doctor_id", "outcome",
               "duration_minutes", "products_discussed", "region"])

    print()
    print("=" * 60)
    print("DATA GENERATION COMPLETE")
    print(f"  Doctors:    {len(doctors):>8,}")
    print(f"  Products:   {len(products):>8,}")
    print(f"  Sales Reps: {len(reps):>8,}")
    print(f"  Sales:      {len(sales):>8,}")
    print(f"  Calls:      {len(calls):>8,}")
    print(f"  Total rows: {len(doctors) + len(products) + len(reps) + len(sales) + len(calls):>8,}")
    print("=" * 60)


if __name__ == "__main__":
    main()
