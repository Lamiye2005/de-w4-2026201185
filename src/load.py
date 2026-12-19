import logging
import os

import duckdb

log = logging.getLogger("load")
DB_PATH = os.getenv("DB_PATH", "gold.duckdb")

DDL = """
CREATE TABLE IF NOT EXISTS gold_daily_sensor (
    sensor        VARCHAR,
    day           DATE,
    avg_temp      DOUBLE,
    max_pm25      DOUBLE,
    hours_over_35 INTEGER,
    loaded_at     TIMESTAMP,
    PRIMARY KEY (sensor, day)
)
"""

UPSERT = """
INSERT INTO gold_daily_sensor
SELECT sensor, CAST(day AS DATE), avg_temp, max_pm25,
       CAST(hours_over_35 AS INTEGER), now()
FROM gold_df
ON CONFLICT (sensor, day) DO UPDATE SET
    avg_temp      = EXCLUDED.avg_temp,
    max_pm25      = EXCLUDED.max_pm25,
    hours_over_35 = EXCLUDED.hours_over_35,
    loaded_at     = EXCLUDED.loaded_at
"""


def load(gold_df, day):
    con = duckdb.connect(DB_PATH)
    try:
        con.execute(DDL)
        before = con.execute("SELECT COUNT(*) FROM gold_daily_sensor").fetchall()[0][0]
        con.register("gold_df", gold_df)
        con.execute(UPSERT)
        after = con.execute("SELECT COUNT(*) FROM gold_daily_sensor").fetchall()[0][0]
        log.info("Load: day=%s verilen=%d COUNT evvel=%d sonra=%d",
                 day, len(gold_df), before, after)
    finally:
        con.close()
