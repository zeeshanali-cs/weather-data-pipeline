USE weather_pipeline;

-- REPORT 1: Latest reading for each city (window function: ROW_NUMBER)
WITH ranked AS (
    SELECT city, reading_time, temperature_c, humidity_pct,
           ROW_NUMBER() OVER (PARTITION BY city ORDER BY reading_time DESC) AS rn
    FROM weather_readings
)
SELECT city, reading_time, temperature_c, humidity_pct
FROM ranked
WHERE rn = 1;


-- REPORT 2: Hottest hour in each city (window function: RANK)
WITH hot AS (
    SELECT city, reading_time, temperature_c,
           RANK() OVER (PARTITION BY city ORDER BY temperature_c DESC) AS rnk
    FROM weather_readings
)
SELECT city, reading_time AS hottest_time, temperature_c
FROM hot
WHERE rnk = 1;


-- REPORT 3: Hour-to-hour temperature change (window function: LAG)
SELECT city, reading_time, temperature_c,
       ROUND(temperature_c - LAG(temperature_c) OVER (PARTITION BY city ORDER BY reading_time), 2)
           AS change_from_previous_hour
FROM weather_readings
ORDER BY city, reading_time;


-- REPORT 4: Daily summary per city (GROUP BY date)
SELECT city,
       DATE(reading_time)           AS day,
       ROUND(AVG(temperature_c), 1) AS avg_temp_c,
       MIN(temperature_c)           AS min_temp_c,
       MAX(temperature_c)           AS max_temp_c,
       ROUND(AVG(humidity_pct))     AS avg_humidity_pct
FROM weather_readings
GROUP BY city, DATE(reading_time)
ORDER BY city, day;


-- REPORT 5: 3-hour moving average (smooths out the data)
SELECT city, reading_time, temperature_c,
       ROUND(AVG(temperature_c) OVER (
           PARTITION BY city ORDER BY reading_time
           ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS moving_avg_3h
FROM weather_readings
ORDER BY city, reading_time;


-- REPORT 6: Weather conditions in plain words (CASE)
SELECT city,
       CASE
           WHEN weather_code = 0             THEN 'Clear sky'
           WHEN weather_code IN (1, 2, 3)    THEN 'Partly cloudy / overcast'
           WHEN weather_code IN (45, 48)     THEN 'Fog'
           WHEN weather_code BETWEEN 51 AND 67 THEN 'Rain / drizzle'
           WHEN weather_code BETWEEN 71 AND 77 THEN 'Snow'
           WHEN weather_code >= 80           THEN 'Showers / storm'
           ELSE 'Other'
       END AS condition_name,
       COUNT(*) AS hours
FROM weather_readings
GROUP BY city, condition_name
ORDER BY city, hours DESC;
