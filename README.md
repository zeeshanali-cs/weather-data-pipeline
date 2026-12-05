# 🌦️ Pakistan Weather Data Pipeline (ETL)

An end-to-end **ETL data pipeline** that extracts live hourly weather data for **Lahore, Karachi and Islamabad** from a public API, cleans it with **Python and Pandas**, and loads it into a **MySQL** database for SQL analysis.

Built by **Zeeshan Ali**, an aspiring Data Engineer.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    A[Open-Meteo API] -->|Extract: requests| B[Raw JSON backup]
    B -->|Transform: Pandas| C[Clean DataFrame]
    C -->|Load: UPSERT| D[(MySQL: weather_readings)]
    D --> E[SQL Reports]
```

## ⚙️ Tech Stack
- **Python**: requests, pandas, mysql-connector-python, python-dotenv
- **MySQL**: storage and analysis
- **SQL**: CTEs, window functions (ROW_NUMBER, RANK, LAG), moving averages
- **Git and GitHub**

## ✨ Features
- **Extract:** fetches 48 hours of hourly data per city from the Open-Meteo API and saves a raw JSON backup
- **Transform:** removes forecast (future) hours, missing values, impossible values and duplicates; fixes data types
- **Load:** UPSERT into MySQL (`INSERT ... ON DUPLICATE KEY UPDATE`), so the pipeline can run many times without creating duplicates
- **Logging:** every run is recorded in `logs/pipeline.log`
- **Security:** database credentials kept in a `.env` file, never in the code

## 📁 Project Structure
```
weather-data-pipeline/
├── extract.py        # Extract: API -> raw JSON
├── transform.py      # Transform: cleaning with Pandas
├── load.py           # Load: UPSERT into MySQL
├── pipeline.py       # Runs the full ETL with logging
├── sql/
│   ├── schema.sql    # Database and table
│   └── reports.sql   # Analysis queries
├── requirements.txt
└── README.md
```

## 🚀 How to Run
1. Clone the repo and create a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Run `sql/schema.sql` in MySQL to create the database and table.
3. Create a `.env` file:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=weather_pipeline
   ```
4. Run the pipeline:
   ```
   python pipeline.py
   ```

## 📊 Sample Result
| City | Readings | Avg Temp (°C) | Max (°C) | Min (°C) |
|---|---|---|---|---|
| Karachi | 37 | 22.7 | 28.5 | 18.1 |
| Lahore | 37 | 15.0 | 17.7 | 12.1 |
| Islamabad | 37 | 12.7 | 16.2 | 10.7 |

## 🔮 Future Improvements
- Schedule daily runs (Windows Task Scheduler / Apache Airflow)
- Add more cities and a dashboard (Power BI / Streamlit)
- Move to the cloud (Azure / Databricks) with PySpark