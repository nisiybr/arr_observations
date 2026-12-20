import csv


def read_csv(path, encoding = 'UTF-8', delimiter=','):
    with open(path, encoding=encoding) as csvfile:

        reader = csv.DictReader(csvfile,delimiter=delimiter)
        rows = list(reader)

    return rows