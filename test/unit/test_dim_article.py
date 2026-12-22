import unittest
from pathlib import Path
from unittest.mock import patch

from src.gold import dim_article


class TestDimArticle(unittest.TestCase):
    def test_process_reads_silver_article_and_processes_gold_dimension(self):
        project_root = Path(dim_article.__file__).resolve().parents[2]
        silver_path = project_root / "assets" / "silver" / "article.csv"
        dimension_path = project_root / "assets" / "gold" / "dim_article.csv"
        data = [{"article_id": "article-1", "title": "Test Article"}]

        with patch.object(dim_article, "read_csv", return_value=data) as read_csv:
            with patch.object(dim_article, "process_dimension") as process_dimension:
                dim_article.process()

        read_csv.assert_called_once_with(silver_path)
        process_dimension.assert_called_once()

        kwargs = process_dimension.call_args.kwargs
        self.assertEqual(kwargs["path"], dimension_path)
        self.assertEqual(kwargs["sk"], "SK_DIM_ARTICLE")
        self.assertEqual(kwargs["natural_key"], "ARTICLE_CODE")
        self.assertFalse(kwargs["overwrite"])
        self.assertIs(kwargs["data"], data)

        self.assertEqual(
            kwargs["columns"],
            [
                "SK_DIM_ARTICLE",
                "ARTICLE_CODE",
                "ARTICLE_TITLE",
                "COMPANY_NAME",
                "IS_COMPANY_FOUND",
                "ORIGINAL_CATEGORY_NAME",
                "CATEGORY_NAME",
                "ORIGINAL_PUBLISHED_DATE",
                "PUBLISHED_DATE",
                "PUBLISHED_DATE_YEAR",
                "SUMMARY",
                "URL",
                "AUTHOR",
                "WORD_COUNT",
                "ORIGINAL_CURRENCY",
                "REVENUE_RAW",
                "IS_RANGE_MIDPOINT",
                "_INSERTED_AT",
                "_UPDATED_AT",
            ],
        )
        self.assertEqual(
            kwargs["remmaped_columns"],
            {
                "article_id": "ARTICLE_CODE",
                "title": "ARTICLE_TITLE",
                "company_name": "COMPANY_NAME",
                "is_company_found": "IS_COMPANY_FOUND",
                "original_category": "ORIGINAL_CATEGORY_NAME",
                "category": "CATEGORY_NAME",
                "original_published_date": "ORIGINAL_PUBLISHED_DATE",
                "published_date": "PUBLISHED_DATE",
                "published_date_year": "PUBLISHED_DATE_YEAR",
                "summary": "SUMMARY",
                "url": "URL",
                "author": "AUTHOR",
                "word_count": "WORD_COUNT",
                "original_currency": "ORIGINAL_CURRENCY",
                "revenue_raw": "REVENUE_RAW",
                "is_range_mid_point": "IS_RANGE_MIDPOINT",
            },
        )

    def test_process_does_not_process_dimension_when_read_csv_fails(self):
        with patch.object(
            dim_article, "read_csv", side_effect=RuntimeError("read failed")
        ):
            with patch.object(dim_article, "process_dimension") as process_dimension:
                with self.assertRaisesRegex(RuntimeError, "read failed"):
                    dim_article.process()

        process_dimension.assert_not_called()


if __name__ == "__main__":
    unittest.main()
