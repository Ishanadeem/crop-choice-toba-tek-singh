-- Example questions answered with SQL. Open crop_project.db in any SQLite
-- tool (for example the "SQLite Viewer" extension in VS Code) and run these.

-- 1. How has wheat area changed? (thousand hectares)
SELECT season, area_thousand_ha, yield_per_ha
FROM crop_stats
WHERE crop = 'Wheat'
ORDER BY season_start;

-- 2. Each crop's share of the area under these six crops, latest season
--    (not of all farmland: fodder, vegetables and others are not included)
SELECT crop, area_thousand_ha,
       ROUND(100.0 * area_thousand_ha / SUM(area_thousand_ha) OVER (), 1) AS share_of_six_crops_pct
FROM crop_stats
WHERE season = '2024-25'
ORDER BY area_thousand_ha DESC;

-- 3. Average usable wheat price per year in each market (Rs per 100 kg)
SELECT market, substr(month, 1, 4) AS year,
       COUNT(*) AS months_with_price,
       ROUND(AVG(mid_rs_100kg)) AS avg_price
FROM prices_monthly_usable
WHERE crop = 'Wheat'
GROUP BY market, year
ORDER BY year, market;

-- 4. Wheat prices adjusted for inflation (in 2025 rupees)
SELECT substr(p.month, 1, 4) AS year,
       ROUND(AVG(p.mid_rs_100kg)) AS nominal,
       ROUND(AVG(p.mid_rs_100kg) * (SELECT cpi_2010_100 FROM economy WHERE year = 2025)
             / e.cpi_2010_100) AS in_2025_rupees
FROM prices_monthly_usable p
JOIN economy e ON e.year = CAST(substr(p.month, 1, 4) AS INT)
WHERE p.crop = 'Wheat' AND p.market = 'Faisalabad'
GROUP BY year
ORDER BY year;

-- 5. Wheat break-even price per 100 kg at a given yield (kg per acre)
--    Change 1537 to test other yields. Marketing cost is per 40 kg.
SELECT crop,
       ROUND((net_cost_rs_acre / 1537.0 + marketing_cost_rs_40kg / 40.0) * 100) AS breakeven_rented_land,
       ROUND(((net_cost_rs_acre - land_rent_rs_acre) / 1537.0
              + marketing_cost_rs_40kg / 40.0) * 100) AS breakeven_own_land
FROM cost_summary
WHERE crop = 'Wheat';

-- 6. Rain and heat in the wheat (Rabi) season
SELECT season_start, rain_mm, days_40c_plus, avg_tmax_c
FROM weather_season
WHERE season_type = 'Rabi' AND days > 170
ORDER BY season_start;

-- 7. Every price the cleaning rules excluded, and why
SELECT market, crop, date, min_rs_100kg, max_rs_100kg, flags
FROM market_prices
WHERE usable = 0;
