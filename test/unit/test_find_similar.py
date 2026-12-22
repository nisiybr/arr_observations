import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, patch

import duckdb

from src.diamond import find_similar


class TestFindSimilar(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.db_path = Path(self.temp_dir.name) / "articles.duckdb"
        self._create_database()
        self.path_patch = patch.object(
            find_similar, "_database_path", return_value=self.db_path
        )
        self.path_patch.start()
        self.addCleanup(self.path_patch.stop)

    def _create_database(self):
        connection = duckdb.connect(str(self.db_path))
        try:
            connection.execute("CREATE SCHEMA diamond")
            connection.execute(
                """
                CREATE TABLE diamond.article_enriched (
                    article_id VARCHAR,
                    top_similar_articles VARCHAR[],
                    title VARCHAR,
                    summary VARCHAR,
                    published_date TIMESTAMP,
                    embedding FLOAT[384]
                )
                """
            )
            rows = [
                (
                    "article-a",
                    ["stale-1", "stale-2", "stale-3"],
                    "Old title",
                    "Old summary",
                    "2024-01-01",
                    [0.0] * 384,
                ),
                (
                    "article-a",
                    ["stale-1", "stale-2", "stale-3"],
                    "Latest title",
                    "A summary",
                    "2025-01-01",
                    [0.0] * 384,
                ),
                (
                    "article-b",
                    ["stale-1", "stale-2", "stale-3"],
                    "B title",
                    "B summary",
                    "2025-01-01",
                    [0.0] * 384,
                ),
                (
                    "article-c",
                    ["stale-1", "stale-2", "stale-3"],
                    None,
                    "C summary",
                    "2025-01-01",
                    [0.0] * 384,
                ),
                (
                    "article-d",
                    ["stale-1", "stale-2", "stale-3"],
                    "D title",
                    "D summary",
                    "2025-01-01",
                    [0.0] * 384,
                ),
            ]
            connection.executemany(
                """
                INSERT INTO diamond.article_enriched
                VALUES (?, ?, ?, ?, ?, CAST(? AS FLOAT[384]))
                """,
                rows,
            )
        finally:
            connection.close()

    def _read_rows(self):
        connection = duckdb.connect(str(self.db_path), read_only=True)
        try:
            return connection.execute(
                """
                SELECT article_id, top_similar_articles, embedding
                FROM diamond.article_enriched
                ORDER BY article_id, published_date
                """
            ).fetchall()
        finally:
            connection.close()

    def test_recalculates_three_similar_ids_for_each_article(self):
        candidate_ids = ("article-a", "article-b", "article-c", "article-d")
        candidates = [
            {"article_id": article_id, "similarity": 1.0 - index / 10}
            for index, article_id in enumerate(candidate_ids)
        ]
        with patch.object(
            find_similar, "find_similar_articles", return_value=candidates
        ) as search:
            find_similar.process()

        self.assertEqual(
            search.call_args_list,
            [
                call("Article: Latest title\nSummary: A summary", top_k=4),
                call("Article: B title\nSummary: B summary", top_k=4),
                call("Article: \nSummary: C summary", top_k=4),
                call("Article: D title\nSummary: D summary", top_k=4),
            ],
        )

        rows = self._read_rows()
        self.assertEqual(len(rows), 5)
        expected_by_id = {
            "article-a": ["article-b", "article-c", "article-d"],
            "article-b": ["article-a", "article-c", "article-d"],
            "article-c": ["article-a", "article-b", "article-d"],
            "article-d": ["article-a", "article-b", "article-c"],
        }
        for article_id, similar_ids, embedding in rows:
            self.assertEqual(similar_ids, expected_by_id[article_id])
            self.assertEqual(len(embedding), 384)

    def test_requires_three_other_candidates_before_writing(self):
        with patch.object(
            find_similar,
            "find_similar_articles",
            return_value=[{"article_id": "article-a", "similarity": 1.0}],
        ):
            with self.assertRaisesRegex(
                RuntimeError, "Could not find three other articles"
            ):
                find_similar.process()

        self.assertTrue(
            all(
                similar_ids == ["stale-1", "stale-2", "stale-3"]
                for _, similar_ids, _ in self._read_rows()
            )
        )


if __name__ == "__main__":
    unittest.main()
