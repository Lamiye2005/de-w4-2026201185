import logging
import os
import sys
from datetime import datetime, timedelta

from airflow.sdk import dag, task   # Airflow 2.x: from airflow.decorators import dag, task

PROJECT = os.getenv("PROJECT_DIR", "/opt/airflow/project")
sys.path.insert(0, os.path.join(PROJECT, "src"))


def _init():
    """Layihe qovlugunda isle, loglari logs/pipeline.log-a yaz."""
    os.chdir(PROJECT)
    os.makedirs("logs", exist_ok=True)
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    if not any(isinstance(h, logging.FileHandler) and "pipeline.log" in h.baseFilename
               for h in root.handlers):
        fh = logging.FileHandler("logs/pipeline.log", encoding="utf-8")
        fh.setFormatter(logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s %(message)s"))
        root.addHandler(fh)


@dag(
    dag_id="week4_2026201185",
    schedule="@daily",
    start_date=datetime(2026, 11, 1),
    catchup=False,
    max_active_runs=1,                      # DuckDB eyni anda bir yazici
    default_args={"retries": 3, "retry_delay": timedelta(minutes=1)},
    tags=["week4", "2026201185"],
)
def week4_2026201185():

    @task
    def extract_task(ds=None) -> str:
        _init()
        from extract import extract
        return extract(ds)              # bronze qovlugunun yolu

    @task
    def transform_task(bronze_dir: str, ds=None) -> str:
        _init()
        from transform import to_silver
        return to_silver(ds)            # silver parquet yolu

    @task
    def load_task(silver_path: str, ds=None) -> None:
        _init()
        from load import load
        from transform import to_gold
        load(to_gold(silver_path), ds)

    load_task(transform_task(extract_task()))


week4_2026201185()