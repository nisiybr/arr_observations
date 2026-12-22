import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from src.silver import article


class TestSilverArticle(unittest.TestCase):
    def test_write_silver_writes_expected_columns(self):
        target = Path("assets/silver/article.csv")
        rows = [{"article_id": "ART0001"}]

        with patch.object(article, "write_csv") as write_csv:
            article.write_silver(target, rows)

        write_csv.assert_called_once()
        kwargs = write_csv.call_args.kwargs
        self.assertEqual(kwargs["path"], target)
        self.assertIs(kwargs["data"], rows)
        self.assertEqual(
            kwargs["columns"],
            [
                "article_id",
                "title",
                "original_company_name",
                "company_name",
                "is_company_found",
                "company_founded_year",
                "company_age",
                "company_headquarters",
                "company_employee_count",
                "company_size_category",
                "company_industry",
                "company_original_industry",
                "company_is_public",
                "company_stock_ticker",
                "published_date",
                "published_date_year",
                "category",
                "revenue",
                "summary",
                "url",
                "author",
                "word_count",
                "revenue_raw",
                "revenue_cleaned",
                "is_range_mid_point",
                "original_currency",
                "revenue_in_usd",
                "conversion_rate_to_usd",
                "original_published_date",
                "original_category",
                "batch_id",
                "ingested_at",
            ],
        )

    def test_get_company_names_returns_distinct_names(self):
        companies = [
            {"company_name": "OPENAI"},
            {"company_name": "MICROSOFT"},
            {"company_name": "OPENAI"},
        ]

        with patch.object(article, "get_company_data", return_value=companies):
            names = article.get_company_names()

        self.assertEqual(set(names), {"OPENAI", "MICROSOFT"})

    def test_lookup_company_name_returns_exact_match(self):
        with patch.object(
            article, "get_company_names", return_value=["OPENAI", "MICROSOFT"]
        ):
            result = article.lookup_company_name("OpenAI")

        self.assertEqual(result, ("OPENAI", True))

    def test_lookup_company_name_returns_fuzzy_match(self):
        with patch.object(
            article, "get_company_names", return_value=["MICROSOFT", "OPENAI"]
        ):
            with patch.object(
                article,
                "get_company_name_from_aliases",
                return_value="OPEN AI",
            ):
                with patch("difflib.get_close_matches", return_value=["OPENAI"]):
                    result = article.lookup_company_name("Open AI")

        self.assertEqual(result, ("OPENAI", True))

    def test_lookup_company_name_returns_original_when_not_found(self):
        with patch.object(article, "get_company_names", return_value=["MICROSOFT"]):
            with patch.object(
                article,
                "get_company_name_from_aliases",
                return_value="UNKNOWN",
            ):
                with patch("difflib.get_close_matches", return_value=[]):
                    with self.assertLogs(article.logger, level="ERROR"):
                        result = article.lookup_company_name("Unknown")

        self.assertEqual(result, ("UNKNOWN", False))

    def test_get_company_metadata_returns_matching_record(self):
        companies = [
            {
                "company_name": "OPENAI",
                "founded_year": 2006,
                "headquarters": "Austin, TX",
                "employee_count": 12793,
                "company_size_category": "medium",
                "industry": "DATA",
                "original_industry": "Data Analytics",
                "is_public": False,
                "stock_ticker": "OPEN",
            }
        ]

        with patch.object(article, "get_company_data", return_value=companies):
            metadata = article.get_company_metadata("OPENAI")

        self.assertEqual(
            metadata,
            {
                "company_name": "OPENAI",
                "founded_year": 2006,
                "headquarters": "Austin, TX",
                "employee_count": 12793,
                "company_size_category": "medium",
                "industry": "DATA",
                "original_industry": "Data Analytics",
                "is_public": False,
                "stock_ticker": "OPEN",
            },
        )

    def test_get_company_metadata_returns_not_found_record(self):
        with patch.object(article, "get_company_data", return_value=[]):
            metadata = article.get_company_metadata("UNKNOWN")

        self.assertEqual(
            metadata,
            {
                "company_name": "NOT FOUND",
                "founded_year": None,
                "headquarters": "NOT FOUND",
                "employee_count": None,
                "company_size_category": "NOT FOUND",
                "industry": "NOT FOUND",
                "original_industry": "NOT FOUND",
                "is_public": "NOT FOUND",
                "stock_ticker": "NOT FOUND",
            },
        )

    def test_process_enriches_deduplicates_and_writes_article(self):
        project_root = Path(article.__file__).resolve().parents[2]
        source_path = project_root / "assets" / "bronze" / "article.csv"
        target_path = project_root / "assets" / "silver" / "article.csv"
        row = {
            "article_id": "ART0001",
            "revenue": "$500M",
            "published_date": "2024-06-01",
            "category": "Artificial Intelligence",
            "word_count": "123.0",
            "company_name": "OpenAI",
        }
        deduplicated = [row]
        metadata = {
            "founded_year": 2006,
            "headquarters": "Austin, TX",
            "employee_count": 12793,
            "company_size_category": "medium",
            "industry": "DATA",
            "original_industry": "Data Analytics",
            "is_public": False,
            "stock_ticker": "OPEN",
        }

        with patch.object(article, "read_csv", return_value=[row]) as read_csv:
            with patch.object(
                article, "get_clean_money_value", return_value=(500_000_000, False)
            ):
                with patch.object(article, "get_currency_type", return_value="USD"):
                    with patch.object(
                        article,
                        "convert_currency",
                        return_value=(500_000_000, 1),
                    ) as convert_currency:
                        with patch.object(
                            article,
                            "parse_date_string",
                            return_value=datetime(2024, 6, 1),
                        ):
                            with patch.object(
                                article, "summarize_category", return_value="AI_ML"
                            ):
                                with patch.object(
                                    article, "cast_string_to_integer", return_value=123
                                ):
                                    with patch.object(
                                        article,
                                        "lookup_company_name",
                                        return_value=("OPENAI", True),
                                    ):
                                        with patch.object(
                                            article,
                                            "get_company_metadata",
                                            return_value=metadata,
                                        ):
                                            with patch.object(
                                                article,
                                                "get_company_age_at_published_date",
                                                return_value=18,
                                            ):
                                                with patch.object(
                                                    article,
                                                    "get_most_recent_row",
                                                    return_value=deduplicated,
                                                ) as get_most_recent_row:
                                                    with patch.object(
                                                        article, "write_silver"
                                                    ) as write_silver:
                                                        article.process()

        read_csv.assert_called_once_with(source_path)
        convert_currency.assert_called_once_with(
            value=500_000_000,
            from_currency="USD",
            to_currency="USD",
        )
        get_most_recent_row.assert_called_once_with(
            source=[row],
            strong_key="article_id",
        )
        write_silver.assert_called_once_with(target_path, deduplicated)

        self.assertEqual(row["revenue_raw"], "$500M")
        self.assertEqual(row["revenue_cleaned"], 500_000_000)
        self.assertFalse(row["is_range_mid_point"])
        self.assertEqual(row["revenue_in_usd"], 500_000_000)
        self.assertEqual(row["revenue"], 500_000_000)
        self.assertEqual(row["conversion_rate_to_usd"], 1)
        self.assertEqual(row["published_date_year"], 2024)
        self.assertEqual(row["category"], "AI_ML")
        self.assertEqual(row["word_count"], 123)
        self.assertEqual(row["original_company_name"], "OpenAI")
        self.assertEqual(row["company_name"], "OPENAI")
        self.assertTrue(row["is_company_found"])
        self.assertEqual(row["company_age"], 18)

    def test_process_sets_word_count_to_none_when_conversion_fails(self):
        row = {
            "revenue": "",
            "published_date": "2024-06-01",
            "category": "Software",
            "word_count": "not available",
            "company_name": "Unknown",
            "article_id": "ART0001",
        }

        with patch.object(article, "read_csv", return_value=[row]):
            with patch.object(article, "get_clean_money_value", return_value=(None, False)):
                with patch.object(article, "get_currency_type", return_value="NOT REGISTERED"):
                    with patch.object(
                        article,
                        "convert_currency",
                        return_value=(None, None),
                    ):
                        with patch.object(
                            article,
                            "parse_date_string",
                            return_value=datetime(2024, 6, 1),
                        ):
                            with patch.object(article, "summarize_category", return_value="SOFTWARE"):
                                with patch.object(
                                    article,
                                    "cast_string_to_integer",
                                    side_effect=ValueError("invalid integer"),
                                ):
                                    with patch.object(
                                        article,
                                        "lookup_company_name",
                                        return_value=("UNKNOWN", False),
                                    ):
                                        with patch.object(
                                            article,
                                            "get_company_metadata",
                                            return_value={
                                                "founded_year": None,
                                                "headquarters": "NOT FOUND",
                                                "employee_count": None,
                                                "company_size_category": "NOT FOUND",
                                                "industry": "NOT FOUND",
                                                "original_industry": "NOT FOUND",
                                                "is_public": "NOT FOUND",
                                                "stock_ticker": "NOT FOUND",
                                            },
                                        ):
                                            with patch.object(
                                                article,
                                                "get_company_age_at_published_date",
                                                return_value=None,
                                            ):
                                                with patch.object(
                                                    article,
                                                    "get_most_recent_row",
                                                    return_value=[row],
                                                ):
                                                    with patch.object(article, "write_silver"):
                                                        with self.assertLogs(
                                                            article.logger,
                                                            level="WARNING",
                                                        ):
                                                            article.process()

        self.assertIsNone(row["word_count"])

    def test_process_propagates_read_csv_failure(self):
        with patch.object(
            article,
            "read_csv",
            side_effect=RuntimeError("read failed"),
        ):
            with patch.object(article, "write_silver") as write_silver:
                with self.assertRaisesRegex(RuntimeError, "read failed"):
                    article.process()

        write_silver.assert_not_called()


if __name__ == "__main__":
    unittest.main()
