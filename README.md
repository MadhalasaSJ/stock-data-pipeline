# Stock Data Pipeline (Airflow + PostgreSQL + Docker)


## 📌 Overview
This project implements a **dockerized data pipeline** using **Apache Airflow** to fetch, transform, and store stock market data from the **Alpha Vantage API** into a **PostgreSQL** database.


The pipeline:
1. **Fetches** stock data (e.g., AAPL) from Alpha Vantage API.
2. **Stores** raw data in a `stocks` table.
3. **Transforms** the data by calculating a 7-day moving average of the closing price.
4. **Stores** transformed data in a `stocks_transformed` table.


## 🛠 Tech Stack
- **Apache Airflow** (orchestration)
- **PostgreSQL** (database)
- **Docker & Docker Compose** (containerization)
- **Python** (data fetching, transformation)


## 📂 Project Structure
```
stock-data-pipeline/
├── dags/
│ └── stock_pipeline_dag.py # Airflow DAG definition
├── scripts/
│ ├── fetch_stock_data.py # Fetch + load raw stock data
│ └── transform_stock_data.py # Transform + store moving averages
├── .env # Environment variables (API keys, DB creds)
├── docker-compose.yml # Docker Compose setup
├── requirements.txt # Python dependencies
└── README.md # Project documentation
```


## ⚙️ Setup & Installation


### 1. Clone the Repository
```bash
git clone https://github.com/MadhalasaSJ/stock-data-pipeline.git
cd stock-data-pipeline
```


### 2. Configure Environment Variables
Create a `.env` file:
```ini
POSTGRES_USER=airflow123
POSTGRES_PASSWORD=airflow####
POSTGRES_DB=stocks
ALPHA_VANTAGE_API_KEY=your_real_api_key_here
```
Replace `your_real_api_key_here` with your Alpha Vantage API key.


### 3. Build and Start Services
```bash
docker compose build
docker compose up -d
```


This will start:
- PostgreSQL
- Airflow Webserver (port 8080)
- Airflow Scheduler


### 4. Access Airflow UI
- Open: [http://localhost:8080](http://localhost:8080)
- Login: `admin` / `admin`


Enable the DAG `stock_pipeline_dag` and trigger it manually, or wait for the hourly schedule.


### 5. Check Database Output
Connect to PostgreSQL inside the container:
```bash
docker exec -it <postgres_container_id> psql -U airflow123 -d stocks
```
Then query:
```sql
\dt; -- list tables
SELECT * FROM stocks LIMIT 5;
SELECT * FROM stocks_transformed LIMIT 5;
```


## 📊 Example Output (`stocks_transformed`)

| symbol | date | close | moving_avg_7 |
|--------|-----------|--------|--------------|
| AAPL | 2025-08-19 | 230.56 | 230.56 |
| AAPL | 2025-08-18 | 230.89 | 230.73 |
| AAPL | 2025-08-15 | 231.59 | 231.01 |
| AAPL | 2025-08-14 | 232.78 | 231.45 |


## 🚨 Notes
- Alpha Vantage free API has strict **rate limits** (5 calls/min). The pipeline handles unexpected responses gracefully.
- All sensitive credentials are managed via **environment variables**.
- Error handling ensures the pipeline does not crash on empty/malformed data.


## 📌 Future Improvements
- Support multiple stock symbols dynamically.
- Add retry/backoff strategy for API calls.
- Extend transformations (e.g., 30-day moving average, volatility).

---