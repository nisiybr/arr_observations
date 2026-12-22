import unittest
from datetime import datetime
from unittest.mock import patch

from src.utils.data_transformation import (
    cast_string_to_integer,
    explode_json,
    get_clean_money_value,
    get_company_age_at_published_date,
    get_company_name_from_aliases,
    get_company_size,
    get_currency_type,
    get_most_recent_row,
    get_multiplier,
    convert_currency,
    parse_date_string,
    process_dimension,
    summarize_category,
)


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

    def test_get_currency_type(self):
        self.assertEqual(get_currency_type({"value": "USD 10"}, "value"), "USD")
        self.assertEqual(get_currency_type({"value": "$10"}, "value"), "USD")
        self.assertEqual(get_currency_type({"value": "¥10"}, "value"), "JPY")
        self.assertEqual(get_currency_type({"value": "£10"}, "value"), "GBP")
        self.assertEqual(get_currency_type({"value": "€10"}, "value"), "EUR")
        self.assertEqual(get_currency_type({"value": "10"}, "value"), "NOT REGISTERED")

    def test_cast_string_to_integer(self):
        self.assertEqual(cast_string_to_integer("123.0"), 123)
        self.assertEqual(cast_string_to_integer("-4"), -4)
        with self.assertRaises(ValueError):
            cast_string_to_integer("abc")
        with self.assertRaises(ValueError):
            cast_string_to_integer(None)

    def test_get_multiplier(self):
        self.assertEqual(get_multiplier("$10M"), 1_000_000)
        self.assertEqual(get_multiplier("2 million"), 1_000_000)
        self.assertEqual(get_multiplier("$3B"), 1_000_000_000)
        self.assertEqual(get_multiplier("4 billion"), 1_000_000_000)
        self.assertEqual(get_multiplier("5T"), 1_000_000_000_000)
        self.assertEqual(get_multiplier("6 trillion"), 1_000_000_000_000)
        self.assertEqual(get_multiplier("$7"), 1)

    def test_get_clean_money_value(self):
        self.assertEqual(get_clean_money_value(""), (None, False))
        self.assertEqual(get_clean_money_value("$10M"), (10_000_000, False))
        self.assertEqual(get_clean_money_value("$10M-$20M"), (15_000_000, True))
        self.assertEqual(get_clean_money_value("$1,000"), (1_000, False))
        self.assertEqual(get_clean_money_value("invalid"), (None, None))

    def test_convert_currency(self):
        self.assertEqual(convert_currency(100, "USD", "USD"), (100, 1))
        self.assertEqual(convert_currency(100, "EUR", "USD"), (110, 1.1))
        self.assertEqual(convert_currency(100, "GBP", "USD"), (127, 1.27))
        converted, rate = convert_currency(150, "JPY", "USD")
        self.assertEqual(converted, 1)
        self.assertEqual(rate, 1 / 150)
        self.assertEqual(convert_currency(100, "NOT REGISTERED", "USD"), (None, None))
        self.assertEqual(convert_currency(100, "USD", "NOT REGISTERED"), (None, None))

    def test_summarize_category_unknown(self):
        self.assertIsNone(summarize_category("Unknown Category"))

    def test_get_company_size(self):
        self.assertEqual(get_company_size("500"), "small")
        self.assertEqual(get_company_size("9999.0"), "small")
        self.assertEqual(get_company_size("10000"), "medium")
        self.assertEqual(get_company_size("30000"), "large")
        self.assertIsNone(get_company_size("not available"))
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            get_company_size("-1")

    def test_get_company_name_from_aliases(self):
        self.assertEqual(get_company_name_from_aliases("AWS"), "AMAZON WEB SERVICES")
        self.assertEqual(get_company_name_from_aliases("Microsoft"), "Microsoft")

    def test_get_company_age_at_published_date(self):
        self.assertEqual(get_company_age_at_published_date(2010, 2024), 14)
        self.assertIsNone(get_company_age_at_published_date(None, 2024))
        self.assertIsNone(get_company_age_at_published_date(2010, None))

    def test_process_dimension_create_mode(self):
        data = [{"name": "Acme", "value": "10"}]
        remapped = {"name": "NAME", "value": "VALUE"}
        columns = ["SK_DIM", "NAME", "VALUE", "_INSERTED_AT", "_UPDATED_AT"]

        with patch("src.utils.data_transformation.check_path_exists", return_value=False):
            with patch("src.utils.data_transformation.write_csv") as write_csv:
                process_dimension(
                    "dimension.csv",
                    data,
                    columns,
                    remapped,
                    "SK_DIM",
                )

        args = write_csv.call_args.args
        self.assertEqual(args[0], "dimension.csv")
        self.assertEqual(args[1], columns)
        self.assertEqual(args[2][0]["SK_DIM"], 1)
        self.assertEqual(args[2][0]["NAME"], "Acme")
        self.assertEqual(args[2][0]["VALUE"], "10")
        self.assertIn("_INSERTED_AT", args[2][0])
        self.assertIn("_UPDATED_AT", args[2][0])

    def test_process_dimension_requires_natural_key_for_update(self):
        with patch("src.utils.data_transformation.check_path_exists", return_value=True):
            with self.assertRaisesRegex(ValueError, "natural key"):
                process_dimension(
                    "dimension.csv",
                    [],
                    ["SK_DIM", "NAME", "_INSERTED_AT", "_UPDATED_AT"],
                    {"name": "NAME"},
                    "SK_DIM",
                )

    def test_process_dimension_update_mode(self):
        target = [
            {
                "SK_DIM": "1",
                "NAME": "Acme",
                "VALUE": "10",
                "_INSERTED_AT": "old-date",
                "_UPDATED_AT": "old-date",
            },
            {
                "SK_DIM": "2",
                "NAME": "Removed",
                "VALUE": "20",
                "_INSERTED_AT": "old-date",
                "_UPDATED_AT": "old-date",
            },
            {
                "SK_DIM": "3",
                "NAME": "Stable",
                "VALUE": "40",
                "_INSERTED_AT": "stable-date",
                "_UPDATED_AT": "stable-date",
            },
        ]
        data = [
            {"name": "Acme", "value": "11"},
            {"name": "NewCo", "value": "30"},
            {"name": "Stable", "value": "40"},
        ]
        remapped = {"name": "NAME", "value": "VALUE"}
        columns = [
            "SK_DIM",
            "NAME",
            "VALUE",
            "_INSERTED_AT",
            "_UPDATED_AT",
        ]

        with patch("src.utils.data_transformation.check_path_exists", return_value=True):
            with patch("src.utils.data_transformation.read_csv", return_value=target):
                with patch("src.utils.data_transformation.write_csv") as write_csv:
                    process_dimension(
                        "dimension.csv",
                        data,
                        columns,
                        remapped,
                        "SK_DIM",
                        natural_key="NAME",
                    )

        result = write_csv.call_args.args[2]
        by_name = {row["NAME"]: row for row in result}
        self.assertEqual(by_name["Acme"]["SK_DIM"], "1")
        self.assertEqual(by_name["Acme"]["VALUE"], "11")
        self.assertEqual(by_name["Acme"]["_INSERTED_AT"], "old-date")
        self.assertEqual(by_name["Removed"]["SK_DIM"], "2")
        self.assertEqual(by_name["Stable"]["SK_DIM"], "3")
        self.assertEqual(by_name["NewCo"]["SK_DIM"], 4)

    def test_get_most_recent_row(self):
        source = [
            {"company_name": "Acme", "ingested_at": "2024-01-01"},
            {"company_name": "Acme", "ingested_at": "2024-03-01"},
            {"company_name": "Other", "ingested_at": "2024-02-01"},
        ]

        result = get_most_recent_row(source)

        self.assertEqual(
            [row["company_name"] for row in result],
            ["Acme", "Other"],
        )
        self.assertEqual(result[0]["ingested_at"], "2024-03-01")
        




if __name__ == "__main__":
    unittest.main()
