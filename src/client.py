import logging
import os
import random
import time

import requests

API_URL = os.getenv("API_URL", "http://localhost:8000/v1/readings")
MAX_TRIES = int(os.getenv("MAX_TRIES", 6))
BASE_DELAY = float(os.getenv("BASE_DELAY", 1))
TIMEOUT = 10
RETRYABLE = {429, 500, 502, 503, 504}

log = logging.getLogger("client")


def setup_logging(path="logs/pipeline.log"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        handlers=[logging.FileHandler(path, encoding="utf-8"),
                  logging.StreamHandler()],
    )


def get_with_retry(url, params=None):
    params = params or {}
    page = params.get("page")
    for attempt in range(1, MAX_TRIES + 1):
        backoff = BASE_DELAY * 2 ** (attempt - 1)
        try:
            r = requests.get(url, params=params, timeout=TIMEOUT)
            status = r.status_code
            log.info("HTTP page=%s attempt=%d status=%d", page, attempt, status)
            if status not in RETRYABLE:
                r.raise_for_status()      # 400/404/401... -> dayan, tekrar kömek etmez
                return r.json()
            if status == 429:
                wait = float(r.headers.get("Retry-After", backoff))
            else:
                wait = backoff
        except (requests.ConnectionError, requests.Timeout):
            log.info("HTTP page=%s attempt=%d status=EXC", page, attempt)
            wait = backoff
        if attempt == MAX_TRIES:
            break
        wait += random.uniform(0, 1)      # jitter
        log.warning("RETRY page=%s attempt=%d wait=%.2f", page, attempt, wait)
        time.sleep(wait)
    raise RuntimeError(f"{MAX_TRIES} cehdden sonra ugursuz: page={page}")