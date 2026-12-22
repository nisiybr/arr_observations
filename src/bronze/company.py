from src.utils.file_handler import read_json, write_csv
from src.utils.data_transformation import explode_json, get_company_size, summarize_category
import uuid
import os
from datetime import datetime
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

COMPANY_METADATA_FIELDS = (
    "founded_year",
    "headquarters",
    "employee_count",
    "industry",
    "is_public",
    "stock_ticker",
)


def process():
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    source_path = PROJECT_ROOT / "assets" / "landing" / "company_metadata.json"
    target_path = PROJECT_ROOT / "assets" / "bronze" / "company.csv"

    id = uuid.uuid4()

    date_now = datetime.now()
    date_now_str = date_now.strftime("%Y-%m-%d")
    source_file_name = os.path.basename(source_path)

    
    target_path = PROJECT_ROOT / "assets" / "bronze" / "company.csv"
    folder_processed = PROJECT_ROOT / "assets" / "processed" / date_now_str
    processed_path = folder_processed / f"{id}_{source_file_name}"

    try:
        result = read_json(source_path, expected_fields=COMPANY_METADATA_FIELDS)
        data = explode_json(result)
    except FileNotFoundError:
        data = []
        logger.warning(f"File not found: {source_path}")


    for row in data:
        row["batch_id"] = id
        row["source_file_name"] = source_file_name
        row["source_date"] = datetime.fromtimestamp(os.path.getctime(source_path))
        row["ingested_at"] = date_now

    if len(data) > 0:
        write_csv(target_path, data[0].keys(), data, mode="append")
        os.makedirs(folder_processed, exist_ok=True)
        os.replace(source_path, processed_path)

if __name__ == "__main__":
    process()