import unittest
from datetime import datetime

from src.utils.data_transformation import parse_date_string


class TestTransformations(unittest.TestCase):
    def test_parse_american_format(self):

        self.assertEqual(parse_date_string("07/15/2024"), datetime(2024, 7, 15, 0, 0, 0))
        self.assertEqual(parse_date_string("11/13/2024"), datetime(2024, 11, 13, 0, 0, 0))
        self.assertEqual(parse_date_string("01/05/2024"), datetime(2024, 1, 5, 0, 0, 0))
        self.assertEqual(parse_date_string("08/04/2024"), datetime(2024, 8, 4, 0, 0, 0))
        self.assertEqual(parse_date_string("10/28/2024"), datetime(2024, 10, 28, 0, 0, 0))

    def test_parse_american_dashes_format(self):

        self.assertEqual(parse_date_string("07-15-2024"), datetime(2024, 7, 15, 0, 0, 0))
        self.assertEqual(parse_date_string("11-13-2024"), datetime(2024, 11, 13, 0, 0, 0))
        self.assertEqual(parse_date_string("01-05-2024"), datetime(2024, 1, 5, 0, 0, 0))
        self.assertEqual(parse_date_string("08-04-2024"), datetime(2024, 8, 4, 0, 0, 0))
        self.assertEqual(parse_date_string("10-28-2024"), datetime(2024, 10, 28, 0, 0, 0))

    def test_parse_literal_month_with_abbreviation(self):

        self.assertEqual(parse_date_string("25 Feb 2024"), datetime(2024, 2, 25, 0, 0, 0))
        self.assertEqual(parse_date_string("21 Oct 2023"), datetime(2023, 10, 21, 0, 0, 0))
        self.assertEqual(parse_date_string("03 Jul 2024"), datetime(2024, 7, 3, 0, 0, 0))

    def test_parse_literal_month(self):

        self.assertEqual(parse_date_string("January 11, 2020"), datetime(2020, 1, 11, 0, 0, 0))
        self.assertEqual(parse_date_string("December 02, 2024"), datetime(2024, 12, 2, 0, 0, 0))
        self.assertEqual(parse_date_string("September 04, 2024"), datetime(2024, 9, 4, 0, 0, 0))


    def test_parse_ISO_format(self):

        self.assertEqual(parse_date_string("2024-04-08"), datetime(2024, 4, 8, 0, 0, 0))
        self.assertEqual(parse_date_string("2024-12-23"), datetime(2024, 12, 23, 0, 0, 0))
        self.assertEqual(parse_date_string("2024-11-07"), datetime(2024, 11, 7, 0, 0, 0))

    def test_parse_timestamp_format(self):

        self.assertEqual(parse_date_string("2024-03-06T00:00:00Z"), datetime(2024, 3, 6, 0, 0, 0))
        self.assertEqual(parse_date_string("2024-03-26T00:00:00Z"), datetime(2024, 3, 26, 0, 0, 0))
        self.assertEqual(parse_date_string("2020-05-22T00:00:00Z"), datetime(2020, 5, 22, 0, 0, 0))

    def test_parse_latin_america_format(self):

        self.assertEqual(parse_date_string("17-09-2024"), datetime(2024, 9, 17, 0, 0, 0))
        self.assertEqual(parse_date_string("01-05-2024"), datetime(2024, 1, 5, 0, 0, 0))
        self.assertEqual(parse_date_string("27-02-2020"), datetime(2020, 2, 27, 0, 0, 0))


if __name__ == "__main__":
    unittest.main()
