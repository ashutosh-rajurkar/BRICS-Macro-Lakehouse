import glob
import os
import pandas as pd

bronze_files = sorted(glob.glob("data/bronze/world_bank/*.parquet"))

print("=== BRONZE LAYER DATA CHECK ===")
print(f"Total Parquet files found: {len(bronze_files)}\n")

for file_path in bronze_files:
    df = pd.read_parquet(file_path)
    name = os.path.basename(file_path)
    countries = df["country_iso"].nunique()
    min_year = df["year"].min()
    max_year = df["year"].max()
    null_vals = df["value"].isna().sum()
    print(f"File: {name}")
    print(f"  Rows: {len(df)} | Countries: {countries} | Years: {min_year}-{max_year} | Missing values: {null_vals}\n")

print("=== SAMPLE PREVIEW (First 5 rows of GDP) ===")
gdp_df = pd.read_parquet("data/bronze/world_bank/gdp_current_usd.parquet")
print(gdp_df.head(5))