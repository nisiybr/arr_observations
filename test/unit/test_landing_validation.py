import csv
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src.bronze import article, company
from src.utils.file_handler import read_csv, read_json


class TestLandingValidation(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.landing_dir = self.root / "assets" / "landing"
        self.landing_dir.mkdir(parents=True)

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_csv(self, name, columns, values):
        path = self.landing_dir / name
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(columns)
            writer.writerow(values)
        return path

    def write_json(self, name, data):
        path = self.landing_dir / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def assert_quarantined(self, source_path, payload, operation, message):
        quarantine_dir = self.root / "assets" / "quarantine"
        previous_files = (
            set(quarantine_dir.glob("*")) if quarantine_dir.exists() else set()
        )

        with self.assertLogs("src.utils.file_handler", level="ERROR") as logs:
            with self.assertRaisesRegex(ValueError, message):
                operation()

        self.assertTrue(any("quarantined" in entry for entry in logs.output))
        self.assertFalse(source_path.exists())
        new_files = set(quarantine_dir.glob("*")) - previous_files
        self.assertEqual(len(new_files), 1)
        self.assertEqual(next(iter(new_files)).read_text(encoding="utf-8"), payload)

    def test_csv_accepts_expected_fields_in_any_order(self):
        columns = article.ARTICLE_LANDING_COLUMNS
        values = [f"value-{index}" for index in range(len(columns))]
        values[5] = ""
        path = self.write_csv("valid.csv", columns[::-1], values[::-1])

        rows = read_csv(path, expected_columns=columns)

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["article_id"], values[0])

    def test_csv_quarantines_mismatched_header(self):
        columns = article.ARTICLE_LANDING_COLUMNS
        path = self.write_csv(
            "header.csv", columns[:-1], ["value"] * (len(columns) - 1)
        )
        payload = path.read_text(encoding="utf-8")

        self.assert_quarantined(
            path,
            payload,
            lambda: read_csv(path, expected_columns=columns),
            "CSV schema mismatch",
        )

    def test_csv_quarantines_rows_with_extra_or_missing_values(self):
        columns = article.ARTICLE_LANDING_COLUMNS
        values = ["value"] * len(columns)

        for name, row_values in (
            ("extra.csv", values + ["unexpected"]),
            ("missing.csv", values[:-1]),
        ):
            with self.subTest(name=name):
                path = self.write_csv(name, columns, row_values)
                payload = path.read_text(encoding="utf-8")
                self.assert_quarantined(
                    path,
                    payload,
                    lambda: read_csv(path, expected_columns=columns),
                    "CSV row width mismatch",
                )

    def test_quarantine_preserves_repeated_filenames(self):
        columns = article.ARTICLE_LANDING_COLUMNS[:-1]
        payloads = []
        identifiers = (
            SimpleNamespace(hex="same"),
            SimpleNamespace(hex="same"),
            SimpleNamespace(hex="next"),
        )
        with patch("src.utils.file_handler.uuid4", side_effect=identifiers):
            for marker in ("first", "second"):
                path = self.write_csv(
                    "repeated.csv", columns, [marker] * len(columns)
                )
                payload = path.read_text(encoding="utf-8")
                payloads.append(payload)
                self.assert_quarantined(
                    path,
                    payload,
                    lambda: read_csv(
                        path, expected_columns=article.ARTICLE_LANDING_COLUMNS
                    ),
                    "CSV schema mismatch",
                )

        quarantined = list(
            (self.root / "assets" / "quarantine").glob("repeated.*.csv")
        )
        self.assertEqual(len(quarantined), 2)
        self.assertEqual(
            {path.read_text(encoding="utf-8") for path in quarantined},
            set(payloads),
        )

    def test_json_accepts_expected_record_fields(self):
        fields = company.COMPANY_METADATA_FIELDS
        record = {field: f"value-{index}" for index, field in enumerate(fields)}
        record = dict(reversed(list(record.items())))
        path = self.write_json("valid.json", {"Example Company": record})

        self.assertEqual(
            read_json(path, expected_fields=fields),
            {"Example Company": record},
        )

    def test_json_quarantines_records_with_extra_or_missing_fields(self):
        fields = company.COMPANY_METADATA_FIELDS
        record = {field: f"value-{index}" for index, field in enumerate(fields)}
        cases = (
            ("extra.json", {**record, "extra_field": "unexpected"}),
            ("missing.json", {field: value for field, value in list(record.items())[1:]}),
        )

        for name, invalid_record in cases:
            with self.subTest(name=name):
                path = self.write_json(name, {"Example Company": invalid_record})
                payload = path.read_text(encoding="utf-8")
                self.assert_quarantined(
                    path,
                    payload,
                    lambda: read_json(path, expected_fields=fields),
                    "JSON record",
                )

    def test_article_bronze_process_quarantines_invalid_landing_csv(self):
        columns = article.ARTICLE_LANDING_COLUMNS[:-1]
        source_path = self.write_csv("tech_news.csv", columns, ["value"] * len(columns))
        payload = source_path.read_text(encoding="utf-8")
        module_path = self.root / "src" / "bronze" / "article.py"

        with patch("src.bronze.article.Path", return_value=module_path):
            self.assert_quarantined(
                source_path,
                payload,
                article.process,
                "CSV schema mismatch",
            )

    def test_company_bronze_process_quarantines_invalid_landing_json(self):
        fields = company.COMPANY_METADATA_FIELDS
        record = {field: f"value-{index}" for index, field in enumerate(fields)}
        record["extra_field"] = "unexpected"
        source_path = self.write_json("company_metadata.json", {"Example": record})
        payload = source_path.read_text(encoding="utf-8")
        module_path = self.root / "src" / "bronze" / "company.py"

        with patch("src.bronze.company.Path", return_value=module_path):
            self.assert_quarantined(
                source_path,
                payload,
                company.process,
                "JSON record",
            )


if __name__ == "__main__":
    unittest.main()
