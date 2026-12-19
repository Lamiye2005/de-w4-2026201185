import logging
import sys

from client import setup_logging
from extract import extract
from load import load
from transform import to_gold, to_silver

log = logging.getLogger("pipeline")


def run(day):
    log.info("Pipeline basladi: day=%s", day)
    extract(day)
    silver = to_silver(day)
    gold = to_gold(silver)
    load(gold, day)
    log.info("Pipeline bitdi: day=%s", day)


if __name__ == "__main__":
    setup_logging()
    run(sys.argv[1])