import unittest
from pathlib import Path
from unittest.mock import patch

from src.gold import dim_company


class TestDimCompany(unittest.TestCase):
    def test_process_reads_silver_company_and_processes_gold_dimension(self):
        project_root = Path(dim_company.__file__).resolve().parents[2]
        silver_path = project_root / "assets" / "silver" / "company.csv"
        dimension_path = project_root / "assets" / "gold" / "dim_company.csv"
        data = [{"company_name": "Acme", "industry": "Software"}]

        with patch.object(dim_company, "read_csv", return_value=data) as read_csv:
            with patch.object(dim_company, "process_dimension") as process_dimension:
                dim_company.process()

        read_csv.assert_called_once_with(silver_path)
        process_dimension.assert_called_once()

        kwargs = process_dimension.call_args.kwargs
        self.assertEqual(kwargs["path"], dimension_path)
        self.assertEqual(kwargs["sk"], "SK_DIM_COMPANY")
        self.assertEqual(kwargs["natural_key"], "COMPANY_NAME")
        self.assertFalse(kwargs["overwrite"])
        self.assertIs(kwargs["data"], data)

        self.assertEqual(
            kwargs["columns"],
            [
                "SK_DIM_COMPANY",
                "COMPANY_NAME",
                "FOUNDED_YEAR",
                "HQ_LOCATION",
                "EMPLOYEE_COUNT",
                "COMPANY_SIZE_CATEGORY",
                "IS_PUBLIC",
                "INDUSTRY_NAME",
                "STOCK_TICKER",
                "_INSERTED_AT",
                "_UPDATED_AT",
            ],
        )
        self.assertEqual(
            kwargs["remmaped_columns"],
            {
                "company_name": "COMPANY_NAME",
                "founded_year": "FOUNDED_YEAR",
                "headquarters": "HQ_LOCATION",
                "employee_count": "EMPLOYEE_COUNT",
                "company_size_category": "COMPANY_SIZE_CATEGORY",
                "is_public": "IS_PUBLIC",
                "industry": "INDUSTRY_NAME",
                "stock_ticker": "STOCK_TICKER",
            },
        )

    def test_process_does_not_process_dimension_when_read_csv_fails(self):
        with patch.object(
            dim_company, "read_csv", side_effect=RuntimeError("read failed")
        ):
            with patch.object(dim_company, "process_dimension") as process_dimension:
                with self.assertRaisesRegex(RuntimeError, "read failed"):
                    dim_company.process()

        process_dimension.assert_not_called()


if __name__ == "__main__":
    unittest.main()
