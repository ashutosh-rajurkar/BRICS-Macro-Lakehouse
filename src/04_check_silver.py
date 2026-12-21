import pandas as pd

print("=== SILVER LAYER VERIFICATION ===")

# Read the cleaned Silver Parquet file
df = pd.read_parquet("data/silver/brics_silver.parquet")

print(f"Total rows: {len(df)}")
print(f"Total columns: {len(df.columns)}")
print(f"Columns: {list(df.columns)}\n")

print("=== ROW COUNT BY BLOC TIER ===")
print(df["bloc_tier"].value_counts(), "\n")

print("=== ROW COUNT BY INDICATOR ===")
print(df["indicator_name"].value_counts(), "\n")

print("=== MISSING VALUES CHECK ===")
print(df.isna().sum())

print("\n=== SAMPLE ROWS (First 5) ===")
print(df.head(5))