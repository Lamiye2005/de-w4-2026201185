import glob
import json
import logging
import os
import re
import sys

import pandas as pd

from client import setup_logging

log = logging.getLogger("transform")
PM25_LIMIT = 35


def _page_no(path):
    return int(re.search(r"page_(\d+)\.json$", path).group(1))


def to_silver(day):
    files = sorted(glob.glob(os.path.join("bronze", day, "page_*.json")),
                   key=_page_no)
    rows = []
    for p in files:
        with open(p, encoding="utf-8") as f:
            rows.extend(json.load(f)["items"])
    df = pd.DataFrame(rows)
    n_in = len(df)

    df["ts"] = pd.to_datetime(df["ts"])
    df["temp_c"] = pd.to_numeric(df["temp_c"], errors="coerce")
    df["pm25"] = pd.to_numeric(df["pm25"], errors="coerce")
    df["sensor"] = df["sensor"].astype("string")
    df["city"] = df["city"].astype("string")
    df = df.dropna(subset=["sensor", "ts"])
    df = df.drop_duplicates(subset=["sensor", "ts"])
    df["day"] = df["ts"].dt.strftime("%Y-%m-%d")

    n_out = len(df)
    log.info("Transform: %d setir giris, %d setir cixis, %d atildi",
             n_in, n_out, n_in - n_out)

    out_dir = os.path.join("silver", day)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "readings.parquet")
    tmp = out + ".tmp"
    df.to_parquet(tmp, index=False)
    os.replace(tmp, out)          # partisiya overwrite -> idempotent
    log.info("Silver yazildi: %s", out)
    return out


def validate(df):
    assert not df.empty, "silver bosdur"
    assert df["pm25"].notna().all(), "pm25 NULL var"
    assert (df["pm25"] >= 0).all(), "pm25 menfi"
    log.info("Validate OK: %d setir", len(df))


def to_gold(silver_path):
    df = pd.read_parquet(silver_path)
    validate(df)
    g = df.groupby(["sensor", "day"], as_index=False).agg(
        avg_temp=("temp_c", "mean"),
        max_pm25=("pm25", "max"),
        hours_over_35=("pm25", lambda s: int((s > PM25_LIMIT).sum())),
    )
    g["avg_temp"] = g["avg_temp"].round(2)
    log.info("Gold: %d setir (sensor x gun)", len(g))
    return g


if __name__ == "__main__":
    setup_logging()
    path = to_silver(sys.argv[1])
    print(to_gold(path))