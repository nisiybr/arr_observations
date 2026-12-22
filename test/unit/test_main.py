import csv
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from src import main
from src.bronze import article, company


class TestBronzeOrchestration(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        (self.root / "assets" / "landing").mkdir(parents=True)
        self.article_source = (
            self.root / "assets" / "landing" / "tech_news.csv"
        )
        self.company_source = (
            self.root / "assets" / "landing" / "company_metadata.json"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def configure_processors(self):
        article_module_path = self.root / "src" / "bronze" / "article.py"
        company_module_path = self.root / "src" / "bronze" / "company.py"
        article_path_patch = patch(
            "src.bronze.article.Path", return_value=article_module_path
        )
        company_path_patch = patch(
            "src.bronze.company.Path", return_value=company_module_path
        )
        article_path_patch.start()
        company_path_patch.start()
        self.addCleanup(article_path_patch.stop)
        self.addCleanup(company_path_patch.stop)
        self.article_process_patch = patch(
            "src.main.process_bronze_article", article.process
        )
        self.company_process_patch = patch(
            "src.main.process_bronze_company", company.process
        )
        self.article_process_patch.start()
        self.company_process_patch.start()
        self.addCleanup(self.article_process_patch.stop)
        self.addCleanup(self.company_process_patch.stop)

    def write_article(self, valid):
        columns = article.ARTICLE_LANDING_COLUMNS
        if not valid:
            columns = columns[:-1]
        with self.article_source.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(columns)
            writer.writerow(["value"] * len(columns))

    def write_company(self, valid):
        fields = company.COMPANY_METADATA_FIELDS
        record = {field: f"value-{index}" for index, field in enumerate(fields)}
        if not valid:
            record.pop(fields[-1])
        self.company_source.write_text(
            json.dumps({"Example": record}), encoding="utf-8"
        )

    def test_bronze_processors_run_concurrently(self):
        barrier = threading.Barrier(2)
        article_process = Mock(side_effect=lambda: barrier.wait(timeout=2))
        company_process = Mock(side_effect=lambda: barrier.wait(timeout=2))

        with (
            patch("src.main.process_bronze_article", article_process),
            patch("src.main.process_bronze_company", company_process),
        ):
            main.process_bronze_inputs()

        article_process.assert_called_once_with()
        company_process.assert_called_once_with()

    def test_one_invalid_input_is_quarantined_and_other_is_processed(self):
        self.write_article(valid=False)
        self.write_company(valid=True)
        article_payload = self.article_source.read_bytes()
        self.configure_processors()

        with self.assertRaisesRegex(ValueError, "CSV schema mismatch"):
            main.process_bronze_inputs()

        quarantine_files = list((self.root / "assets" / "quarantine").iterdir())
        self.assertEqual(len(quarantine_files), 1)
        self.assertEqual(quarantine_files[0].read_bytes(), article_payload)
        self.assertFalse(self.article_source.exists())
        self.assertFalse(self.company_source.exists())
        self.assertEqual(
            len(
                list(
                    (self.root / "assets" / "processed").rglob(
                        "*_company_metadata.json"
                    )
                )
            ),
            1,
        )
        self.assertTrue((self.root / "assets" / "bronze" / "company.csv").exists())
        self.assertFalse((self.root / "assets" / "bronze" / "article.csv").exists())

    def test_both_invalid_inputs_are_quarantined(self):
        self.write_article(valid=False)
        self.write_company(valid=False)
        self.configure_processors()

        with self.assertRaises(ValueError):
            main.process_bronze_inputs()

        quarantine_files = list((self.root / "assets" / "quarantine").iterdir())
        self.assertEqual(len(quarantine_files), 2)
        self.assertFalse(self.article_source.exists())
        self.assertFalse(self.company_source.exists())
        self.assertFalse((self.root / "assets" / "bronze").exists())
        self.assertFalse((self.root / "assets" / "processed").exists())

    def test_company_failure_does_not_prevent_article_processing(self):
        self.write_article(valid=True)
        self.write_company(valid=False)
        company_payload = self.company_source.read_bytes()
        self.configure_processors()

        with self.assertRaisesRegex(ValueError, "JSON record"):
            main.process_bronze_inputs()

        quarantine_files = list((self.root / "assets" / "quarantine").iterdir())
        self.assertEqual(len(quarantine_files), 1)
        self.assertEqual(quarantine_files[0].read_bytes(), company_payload)
        self.assertFalse(self.article_source.exists())
        self.assertFalse(self.company_source.exists())
        self.assertEqual(
            len(
                list(
                    (self.root / "assets" / "processed").rglob("*_tech_news.csv")
                )
            ),
            1,
        )
        self.assertTrue((self.root / "assets" / "bronze" / "article.csv").exists())
        self.assertFalse((self.root / "assets" / "bronze" / "company.csv").exists())

    def test_downstream_steps_are_skipped_if_bronze_fails(self):
        with (
            patch("src.main.process_create_table"),
            patch("src.main.process_bronze_article", side_effect=ValueError("invalid")),
            patch("src.main.process_bronze_company"),
            patch("src.main.process_silver_company") as silver_company,
            patch("src.main.process_silver_article") as silver_article,
            patch("src.main.process_dim_date") as dim_date,
            patch("src.main.process_dim_company") as dim_company,
            patch("src.main.process_dim_article") as dim_article,
            patch("src.main.process_fact_arr") as fact_arr,
            patch("src.main.process_load_data") as load_data,
            patch("src.main.process_diamond") as diamond,
        ):
            with self.assertRaisesRegex(ValueError, "invalid"):
                main.main()

        silver_company.assert_not_called()
        silver_article.assert_not_called()
        dim_date.assert_not_called()
        dim_company.assert_not_called()
        dim_article.assert_not_called()
        fact_arr.assert_not_called()
        load_data.assert_not_called()
        diamond.assert_not_called()


if __name__ == "__main__":
    unittest.main()
