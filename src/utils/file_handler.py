import csv
import json


def read_csv(path, encoding="UTF-8", delimiter=","):
    with open(path, encoding=encoding) as csvfile:
        reader = csv.DictReader(csvfile, delimiter=delimiter)
        rows = list(reader)

    return rows


def read_json(path):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data