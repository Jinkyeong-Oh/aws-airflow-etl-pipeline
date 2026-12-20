import sys
from datetime import datetime, timedelta

import pendulum

from airflow import DAG
from airflow.operators.python import PythonOperator

# ETL Code 경로
sys.path.insert(0, "/opt/airflow/src")

# 기존 Python ETL 함수 가져오기
from weather_etl import main

default_args = {
    "retries" : 2,
    "retry_delay" : timedelta(minutes=5),
}

with DAG(
    dag_id = "weather_etl_dag",
    start_date = pendulum.datetime(2026, 12, 10, tz="Asia/Seoul"),
    schedule = "0 9 * * *",
    catchup = False,
    default_args = default_args,
    tags = ["weather", "etl"],
) as dag:

    run_weather_etl = PythonOperator(
        task_id = "run_weather_etl",
        python_callable = main,
    )