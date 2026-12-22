import csv
import json
import os
import logging
import shutil
from pathlib import Path
from uuid import uuid4

logger = logging.getLogger(__name__)


def _quarantine_invalid_file(path, reason):
    source_path = Path(path)
    quarantine_dir = source_path.parent.parent / "quarantine"

    try:
        quarantine_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        logger.exception("Could not create quarantine directory for %s", source_path)
        raise

    while True:
        quarantine_path = quarantine_dir / (
            f"{source_path.stem}.{uuid4().hex}{source_path.suffix}"
        )
        quarantine_created = False
        try:
            with source_path.open("rb") as source_file:
                with quarantine_path.open("xb") as quarantine_file:
                    quarantine_created = True
                    shutil.copyfileobj(source_file, quarantine_file)
            break
        except FileExistsError:
            continue
        except OSError:
            if quarantine_created:
                try:
                    quarantine_path.unlink()
                except FileNotFoundError:
                    pass
                except OSError:
                    logger.exception(
                        "Could not remove incomplete quarantine copy %s",
                        quarantine_path,
                    )
            logger.exception("Could not quarantine invalid landing file %s", source_path)
            raise

    try:
        source_path.unlink()
    except OSError:
        logger.exception(
            "Quarantined copy %s was created, but source %s could not be removed",
            quarantine_path,
            source_path,
        )
        raise

    logger.error(
        "Invalid landing file %s was quarantined to %s: %s",
        source_path,
        quarantine_path,
        reason,
    )
    raise ValueError(
        f"Invalid landing file {source_path}; quarantined to {quarantine_path}: {reason}"
    )


def _field_names_mismatch(actual_fields, expected_fields, format_name):
    actual_fields = actual_fields or []
    duplicates = sorted(
        field for field in set(actual_fields) if actual_fields.count(field) > 1
    )
    missing = sorted(set(expected_fields) - set(actual_fields))
    unexpected = sorted(set(actual_fields) - set(expected_fields))

    if duplicates or missing or unexpected or len(actual_fields) != len(expected_fields):
        details = []
        if missing:
            details.append(f"missing fields: {missing}")
        if unexpected:
            details.append(f"unexpected fields: {unexpected}")
        if duplicates:
            details.append(f"duplicate fields: {duplicates}")
        if not details:
            details.append(
                f"expected {len(expected_fields)} fields, got {len(actual_fields)}"
            )
        return f"{format_name} schema mismatch ({'; '.join(details)})"

    return None


def read_csv(path, encoding="UTF-8", delimiter=",", expected_columns=None):
    try:
        csvfile = open(path, encoding=encoding, newline="")
    except FileNotFoundError:
        logger.error(f"File does not exist: {path}")
        return []

    with csvfile:
        reader = csv.DictReader(csvfile, delimiter=delimiter)
        mismatch = None
        if expected_columns is not None:
            mismatch = _field_names_mismatch(
                reader.fieldnames, expected_columns, "CSV"
            )

        rows = []
        if mismatch is None:
            for row in reader:
                if expected_columns is not None:
                    missing_values = [
                        field for field, value in row.items()
                        if field is not None and value is None
                    ]
                    extra_values = row.get(None)
                    if missing_values or extra_values:
                        details = []
                        if missing_values:
                            details.append(f"missing values for fields: {missing_values}")
                        if extra_values:
                            details.append(f"unexpected values: {extra_values}")
                        mismatch = (
                            "CSV row width mismatch at line "
                            f"{reader.line_num} ({'; '.join(details)})"
                        )
                        break
                rows.append(row)

    if mismatch is not None:
        _quarantine_invalid_file(path, mismatch)
    return rows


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


def read_json(path, expected_fields=None):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if expected_fields is not None:
        if not isinstance(data, dict):
            _quarantine_invalid_file(path, "JSON top level must be an object")

        for record_name, record in data.items():
            if not isinstance(record, dict):
                _quarantine_invalid_file(
                    path,
                    f"JSON record {record_name!r} must be an object",
                )
            mismatch = _field_names_mismatch(
                list(record),
                expected_fields,
                f"JSON record {record_name!r}",
            )
            if mismatch is not None:
                _quarantine_invalid_file(path, mismatch)

    return data


def check_path_exists(path):
    return os.path.exists(path)