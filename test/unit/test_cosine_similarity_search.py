import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import Mock, patch

from src.utils import cosine_similarity_search as search


class TestFindSimilarArticles(unittest.TestCase):
    def setUp(self):
        self.db_file = tempfile.NamedTemporaryFile(delete=False)
        self.db_path = Path(self.db_file.name)
        self.db_file.close()
        self.connection = Mock()
        self.table_cursor = Mock()
        self.rows_cursor = Mock()
        self.connection.execute.side_effect = [
            self.table_cursor,
            self.rows_cursor,
        ]
        self.table_cursor.fetchone.return_value = (1,)
        self.rows_cursor.fetchall.return_value = [
            ("article-c", [-1.0, 0.0]),
            ("article-a", [0.0, 1.0]),
            ("article-b", [0.8, 0.6]),
            ("article-b", [0.8, 0.6]),
        ]
        self.model = Mock()
        self.model.encode.return_value = [1.0, 0.0]
        self.patches = [
            patch.object(search, "_database_path", return_value=self.db_path),
            patch.object(search, "_connect_database", return_value=self.connection),
            patch.object(search, "_load_model", return_value=self.model),
        ]
        for active_patch in self.patches:
            active_patch.start()
            self.addCleanup(active_patch.stop)
        self.addCleanup(self.db_path.unlink, missing_ok=True)

    def test_returns_unique_articles_ranked_by_similarity(self):
        results = search.find_similar_articles("customer support", top_k=2)

        self.assertEqual(
            results,
            [
                {"article_id": "article-b", "similarity": 0.8},
                {"article_id": "article-a", "similarity": 0.0},
            ],
        )
        self.model.encode.assert_called_once_with(
            "customer support",
            normalize_embeddings=True,
            convert_to_numpy=True,
        )
        self.connection.close.assert_called_once()

    def test_requires_positive_integer_top_k(self):
        for invalid_top_k in (0, -1, 1.5, True):
            with self.subTest(top_k=invalid_top_k):
                with self.assertRaises(ValueError):
                    search.find_similar_articles("query", top_k=invalid_top_k)

    def test_rejects_blank_query(self):
        with self.assertRaisesRegex(ValueError, "query_text cannot be empty"):
            search.find_similar_articles("  ")

    def test_reports_missing_embedding_table(self):
        self.table_cursor.fetchone.return_value = (0,)

        with self.assertRaisesRegex(RuntimeError, "run the pipeline"):
            search.find_similar_articles("query")

        self.connection.close.assert_called_once()

    def test_reports_empty_embedding_table(self):
        self.rows_cursor.fetchall.return_value = []

        with self.assertRaisesRegex(RuntimeError, "contains no article embeddings"):
            search.find_similar_articles("query")

    def test_cli_prints_json_results(self):
        with patch.object(
            search,
            "find_similar_articles",
            return_value=[{"article_id": "article-a", "similarity": 1.0}],
        ) as find_articles:
            output = StringIO()
            with redirect_stdout(output):
                search.main(["query", "--top-k", "1"])

        find_articles.assert_called_once_with("query", top_k=1)
        self.assertIn('"article_id": "article-a"', output.getvalue())


if __name__ == "__main__":
    unittest.main()
