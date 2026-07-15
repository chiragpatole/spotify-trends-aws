
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta

default_args = {
    "owner": "chirag",
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": False,
}

with DAG(
    dag_id="spotify_trends_pipeline",
    default_args=default_args,
    description="Spotify Music Trends ETL Pipeline",
    schedule_interval="@weekly",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["spotify", "etl", "aws"],
) as dag:

    extract_data = BashOperator(
        task_id="extract_spotify_data",
        bash_command="cd /opt/spotify-trends-aws && python etl/01_spotify_data_collector.py",
    )

    transform_data = BashOperator(
        task_id="pyspark_etl_transform",
        bash_command="cd /opt/spotify-trends-aws && python etl/02_pyspark_etl.py",
    )

    upload_to_s3 = BashOperator(
        task_id="upload_processed_to_s3",
        bash_command="aws s3 cp /opt/spotify-trends-aws/data/processed/ s3://spotify-trends-chirag-use1/processed/ --recursive",
    )

    load_to_redshift = BashOperator(
        task_id="load_to_redshift",
        bash_command="cd /opt/spotify-trends-aws && python etl/03_redshift_load.py",
    )

    extract_data >> transform_data >> upload_to_s3 >> load_to_redshift
