import pandas as pd
import requests
import os

countries = "BRA;RUS;IND;CHN;ZAF;EGY;ETH;IRN;SAU;ARE"
url = f"https://api.worldbank.org/v2/country/{countries}/indicator/PA.NUS.FCRF?date=2000:2025&format=json&per_page=1000"

print("Downloading Official Exchange Rate (LCU per USD) from World Bank...")
data = requests.get(url, timeout=30).json()

rows = []
for item in data[1]:
    if item["value"] is not None:
        rows.append({
            "country_iso": item["countryiso3code"],
            "country_name": item["country"]["value"],
            "year": int(item["date"]),
            "fx_per_usd": float(item["value"])
        })

df_fx = pd.DataFrame(rows)
brics_5 = ["BRA", "RUS", "IND", "CHN", "ZAF"]
df_fx["bloc_tier"] = df_fx["country_iso"].apply(
    lambda c: "BRICS-5 (Original)" if c in brics_5 else "BRICS+ (2024 Expansion)"
)

os.makedirs("data/gold", exist_ok=True)
df_fx.to_parquet("data/gold/gold_fx_usd.parquet", index=False)
print(f"Saved {len(df_fx)} rows to data/gold/gold_fx_usd.parquet!")