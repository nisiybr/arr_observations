import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import call, patch

from src.gold import fact_arr


class TestFactArr(unittest.TestCase):
    def test_process_builds_fact_rows_and_writes_gold_fact(self):
        project_root = Path(fact_arr.__file__).resolve().parents[2]
        arr_path = project_root / "assets" / "silver" / "article.csv"
        dim_date_path = project_root / "assets" / "gold" / "dim_date.csv"
        dim_article_path = project_root / "assets" / "gold" / "dim_article.csv"
        dim_company_path = project_root / "assets" / "gold" / "dim_company.csv"
        fact_arr_path = project_root / "assets" / "gold" / "fact_arr.csv"

        arr = [
            {
                "company_name": "Acme",
                "company_age": "10",
                "revenue": "125.0",
                "published_date": "2026-01-15 00:00:00",
                "article_id": "article-1",
            },
            {
                "company_name": "Missing Co",
                "company_age": "3",
                "revenue": "0",
                "published_date": "2026-02-20 00:00:00",
                "article_id": "article-missing",
            },
        ]
        dim_dates = [{"DAT_DATETIME": "2026-01-15 00:00:00", "SK_DIM_DATE": "101"}]
        dim_articles = [{"ARTICLE_CODE": "article-1", "SK_DIM_ARTICLE": "201"}]
        dim_companies = [{"COMPANY_NAME": "Acme", "SK_DIM_COMPANY": "301"}]
        inserted_at = datetime(2026, 12, 21, 22, 53, 6)

        with patch.object(
            fact_arr,
            "read_csv",
            side_effect=[arr, dim_dates, dim_articles, dim_companies],
        ) as read_csv:
            with patch.object(fact_arr, "datetime") as mock_datetime:
                mock_datetime.now.return_value = inserted_at
                with patch.object(fact_arr, "write_csv") as write_csv:
                    fact_arr.process()

        self.assertEqual(
            read_csv.call_args_list,
            [
                call(arr_path),
                call(dim_date_path),
                call(dim_article_path),
                call(dim_company_path),
            ],
        )

        write_csv.assert_called_once()
        path, columns, rows = write_csv.call_args.args
        self.assertEqual(path, fact_arr_path)
        self.assertEqual(
            columns,
            [
                "SK_DIM_DATE",
                "SK_DIM_ARTICLE",
                "SK_DIM_COMPANY",
                "COMPANY_NAME",
                "COMPANY_AGE",
                "VL_ARR_USD",
                "_INSERTED_AT",
            ],
        )
        self.assertEqual(
            rows,
            [
                {
                    "SK_DIM_DATE": "101",
                    "SK_DIM_ARTICLE": "201",
                    "SK_DIM_COMPANY": "301",
                    "COMPANY_NAME": "Acme",
                    "COMPANY_AGE": "10",
                    "VL_ARR_USD": "125.0",
                    "_INSERTED_AT": inserted_at,
                }
            ],
        )

    def test_process_assigns_unknown_surrogate_keys(self):
        arr = [
            {
                "company_name": "Unknown",
                "company_age": "4",
                "revenue": "500",
                "published_date": "2026-03-01 00:00:00",
                "article_id": "unknown-article",
            }
        ]
        inserted_at = datetime(2026, 12, 21, 22, 53, 6)

        with patch.object(
            fact_arr,
            "read_csv",
            side_effect=[arr, [], [], []],
        ):
            with patch.object(fact_arr, "datetime") as mock_datetime:
                mock_datetime.now.return_value = inserted_at
                with patch.object(fact_arr, "write_csv") as write_csv:
                    fact_arr.process()

        rows = write_csv.call_args.args[2]
        self.assertEqual(rows[0]["SK_DIM_DATE"], -1)
        self.assertEqual(rows[0]["SK_DIM_ARTICLE"], -1)
        self.assertEqual(rows[0]["SK_DIM_COMPANY"], -1)

    def test_process_skips_rows_with_invalid_revenue_and_logs_warning(self):
        arr = [
            {
                "company_name": "Acme",
                "company_age": "10",
                "revenue": "unknown",
                "published_date": "2026-01-15 00:00:00",
                "article_id": "article-1",
            }
        ]

        with patch.object(
            fact_arr,
            "read_csv",
            side_effect=[arr, [], [], []],
        ):
            with self.assertLogs(fact_arr.logger, level="WARNING") as logs:
                with patch.object(fact_arr, "write_csv") as write_csv:
                    fact_arr.process()

        self.assertTrue(any("Erro ao converter" in message for message in logs.output))
        self.assertEqual(write_csv.call_args.args[2], [])

    def test_process_propagates_read_csv_failure(self):
        with patch.object(
            fact_arr,
            "read_csv",
            side_effect=RuntimeError("read failed"),
        ):
            with patch.object(fact_arr, "write_csv") as write_csv:
                with self.assertRaisesRegex(RuntimeError, "read failed"):
                    fact_arr.process()

        write_csv.assert_not_called()


if __name__ == "__main__":
    unittest.main()
