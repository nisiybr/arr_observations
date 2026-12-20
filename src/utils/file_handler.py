import csv
import json
import os


def read_csv(path, encoding="UTF-8", delimiter=","):
    with open(path, encoding=encoding) as csvfile:
        reader = csv.DictReader(csvfile, delimiter=delimiter)
        rows = list(reader)

    return rows


def write_csv(path,columns,data):
    with open(path, mode = "w", newline="", encoding = "UTF-8") as csvfile:
        writer = csv.DictWriter(csvfile,fieldnames=columns)
        writer.writeheader()
        writer.writerows(data)


def read_json(path):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data

def check_path_exists(path):
    return os.path.exists(path)