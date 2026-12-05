"""
Weather Data Pipeline: runs Extract -> Transform -> Load in one go
and writes a log of every run to logs/pipeline.log
"""
import logging
import sys
import time
from pathlib import Path

from extract import extract
from transform import transform
from load import load

Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("logs/pipeline.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("pipeline")


def run():
    start = time.time()
    log.info("Pipeline started")
    try:
        raw = extract()
        log.info(f"Extract: received data for {len(raw)} cities")

        clean = transform(raw)
        log.info(f"Transform: {len(clean)} clean rows")

        load(clean)
        log.info(f"Pipeline finished successfully in {time.time() - start:.1f} seconds")
    except Exception:
        log.exception("Pipeline FAILED")
        sys.exit(1)


if __name__ == "__main__":
    run()