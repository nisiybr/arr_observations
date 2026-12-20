import unittest
from datetime import datetime

from src.utils.data_transformation import parse_date_string, summarize_category,explode_json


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

    def test_summarize_category(self):
        self.assertEqual(summarize_category("Financial Technology"), "FINTECH")
        self.assertEqual(summarize_category("Software"), "SOFTWARE")
        self.assertEqual(summarize_category("Analytics"), "DATA")
        self.assertEqual(summarize_category("Artificial Intelligence"), "AI_ML")
        self.assertEqual(summarize_category("FinTech"), "FINTECH")
        self.assertEqual(summarize_category("Security"), "SECURITY")
        self.assertEqual(summarize_category("AI & ML"), "AI_ML")
        self.assertEqual(summarize_category("Finance"), "FINTECH")
        self.assertEqual(summarize_category("AI/ML"), "AI_ML")
        self.assertEqual(summarize_category("Cloud Computing"), "CLOUD")
        self.assertEqual(summarize_category("Enterprise Software"), "SOFTWARE")
        self.assertEqual(summarize_category("Big Data"), "DATA")
        self.assertEqual(summarize_category("Data Analytics"), "DATA")
        self.assertEqual(summarize_category("SaaS"), "SOFTWARE")
        self.assertEqual(summarize_category("Cloud"), "CLOUD")
        self.assertEqual(summarize_category("InfoSec"), "SECURITY")
        self.assertEqual(summarize_category("Machine Learning"), "AI_ML")
        self.assertEqual(summarize_category("Cloud Services"), "CLOUD")
        self.assertEqual(summarize_category("Cybersecurity"), "SECURITY")

    def test_explode_json(self):
        json = { "OpenAI": { "founded_year": 2006, "headquarters": "Austin, TX", "employee_count": 12793, "industry": "Data Analytics", "is_public": False, "stock_ticker": "OPEN" }, "Anthropic": { "founded_year": 2006, "headquarters": "San Francisco, CA", "employee_count": 43747, "industry": "FinTech", "is_public": False, "stock_ticker": None } }
        self.assertDictEqual(
            explode_json(json)[0], 
                {
                    "company_name": "OpenAI",
                    "founded_year": 2006,
                    "headquarters": "Austin, TX",
                    "employee_count": 12793,
                    "industry": "Data Analytics",
                    "is_public": False,
                    "stock_ticker": "OPEN"
                }    
        )
        self.assertDictEqual(
            explode_json(json)[1], 
                {
                    "company_name": "Anthropic",
                    "founded_year": 2006,
                    "headquarters": "San Francisco, CA",
                    "employee_count": 43747,
                    "industry": "FinTech",
                    "is_public": False,
                    "stock_ticker": None
                }    
        )        
        




if __name__ == "__main__":
    unittest.main()
