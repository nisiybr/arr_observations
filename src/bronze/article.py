import uuid
import os
from datetime import datetime
from src.utils.file_handler import read_csv, write_csv
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

ARTICLE_LANDING_COLUMNS = (
    "article_id",
    "title",
    "company_name",
    "published_date",
    "category",
    "revenue",
    "summary",
    "url",
    "author",
    "word_count",
)


def process():
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    source_path = PROJECT_ROOT / "assets" / "landing" / "tech_news.csv"
    
    try:
        data = read_csv(source_path, expected_columns=ARTICLE_LANDING_COLUMNS)
    except FileNotFoundError:
        data = []
        logger.warning(f"File not found: {source_path}")


    id = uuid.uuid4()

    date_now = datetime.now()
    date_now_str = date_now.strftime("%Y-%m-%d")
    source_file_name = os.path.basename(source_path)

    for row in data:
        row["batch_id"] = id
        row["source_file_name"] = source_file_name
        row["source_date"] = datetime.fromtimestamp(os.path.getctime(source_path))
        row["ingested_at"] = date_now

    target_path = PROJECT_ROOT / "assets" / "bronze" / "article.csv"
    folder_processed = PROJECT_ROOT / "assets" / "processed" / date_now_str
    processed_path = folder_processed / f"{id}_{source_file_name}"


    if len(data) > 0:
        write_csv(target_path, data[0].keys(), data, mode="append")
        os.makedirs(folder_processed, exist_ok=True)
        os.replace(source_path, processed_path)


if __name__ == "__main__":
    process()