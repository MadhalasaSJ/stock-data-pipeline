from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
sys.path.append('/opt/airflow/scripts')
from transform_stock_data import transform_stock_data

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    "stock_pipeline_dag",
    default_args=default_args,
    description="Fetch and transform stock data",
    schedule_interval="@hourly",
    start_date=datetime(2025, 8, 19),
    catchup=False,
    tags=["alpha_vantage", "postgres", "stocks"],
) as dag:

    # Existing fetch task
    fetch_stock_data = BashOperator(
        task_id="fetch_stock_data",
        bash_command="python /opt/airflow/scripts/fetch_stock_data.py",
    )

    # New transform task
    transform_data = PythonOperator(
        task_id="transform_stock_data",
        python_callable=transform_stock_data,
    )

    fetch_stock_data >> transform_data
    print("DAG created successfully with fetch and transform tasks.")