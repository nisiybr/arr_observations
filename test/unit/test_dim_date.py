import unittest
import runpy
from pathlib import Path
from unittest.mock import patch

from src.gold import dim_date


class TestDimDate(unittest.TestCase):
    def test_get_quarter_returns_quarter_for_each_month_group(self):
        expected_quarters = {
            1: 1,
            3: 1,
            4: 2,
            6: 2,
            7: 3,
            9: 3,
            10: 4,
            12: 4,
            13: None,
        }

        for month, expected in expected_quarters.items():
            with self.subTest(month=month):
                self.assertEqual(dim_date.get_quarter(month), expected)

    def test_get_semester_returns_semester_for_each_month_group(self):
        expected_semesters = {
            1: 1,
            6: 1,
            7: 2,
            12: 2,
            13: None,
        }

        for month, expected in expected_semesters.items():
            with self.subTest(month=month):
                self.assertEqual(dim_date.get_semester(month), expected)

    def test_process_writes_complete_calendar_with_date_attributes(self):
        project_root = Path(dim_date.__file__).resolve().parents[2]
        expected_path = project_root / "assets" / "gold" / "dim_date.csv"

        with patch.object(dim_date, "write_csv") as write_csv:
            dim_date.process()

        write_csv.assert_called_once()
        path, columns, calendar = write_csv.call_args.args
        self.assertEqual(path, expected_path)
        self.assertEqual(
            columns,
            [
                "SK_DIM_DATE",
                "DAT_DATE",
                "DAT_DATETIME",
                "YEAR",
                "MONTH",
                "DAY",
                "QUARTER",
                "SEMESTER",
                "DAY_OF_WEEK",
                "MONTH_FULL_NAME",
                "MONTH_ABR",
            ],
        )
        self.assertEqual(len(calendar), 2557)
        self.assertEqual(
            calendar[0],
            {
                "SK_DIM_DATE": 20200101,
                "DAT_DATE": "2020-01-01",
                "DAT_DATETIME": "2020-01-01 00:00:00",
                "YEAR": 2020,
                "MONTH": 1,
                "DAY": 1,
                "QUARTER": 1,
                "SEMESTER": 1,
                "DAY_OF_WEEK": "Wednesday",
                "MONTH_FULL_NAME": "January",
                "MONTH_ABR": "Jan",
            },
        )

        leap_day = next(row for row in calendar if row["DAT_DATE"] == "2024-02-29")
        self.assertEqual(leap_day["SK_DIM_DATE"], 20240229)
        self.assertEqual(leap_day["QUARTER"], 1)
        self.assertEqual(leap_day["SEMESTER"], 1)
        self.assertEqual(calendar[-1]["DAT_DATE"], "2026-12-31")
        self.assertEqual(calendar[-1]["QUARTER"], 4)
        self.assertEqual(calendar[-1]["SEMESTER"], 2)

    def test_running_as_script_generates_calendar(self):
        with patch("src.utils.file_handler.write_csv") as write_csv:
            runpy.run_path(dim_date.__file__, run_name="__main__")

        write_csv.assert_called_once()
        self.assertEqual(len(write_csv.call_args.args[2]), 2557)


if __name__ == "__main__":
    unittest.main()
