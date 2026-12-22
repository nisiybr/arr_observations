import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import Mock, patch

import duckdb

from src.utils import hybrid_search as search


class TestHybridSearch(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.db_path = Path(temporary_directory.name) / "articles.duckdb"

        connection = duckdb.connect(str(self.db_path))
        connection.execute("CREATE SCHEMA diamond")
        connection.execute(
            """
            CREATE TABLE diamond.article_enriched (
                article_id VARCHAR,
                title VARCHAR,
                summary VARCHAR,
                published_date TIMESTAMP,
                category VARCHAR,
                industry VARCHAR,
                arr_usd BIGINT,
                embedding FLOAT[2]
            )
            """
        )
        connection.executemany(
            """
            INSERT INTO diamond.article_enriched
            VALUES (?, ?, ?, ?, ?, ?, ?, CAST(? AS FLOAT[2]))
            """,
            [
                (
                    "article-a",
                    "AI customer support",
                    "",
                    "2022-01-01",
                    "AI_ML",
                    "Other",
                    50_000_000,
                    [0.8, 0.6],
                ),
                (
                    "article-b",
                    "AI",
                    "",
                    "2024-12-31",
                    "AI_ML",
                    "Other",
                    90_000_000,
                    [1.0, 0.0],
                ),
                (
                    "article-c",
                    "customer support",
                    "",
                    "2023-06-01",
                    "AI_ML",
                    "Other",
                    60_000_000,
                    [0.6, 0.8],
                ),
                (
                    "article-d",
                    "platform",
                    "",
                    "2023-06-01",
                    "AI_ML",
                    "Other",
                    60_000_000,
                    [-1.0, 0.0],
                ),
                (
                    "wrong-category",
                    "AI customer support platform",
                    "",
                    "2023-06-01",
                    "SOFTWARE",
                    "Other",
                    80_000_000,
                    [1.0, 0.0],
                ),
                (
                    "too-early",
                    "AI customer support platform",
                    "",
                    "2021-12-31",
                    "AI_ML",
                    "Other",
                    80_000_000,
                    [1.0, 0.0],
                ),
                (
                    "too-late",
                    "AI customer support platform",
                    "",
                    "2025-01-01",
                    "AI_ML",
                    "Other",
                    80_000_000,
                    [1.0, 0.0],
                ),
                (
                    "too-low-arr",
                    "AI customer support platform",
                    "",
                    "2023-06-01",
                    "AI_ML",
                    "Other",
                    49_999_999,
                    [1.0, 0.0],
                ),
                (
                    "industry-match",
                    "AI customer support",
                    "",
                    "2023-06-01",
                    "SOFTWARE",
                    "AI_ML",
                    60_000_000,
                    [0.9, 0.1],
                ),
            ],
        )
        connection.close()

        self.model = Mock()
        self.model.encode.return_value = [1.0, 0.0]
        self.model_patch = patch.object(search, "_load_model", return_value=self.model)
        self.model_patch.start()
        self.addCleanup(self.model_patch.stop)
        self.path_patch = patch.object(
            search, "_database_path", return_value=self.db_path
        )
        self.path_patch.start()
        self.addCleanup(self.path_patch.stop)

    def test_filters_candidates_and_combines_semantic_and_lexical_ranks(self):
        results = search.hybrid_search("AI customer support platform", top_k=10)

        self.assertEqual(
            [result["article_id"] for result in results],
            ["article-a", "industry-match", "article-b", "article-c", "article-d"],
        )
        self.assertEqual(results[0]["lexical_score"], 0.75)
        self.assertAlmostEqual(results[0]["cosine_similarity"], 0.8)
        self.assertGreater(results[0]["hybrid_score"], results[1]["hybrid_score"])
        self.assertIn("industry-match", [result["article_id"] for result in results])
        self.assertNotIn("wrong-category", [result["article_id"] for result in results])
        self.model.encode.assert_called_once_with(
            "AI customer support platform",
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

    def test_article_id_reuses_embedding_and_excludes_seed(self):
        results = search.hybrid_search(article_id="article-b")

        self.assertNotIn("article-b", [result["article_id"] for result in results])
        self.assertTrue(results)
        self.model.encode.assert_not_called()

    def test_filter_values_can_be_overridden(self):
        results = search.hybrid_search(
            "AI",
            category="SOFTWARE",
            start_year=2023,
            end_year=2023,
            min_arr_usd=80_000_000,
        )

        self.assertEqual([result["article_id"] for result in results], ["wrong-category"])

    def test_requires_exactly_one_query_input(self):
        for arguments in ({}, {"query_text": "query", "article_id": "article-a"}):
            with self.subTest(arguments=arguments):
                with self.assertRaisesRegex(ValueError, "exactly one"):
                    search.hybrid_search(**arguments)

    def test_validates_top_k_and_date_range(self):
        for top_k in (0, -1, 1.5, True):
            with self.subTest(top_k=top_k):
                with self.assertRaisesRegex(ValueError, "top_k"):
                    search.hybrid_search("query", top_k=top_k)

        with self.assertRaisesRegex(ValueError, "start_year"):
            search.hybrid_search("query", start_year=2025, end_year=2024)

    def test_cli_passes_query_and_overrides_and_prints_json(self):
        expected_results = [
            {
                "article_id": "article-a",
                "hybrid_score": 0.03,
                "cosine_similarity": 0.9,
                "lexical_score": 0.5,
            }
        ]
        with patch.object(search, "hybrid_search", return_value=expected_results) as run:
            output = StringIO()
            with redirect_stdout(output):
                search.main(
                    [
                        "--query-text",
                        "AI support",
                        "--top-k",
                        "3",
                        "--category",
                        "SOFTWARE",
                        "--start-year",
                        "2023",
                        "--end-year",
                        "2023",
                        "--min-arr-usd",
                        "80000000",
                    ]
                )

        run.assert_called_once_with(
            query_text="AI support",
            article_id=None,
            top_k=3,
            category="SOFTWARE",
            start_year=2023,
            end_year=2023,
            min_arr_usd=80_000_000,
        )
        self.assertIn('"article_id": "article-a"', output.getvalue())

    def test_cli_accepts_article_id(self):
        with patch.object(search, "hybrid_search", return_value=[]) as run:
            with redirect_stdout(StringIO()):
                search.main(["--article-id", "article-a"])

        run.assert_called_once_with(
            query_text=None,
            article_id="article-a",
            top_k=5,
            category="AI_ML",
            start_year=2022,
            end_year=2024,
            min_arr_usd=50_000_000,
        )


if __name__ == "__main__":
    unittest.main()
