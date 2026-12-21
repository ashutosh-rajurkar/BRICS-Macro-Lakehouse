import os
import sys
import pandas as pd
from pyspark.sql import SparkSession

# Make sure PySpark uses the same Python VS Code is running
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

# Start a local PySpark session
spark = SparkSession.builder \
    .appName("BRICS_Gold_SparkSQL") \
    .master("local[2]") \
    .config("spark.driver.memory", "2g") \
    .config("spark.sql.shuffle.partitions", "4") \
    .getOrCreate()

print("=== GOLD LAYER: RUNNING SPARK SQL AGGREGATIONS ===")

# Load the cleaned Silver file via Pandas (avoids Windows winutils errors)
pdf_silver = pd.read_parquet("data/silver/brics_silver.parquet")
df_silver = spark.createDataFrame(pdf_silver)

# Register as a temporary SQL table so we can run Spark SQL queries
df_silver.createOrReplaceTempView("silver_brics")

# ---------------------------------------------------------
# GOLD TABLE 1: Bloc-Level Summary (BRICS-5 vs BRICS+ 2024)
# ---------------------------------------------------------
query_bloc_summary = """
SELECT
    year,
    bloc_tier,
    indicator_name,
    COUNT(DISTINCT country_iso) AS country_count,
    ROUND(AVG(value), 2)        AS avg_value,
    ROUND(SUM(value), 2)        AS total_value,
    ROUND(MIN(value), 2)        AS min_value,
    ROUND(MAX(value), 2)        AS max_value
FROM silver_brics
GROUP BY year, bloc_tier, indicator_name
ORDER BY year DESC, indicator_name, bloc_tier
"""
df_gold_bloc = spark.sql(query_bloc_summary)

# ---------------------------------------------------------
# GOLD TABLE 2: Country Wide Table (1 row per country-year)
# ---------------------------------------------------------
query_country_wide = """
SELECT
    country_iso,
    country_name,
    bloc_tier,
    year,
    MAX(CASE WHEN indicator_name = 'gdp_current_usd'      THEN value END) AS gdp_current_usd,
    MAX(CASE WHEN indicator_name = 'gdp_growth_pct'       THEN value END) AS gdp_growth_pct,
    MAX(CASE WHEN indicator_name = 'trade_pct_gdp'        THEN value END) AS trade_pct_gdp,
    MAX(CASE WHEN indicator_name = 'inflation_cpi_pct'    THEN value END) AS inflation_cpi_pct,
    MAX(CASE WHEN indicator_name = 'population_total'     THEN value END) AS population_total,
    MAX(CASE WHEN indicator_name = 'renewable_energy_pct' THEN value END) AS renewable_energy_pct
FROM silver_brics
GROUP BY country_iso, country_name, bloc_tier, year
ORDER BY year DESC, country_iso
"""
df_gold_wide = spark.sql(query_country_wide)

# Make sure gold folder exists and save both tables as Parquet
os.makedirs("data/gold", exist_ok=True)
df_gold_bloc.toPandas().to_parquet("data/gold/gold_bloc_summary.parquet", index=False)
df_gold_wide.toPandas().to_parquet("data/gold/gold_country_wide.parquet", index=False)

print(f"Saved gold_bloc_summary.parquet : {df_gold_bloc.count()} rows")
print(f"Saved gold_country_wide.parquet : {df_gold_wide.count()} rows\n")

print("=== SAMPLE: BLOC SUMMARY (Top 6 Rows) ===")
df_gold_bloc.show(6, truncate=False)

print("=== SAMPLE: COUNTRY WIDE TABLE (Top 5 Rows) ===")
df_gold_wide.show(5, truncate=False)

spark.stop()
print("Gold layer complete!")