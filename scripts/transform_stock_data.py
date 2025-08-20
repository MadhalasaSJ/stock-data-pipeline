
import psycopg2
import os
import pandas as pd

def transform_stock_data():
    DB_NAME = os.getenv("POSTGRES_DB", "stocks")
    DB_USER = os.getenv("POSTGRES_USER", "airflow123")
    DB_PASS = os.getenv("POSTGRES_PASSWORD", "airflow####")
    DB_HOST = "postgres"
    DB_PORT = "5432"

    try:
        conn = psycopg2.connect(
            dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST, port=DB_PORT
        )
        cursor = conn.cursor()

        query = "SELECT * FROM stocks ORDER BY date DESC LIMIT 30;"
        df = pd.read_sql(query, conn)
        if df.empty:
            print("[INFO] No data in stocks table to transform.")
            return

        df["moving_avg_7"] = df["close"].rolling(window=7, min_periods=1).mean()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS stocks_transformed (
                symbol TEXT NOT NULL,
                date DATE NOT NULL,
                close DOUBLE PRECISION,
                moving_avg_7 DOUBLE PRECISION,
                PRIMARY KEY (symbol, date)
            );
            """
        )
        conn.commit()

        for _, row in df.iterrows():
            try:
                cursor.execute(
                    """
                    INSERT INTO stocks_transformed (symbol, date, close, moving_avg_7)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (symbol, date) DO UPDATE SET
                        close = EXCLUDED.close,
                        moving_avg_7 = EXCLUDED.moving_avg_7;
                    """,
                    (row["symbol"], row["date"], row["close"], row["moving_avg_7"]),
                )
            except Exception as e:
                print(f"[WARNING] Skipping row {row['date']}: {e}")

        conn.commit()
        print("[INFO] Transformation complete! Data saved in stocks_transformed table.")
    except psycopg2.Error as e:
        print(f"[ERROR] Database error: {e}")
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    transform_stock_data()