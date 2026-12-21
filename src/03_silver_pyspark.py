import glob
import os
import sys
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Make sure PySpark uses the same Python VS Code is running
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

# Start a local PySpark session
spark = SparkSession.builder \
    .appName("BRICS_Silver_ETL") \
    .master("local[2]") \
    .config("spark.driver.memory", "2g") \
    .config("spark.sql.shuffle.partitions", "4") \
    .getOrCreate()

print("=== SILVER LAYER: READING BRONZE DATA ===")

# Read all 6 Bronze Parquet files using Pandas (avoids Windows winutils error)
files = sorted(glob.glob("data/bronze/world_bank/*.parquet"))
pdf_bronze = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)

# Load into a PySpark DataFrame
df_bronze = spark.createDataFrame(pdf_bronze)
print(f"Total raw rows loaded: {df_bronze.count()}")

# Original 5 BRICS member ISO-3 codes
brics_5 = ["BRA", "RUS", "IND", "CHN", "ZAF"]

# Clean data types, drop any empty values, and add bloc_tier tag
df_silver = (
    df_bronze
    .filter(F.col("value").isNotNull())
    .withColumn("year", F.col("year").cast("int"))
    .withColumn("value", F.col("value").cast("double"))
    .withColumn(
        "bloc_tier",
        F.when(F.col("country_iso").isin(brics_5), "BRICS-5 (Original)")
         .otherwise("BRICS+ (2024 Expansion)")
    )
    .dropDuplicates(["country_iso", "indicator_code", "year"])
)

# Make sure silver folder exists and save cleaned Parquet
os.makedirs("data/silver", exist_ok=True)
df_silver.toPandas().to_parquet("data/silver/brics_silver.parquet", index=False)

print(f"Total cleaned Silver rows saved: {df_silver.count()}")
print("\n=== SAMPLE SILVER DATA ===")
df_silver.show(5, truncate=False)

spark.stop()
print("Silver layer complete!")