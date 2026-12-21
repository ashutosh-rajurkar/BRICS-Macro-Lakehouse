-- 1. Bloc Summary Table (gold_bloc_summary.parquet)
SELECT
    year,
    bloc_tier,
    indicator_name,
    AVG(value) AS avg_value,
    SUM(value) AS total_value,
    MIN(value) AS min_value,
    MAX(value) AS max_value,
    COUNT(DISTINCT country_iso) AS country_count
FROM silver_brics
GROUP BY year, bloc_tier, indicator_name
ORDER BY year, bloc_tier, indicator_name;

-- 2. Country-Wide Pivoted Table (gold_country_wide.parquet)
SELECT
    country_iso,
    country_name,
    bloc_tier,
    year,
    MAX(CASE WHEN indicator_name = 'gdp_current_usd' THEN value END) AS gdp_current_usd,
    MAX(CASE WHEN indicator_name = 'gdp_growth_pct' THEN value END) AS gdp_growth_pct,
    MAX(CASE WHEN indicator_name = 'trade_pct_gdp' THEN value END) AS trade_pct_gdp,
    MAX(CASE WHEN indicator_name = 'inflation_cpi_pct' THEN value END) AS inflation_cpi_pct,
    MAX(CASE WHEN indicator_name = 'population_total' THEN value END) AS population_total
FROM silver_brics
GROUP BY country_iso, country_name, bloc_tier, year
ORDER BY year, country_name;