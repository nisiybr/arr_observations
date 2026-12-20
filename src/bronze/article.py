import uuid
import os
from datetime import datetime
from src.utils.file_handler import read_csv, write_csv


def process():

    source_path = "E:\\Git\\yipitdata\\assets\\landing\\tech_news.csv"

    try:
        data = read_csv(source_path)
    except FileNotFoundError:
        data = []
        print(f"File not found: {source_path}")


    id = uuid.uuid4()

    date_now = datetime.now()
    date_now_str = date_now.strftime("%Y-%m-%d")
    source_file_name = os.path.basename(source_path)

    for row in data:
        row["batch_id"] = id
        row["source_file_name"] = source_file_name
        row["source_date"] = datetime.fromtimestamp(os.path.getctime(source_path))
        row["ingested_at"] = date_now

    target_path = "E:\\Git\\yipitdata\\assets\\bronze\\article.csv"
    folder_processed = f"E:\\Git\\yipitdata\\assets\\processed\\{date_now_str}\\"
    processed_path = f"{folder_processed}{id}_{source_file_name}"


    if len(data) > 0:
        write_csv(target_path, data[0].keys(), data, mode="append")
        os.makedirs(folder_processed, exist_ok=True)
        os.replace(source_path, processed_path)


if __name__ == "__main__":
    process()