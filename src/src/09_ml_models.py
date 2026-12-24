import os
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score

# Paths
GOLD_WIDE_PATH = os.path.join("data", "gold", "gold_country_wide.parquet")
ML_CLUSTERS_PATH = os.path.join("data", "gold", "gold_ml_clusters.parquet")
ML_FORECAST_PATH = os.path.join("data", "gold", "gold_ml_forecasts.parquet")

def run_ml_pipeline():
    if not os.path.exists(GOLD_WIDE_PATH):
        raise FileNotFoundError(f"Missing {GOLD_WIDE_PATH}. Run 05_gold_spark_sql.py first.")

    df = pd.read_parquet(GOLD_WIDE_PATH)
    df = df.sort_values(["country_iso", "year"]).reset_index(drop=True)

    # 1. K-Means Clustering (Economic Regimes)
    latest_year = df["year"].max()
    cluster_features = ["gdp_growth_pct", "inflation_cpi_pct", "trade_pct_gdp"]

    recent_df = df[df["year"] >= latest_year - 4].copy()
    country_summary = (
        recent_df.groupby(["country_iso", "country_name", "bloc_tier"], as_index=False)[cluster_features]
        .mean()
        .dropna()
    )

    scaler = StandardScaler()
    X_cluster = scaler.fit_transform(country_summary[cluster_features])

    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    country_summary["cluster_id"] = kmeans.fit_predict(X_cluster)

    cluster_stats = country_summary.groupby("cluster_id")[["gdp_growth_pct", "inflation_cpi_pct"]].mean()
    label_map = {}
    high_infl_id = cluster_stats["inflation_cpi_pct"].idxmax()
    label_map[high_infl_id] = "High-Inflation Volatile"

    remaining = [cid for cid in cluster_stats.index if cid != high_infl_id]
    if len(remaining) == 2:
        if cluster_stats.loc[remaining[0], "gdp_growth_pct"] >= cluster_stats.loc[remaining[1], "gdp_growth_pct"]:
            label_map[remaining[0]] = "High-Growth Expanders"
            label_map[remaining[1]] = "Stable / Moderate Growth"
        else:
            label_map[remaining[1]] = "High-Growth Expanders"
            label_map[remaining[0]] = "Stable / Moderate Growth"

    country_summary["regime_label"] = country_summary["cluster_id"].map(label_map)
    country_summary["summary_window"] = f"{latest_year - 4}-{latest_year}"
    country_summary.to_parquet(ML_CLUSTERS_PATH, index=False)
    print(f"[OK] Saved K-Means clusters -> {ML_CLUSTERS_PATH} ({len(country_summary)} countries)")

    # 2. Next-Year GDP Growth Forecast (Random Forest)
    df["prev_gdp_growth"] = df.groupby("country_iso")["gdp_growth_pct"].shift(1)
    df["prev_inflation"] = df.groupby("country_iso")["inflation_cpi_pct"].shift(1)
    df["prev_trade_pct"] = df.groupby("country_iso")["trade_pct_gdp"].shift(1)
    df["is_expansion"] = (df["bloc_tier"] != "BRICS-5").astype(int)

    feature_cols = ["prev_gdp_growth", "prev_inflation", "prev_trade_pct", "is_expansion"]
    model_df = df.dropna(subset=feature_cols + ["gdp_growth_pct"]).copy()

    split_year = model_df["year"].max() - 2
    train = model_df[model_df["year"] < split_year]
    test = model_df[model_df["year"] >= split_year]

    model = RandomForestRegressor(n_estimators=150, random_state=42)
    model.fit(train[feature_cols], train["gdp_growth_pct"])

    preds = model.predict(test[feature_cols])
    mae = mean_absolute_error(test["gdp_growth_pct"], preds)
    r2 = r2_score(test["gdp_growth_pct"], preds)

    print(f"[ML Metrics] Test MAE: {mae:.2f}% | R2 Score: {r2:.2f}")

    latest_rows = df[df["year"] == latest_year].dropna(
        subset=["gdp_growth_pct", "inflation_cpi_pct", "trade_pct_gdp"]
    ).copy()

    next_X = pd.DataFrame({
        "prev_gdp_growth": latest_rows["gdp_growth_pct"].values,
        "prev_inflation": latest_rows["inflation_cpi_pct"].values,
        "prev_trade_pct": latest_rows["trade_pct_gdp"].values,
        "is_expansion": (latest_rows["bloc_tier"] != "BRICS-5").astype(int).values,
    })

    forecast_df = latest_rows[["country_iso", "country_name", "bloc_tier"]].copy()
    forecast_df["forecast_year"] = int(latest_year + 1)
    forecast_df["last_actual_year"] = int(latest_year)
    forecast_df["last_actual_gdp_growth"] = latest_rows["gdp_growth_pct"].round(2).values
    forecast_df["predicted_gdp_growth"] = np.round(model.predict(next_X), 2)
    forecast_df["model_mae"] = round(float(mae), 2)
    forecast_df["model_r2"] = round(float(r2), 2)

    forecast_df.to_parquet(ML_FORECAST_PATH, index=False)
    print(f"[OK] Saved GDP forecasts -> {ML_FORECAST_PATH} ({len(forecast_df)} countries)")
    print(forecast_df[["country_name", "last_actual_gdp_growth", "predicted_gdp_growth"]])

if __name__ == "__main__":
    run_ml_pipeline()