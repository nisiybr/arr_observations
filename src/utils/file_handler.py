import csv
import json
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

def read_csv(path, encoding="UTF-8", delimiter=","):
    try:
        with open(path, encoding=encoding, newline="") as csvfile:
            reader = csv.DictReader(csvfile, delimiter=delimiter)
            return list(reader)

    except FileNotFoundError as exc:
        logger.error(f"File does not exist: {path}")
        return []


def write_csv(path, columns, data, mode="overwrite"):
    directory = Path(path).parent
    os.makedirs(directory,exist_ok=True)
    modes = {"overwrite": "w", "append": "a"}

    if mode.lower() not in modes:
        raise ValueError("Mode must be 'overwrite' or 'append'")

    write_header = (
        mode.lower() == "overwrite"
        or not os.path.exists(path)
        or os.path.getsize(path) == 0
    )

    with open(path, mode=modes[mode.lower()], newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=columns,extrasaction="ignore")

        if write_header:
            writer.writeheader()

        writer.writerows(data)


def read_json(path):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data

def check_path_exists(path):
    return os.path.exists(path)