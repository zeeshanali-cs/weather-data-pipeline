-- Create the database for the project
CREATE DATABASE IF NOT EXISTS weather_pipeline;
USE weather_pipeline;

-- Table to store cleaned weather data
CREATE TABLE IF NOT EXISTS weather_readings (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    city            VARCHAR(50)   NOT NULL,
    latitude        DECIMAL(8,4)  NOT NULL,
    longitude       DECIMAL(8,4)  NOT NULL,
    reading_time    DATETIME      NOT NULL,
    temperature_c   DECIMAL(5,2),
    humidity_pct    INT,
    wind_speed_kmh  DECIMAL(6,2),
    weather_code    INT,
    loaded_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_city_time (city, reading_time)
);
