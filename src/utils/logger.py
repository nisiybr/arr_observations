import logging
from pathlib import Path
from datetime import datetime
from pathlib import Path

def setup_logging():

    PROJECT_ROOT = Path(__file__).resolve().parents[2]

    log_dir = PROJECT_ROOT / "assets" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    log_file = log_dir / f"execution_{datetime.now():%Y%m%d_%H%M%S}.log"

    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(funcName)s | %(message)s",
        encoding="utf-8"
    )