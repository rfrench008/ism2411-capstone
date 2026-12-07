#ISM2411 Capstone — [Shipping & Delivery] Analysis
#Author: [Reece French]
#Date:   [12/6/2026]

#Business Questions:
 # 1. "Which carrier had the highest and lowest on - time delivery rate?"

 # 2. "Which carrier has the highest average freight cost per shipment?2"
  
 # 3. "Which warehouse has the highest average delivery delay in days?"

# AI disclouse: Ai was used to help reword senetnce structure to make it sound more acedemic and revise work once it was done.

from pathlib import Path

import pandas as pd

import matplotlib.pyplot as plt

# Create a folder for chart outputs
CHARTS_DIR = Path(__file__).resolve().parent / "charts"
CHARTS_DIR.mkdir(exist_ok=True)

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = Path(__file__).resolve().parent /"data" / "capstone_shipments.csv"   # ← your dataset's file
df = pd.read_csv(DATA_FILE)

print("Raw shape:", df.shape)
print(df.head())

print("\nColumn names:", df.columns.tolist())
df.info()

print("\nMissing values by column:")
print(df.isna().sum())
print("\nExact duplicate rows:", df.duplicated().sum())

print("\nCarrier labels:")
print(df["Carrier"].value_counts(dropna=False).to_string())

# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.

print("\nDescriptive statistics:") # Help identify impossible values, typos, and other data quality issues
print(df.describe())

# Standardize column names to prevent errors in the analysis.
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Convert shipping dates to a consistent format for accurate time-based analysis.
df["ship_date"] = pd.to_datetime(df["ship_date"],format="mixed", errors="coerce")

df = df.dropna(subset=["ship_date"])  # Drop rows with missing ship_date; can't analyze without it

# Convert finacial values to numbers to accuratel calculate reveneue and shipping costs.
df["order_value"] = df["order_value"].str.replace("$", "", regex=False)
df["order_value"] = df["order_value"].str.replace(",", "", regex=False).astype(float)

df["freight_cost"] = df["freight_cost"].str.replace("$", "", regex=False)
df["freight_cost"] = df["freight_cost"].str.replace(",", "", regex=False).astype(float)


# Remove impossible values that describe() reveals

# Reason: a quantity of 9999 is a placeholder someone typed, not a real order
df = df[df["units"] != 9999]

# Flag missing delivery times to avoid inaccurate delivery performance measurments.
df["missing_actual_days"] = df["actual_days"].isna()

# Correcting category misspellings and extra spaces to ensure accurate aggregation and analysis.
df["product_category"] = df["product_category"].str.strip().str.title()
df["product_category"] = df["product_category"].replace(
    {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
)

# Standardize carrier names to ensure accurate performance comparisons.
df["carrier"] = df["carrier"].str.strip().str.title()

# I'm correcting the typos and extra spaces to ensure accurate aggregation and analysis.
df["carrier"] = df["carrier"].str.replace(r"\s+", " ", regex=True)  # Replace multiple spaces with a single space
df["carrier"] = df["carrier"].replace({"Costal Express": "Coastal Express"})


print("\nCleaned carrier names:")
print(df["carrier"].value_counts())

# Fill missing warehouse with "Unknown" to preserve shipment records.(low %, aggregate impact minimal)
df["warehouse"] = df["warehouse"].fillna("Unknown")

# Remove duplicates records to prevent inflated revenue and shipment totals.
df = df.drop_duplicates()
print("Clean shape:", df.shape)
print("\nRemaining missing values:")
print(df.isna().sum())

print("\nNegative freight costs:")
print(df.loc[df["freight_cost"] < 0,
             ["carrier", "freight_cost", "order_value"]])

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["revenue"] = df["order_value"]
df["month"] = df["ship_date"].dt.month
df["quarter"] = df["ship_date"].dt.quarter

# Calculate delivery delay in days
df["delay_days"] = df["actual_days"] - df["promised_days"]

# Calculate whether the shipment were on time
df["on_time"] = df["actual_days"].le(df["promised_days"]).where(df["actual_days"].notna())

# Calculate freight cost as a percentage of order value
df["freight_pct"] = df["freight_cost"] / df["order_value"] * 100

# Retaining negative freight costs for analysis, but flagging them because they may represhent shipping credits.
# Of the 309 negative-cost shipments, 305 arrived late, 4 had missing delivery times.
#Exclude negative freight costs from the average freight cost comparison to avoid potential distortion.

df["negative_freight"] = df["freight_pct"] < 0

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nRevenue by warehouse:")
print(df.groupby("warehouse")["revenue"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# [Which shipping carrier has the highest on-time delivery rate?]
 
carrier_performance = df.groupby("carrier")["on_time"].mean() * 100

carrier_performance = carrier_performance.sort_values(ascending=False)

print("\nOn-time delivery rate by carrier:")
print(carrier_performance)

carrier_performance.astype(float).plot(kind="bar")
plt.title("On-Time Delivery Rate by Carrier")
plt.xlabel("Carrier")
plt.ylabel("On-Time Delivery Rate (%)")
plt.ylim(0, 100)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "carrier_performance.png", dpi=150, bbox_inches="tight")
plt.show()

# Finding: Coastal Express has the highest on-time delivery rate at 92.48%. Gulf Parcel had the lowest at 61.53%.


# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# [Which carrier has the highest average freight cost per shipment?]]

average_freight = df[df["freight_cost"] >=0].groupby("carrier")["freight_cost"].mean()

average_freight = average_freight.sort_values(ascending=False)

print("\nAverage freight cost by carrier:")
print(average_freight)

average_freight.plot(kind="bar")
plt.title("Average Freight Cost by Carrier")
plt.xlabel("Carrier")
plt.ylabel("Average Freight Cost ($)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "average_freight.png", dpi=150, bbox_inches="tight")
plt.show()

# Finding: After excluding negative freight costs, Coastal Express had the highest average freight cost at $89.19, while Gulf Parcel had the lowest at $50.39.

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# [Which warehouse has the highest average delivery delay in days?]

warehouse_delay = df.groupby("warehouse")["delay_days"].mean()
warehouse_delay = warehouse_delay.sort_values(ascending=False)

print("\nAverage delivery delay by warehouse:")
print(warehouse_delay)

warehouse_delay.plot(kind="bar")
plt.title("Average Delivery Delay by Warehouse")
plt.xlabel("Warehouse")
plt.ylabel("Average Delivery Delay (days)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "warehouse_delay.png", dpi=150, bbox_inches="tight")
plt.show()

#Finding: Dallas had the highest average delivery delay at 0.75 days. Atlanta had the lowest at 0.36 days.

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv(DATA_FILE.parent / "clean_data.csv", index=False)
