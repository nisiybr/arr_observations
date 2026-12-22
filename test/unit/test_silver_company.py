import unittest
from pathlib import Path
from unittest.mock import patch

from src.silver import company


class TestSilverCompany(unittest.TestCase):
    def test_process_enriches_deduplicates_and_writes_company(self):
        project_root = Path(company.__file__).resolve().parents[2]
        source_path = project_root / "assets" / "bronze" / "company.csv"
        target_path = project_root / "assets" / "silver" / "company.csv"
        rows = [
            {
                "company_name": "OpenAI",
                "employee_count": "12793",
                "industry": "Data Analytics",
                "stock_ticker": "open",
            }
        ]

        with patch.object(company, "read_csv", return_value=rows) as read_csv:
            with patch.object(
                company, "get_company_size", return_value="medium"
            ) as get_company_size:
                with patch.object(
                    company, "summarize_category", return_value="DATA"
                ) as summarize_category:
                    with patch.object(
                        company,
                        "get_most_recent_row",
                        return_value=rows,
                    ) as get_most_recent_row:
                        with patch.object(company, "write_csv") as write_csv:
                            company.process()

        read_csv.assert_called_once_with(source_path)
        get_company_size.assert_called_once_with("12793")
        summarize_category.assert_called_once_with("Data Analytics")
        get_most_recent_row.assert_called_once_with(
            source=rows,
            strong_key="company_name",
        )

        write_csv.assert_called_once()
        kwargs = write_csv.call_args.kwargs
        self.assertEqual(kwargs["path"], target_path)
        self.assertIs(kwargs["data"], rows)
        self.assertEqual(
            kwargs["columns"],
            [
                "company_name",
                "founded_year",
                "headquarters",
                "employee_count",
                "company_size_category",
                "industry",
                "original_industry",
                "is_public",
                "stock_ticker",
                "batch_id",
                "ingested_at",
            ],
        )

        self.assertEqual(rows[0]["company_name"], "OPENAI")
        self.assertEqual(rows[0]["company_size_category"], "medium")
        self.assertEqual(rows[0]["original_industry"], "Data Analytics")
        self.assertEqual(rows[0]["industry"], "DATA")
        self.assertEqual(rows[0]["stock_ticker"], "OPEN")

    def test_process_sets_not_informed_for_invalid_employee_count(self):
        rows = [
            {
                "company_name": "Acme",
                "employee_count": "unknown",
                "industry": "Software",
                "stock_ticker": "",
            }
        ]

        with patch.object(company, "read_csv", return_value=rows):
            with patch.object(
                company,
                "get_company_size",
                side_effect=ValueError("invalid employee count"),
            ):
                with patch.object(
                    company, "summarize_category", return_value="SOFTWARE"
                ):
                    with patch.object(
                        company, "get_most_recent_row", return_value=rows
                    ):
                        with patch.object(company, "write_csv"):
                            with patch("builtins.print") as print_mock:
                                company.process()

        self.assertEqual(rows[0]["company_size_category"], "NOT INFORMED")
        self.assertEqual(rows[0]["stock_ticker"], "NOT INFORMED")
        print_mock.assert_called_once()
        self.assertEqual(str(print_mock.call_args.args[0]), "invalid employee count")

    def test_process_sets_not_informed_for_none_stock_ticker(self):
        rows = [
            {
                "company_name": "Acme",
                "employee_count": "500",
                "industry": "SaaS",
                "stock_ticker": None,
            }
        ]

        with patch.object(company, "read_csv", return_value=rows):
            with patch.object(company, "get_company_size", return_value="small"):
                with patch.object(
                    company, "summarize_category", return_value="SOFTWARE"
                ):
                    with patch.object(
                        company, "get_most_recent_row", return_value=rows
                    ):
                        with patch.object(company, "write_csv"):
                            company.process()

        self.assertEqual(rows[0]["stock_ticker"], "NOT INFORMED")

    def test_process_propagates_read_csv_failure(self):
        with patch.object(
            company,
            "read_csv",
            side_effect=RuntimeError("read failed"),
        ):
            with patch.object(company, "write_csv") as write_csv:
                with patch.object(company, "get_most_recent_row") as get_most_recent_row:
                    with self.assertRaisesRegex(RuntimeError, "read failed"):
                        company.process()

        get_most_recent_row.assert_not_called()
        write_csv.assert_not_called()


if __name__ == "__main__":
    unittest.main()
