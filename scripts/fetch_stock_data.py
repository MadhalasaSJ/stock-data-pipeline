
import os
import requests
import psycopg2
from psycopg2.extras import execute_values

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
DB_NAME = os.getenv("POSTGRES_DB")
DB_USER = os.getenv("POSTGRES_USER")
DB_PASS = os.getenv("POSTGRES_PASSWORD")
DB_HOST = "postgres"  


def fetch_stock_data(symbol="AAPL"):
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "TIME_SERIES_DAILY",
        "symbol": symbol,
        "apikey": API_KEY,
        "outputsize": "compact",
    }
    try:
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        print(f"[ERROR] Network/API error: {e}")
        return []
    except ValueError:
        print("[ERROR] Failed to parse JSON response")
        return []

    if "Time Series (Daily)" not in data:
        print(f"[WARNING] Unexpected API response: {data}")
        return []

    rows = []
    for date, values in data["Time Series (Daily)"].items():
        try:
            rows.append(
                (
                    symbol,
                    date,
                    float(values.get("1. open", 0)),
                    float(values.get("2. high", 0)),
                    float(values.get("3. low", 0)),
                    float(values.get("4. close", 0)),
                    int(float(values.get("5. volume", 0))),
                )
            )
        except Exception as e:
            print(f"[WARNING] Skipping row for {date}: {e}")
    return rows


def insert_into_postgres(rows):
    if not rows:
        print("[INFO] No rows to insert.")
        return

    try:
        conn = psycopg2.connect(
            dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST
        )
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS stocks (
                symbol TEXT,
                date DATE,
                open FLOAT,
                high FLOAT,
                low FLOAT,
                close FLOAT,
                volume BIGINT,
                PRIMARY KEY (symbol, date)
            );
            """
        )

        insert_query = """
        INSERT INTO stocks (symbol, date, open, high, low, close, volume)
        VALUES %s
        ON CONFLICT (symbol, date) DO UPDATE
        SET open = EXCLUDED.open,
            high = EXCLUDED.high,
            low = EXCLUDED.low,
            close = EXCLUDED.close,
            volume = EXCLUDED.volume;
        """
        execute_values(cur, insert_query, rows)
        conn.commit()
        print(f"[INFO] Inserted/updated {len(rows)} rows into PostgreSQL.")
    except psycopg2.Error as e:
        print(f"[ERROR] Database error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()


if __name__ == "__main__":
    stock_data = fetch_stock_data("AAPL")
    insert_into_postgres(stock_data)



