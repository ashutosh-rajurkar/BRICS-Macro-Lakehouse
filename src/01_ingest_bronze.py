import os
import pandas as pd
import requests

# All 10 BRICS+ countries (ISO-3 codes)
BRICS_ISO = ["BRA", "RUS", "IND", "CHN", "ZAF", "EGY", "ETH", "IRN", "SAU", "ARE"]

# Free World Bank indicators we want to download
INDICATORS = {
    "NY.GDP.MKTP.CD": "gdp_current_usd",
    "NY.GDP.MKTP.KD.ZG": "gdp_growth_pct",
    "NE.TRD.GNFS.ZS": "trade_pct_gdp",
    "FP.CPI.TOTL.ZG": "inflation_cpi_pct",
    "SP.POP.TOTL": "population_total",
    "EG.FEC.RNEW.ZS": "renewable_energy_pct"
}

# Make sure the bronze folder exists
output_dir = "data/bronze/world_bank"
os.makedirs(output_dir, exist_ok=True)

countries_str = ";".join(BRICS_ISO)

print("Starting BRICS+ data download from World Bank...")

for code, name in INDICATORS.items():
    url = (
        f"https://api.worldbank.org/v2/country/{countries_str}/indicator/{code}"
        f"?format=json&date=2000:2025&per_page=1000"
    )
    response = requests.get(url, timeout=30)
    data = response.json()

    # Check if the API returned records
    if len(data) < 2 or data[1] is None:
        print(f"No data found for {name}")
        continue

    rows = []
    for item in data[1]:
        if item["value"] is not None:
            rows.append({
                "country_iso": item["countryiso3code"],
                "country_name": item["country"]["value"],
                "year": int(item["date"]),
                "indicator_code": code,
                "indicator_name": name,
                "value": float(item["value"])
            })

    df = pd.DataFrame(rows)
    file_path = os.path.join(output_dir, f"{name}.parquet")
    df.to_parquet(file_path, index=False)
    print(f"Saved {name}: {len(df)} rows -> {file_path}")

print("Bronze layer download complete!")