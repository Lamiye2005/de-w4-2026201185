import json
import logging
import os
import sys

from client import API_URL, get_with_retry, setup_logging

log = logging.getLogger("extract")
PER_PAGE = 20


def fetch_all(day, per_page=PER_PAGE):
    """Butun sehifeleri generatorla oxuyur; items bos olanda dayanir."""
    page = 1
    while True:
        payload = get_with_retry(
            API_URL, {"date": day, "page": page, "per_page": per_page})
        if not payload["items"]:
            break
        yield page, payload
        page += 1


def extract(day):
    out_dir = os.path.join("bronze", day)
    os.makedirs(out_dir, exist_ok=True)
    log.info("Extract basladi: day=%s", day)
    pages = rows = 0
    for page, payload in fetch_all(day):
        path = os.path.join(out_dir, f"page_{page}.json")
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        os.replace(tmp, path)             # atomik yazma: yarimciq fayl qalmasin
        pages += 1
        rows += len(payload["items"])
    log.info("Extract bitdi: day=%s pages=%d rows=%d", day, pages, rows)
    return out_dir


if __name__ == "__main__":
    setup_logging()
    extract(sys.argv[1])