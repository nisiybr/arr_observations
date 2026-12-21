from __future__ import annotations

import argparse
import json
import math
from functools import lru_cache
from pathlib import Path
from collections.abc import Sequence
from typing import TypedDict


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class ArticleSimilarity(TypedDict):
    article_id: str
    similarity: float


def _database_path() -> Path:
    project_root = Path(__file__).resolve().parents[2]
    return project_root / "arr_observation.duckdb"


def _connect_database(db_path: Path):
    import duckdb

    return duckdb.connect(str(db_path), read_only=True)


@lru_cache(maxsize=1)
def _load_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def _cosine_similarity(
    query_embedding: Sequence[float], article_embedding: Sequence[float]
) -> float:
    if len(query_embedding) != len(article_embedding):
        raise ValueError("Query and article embeddings have different dimensions")

    query_norm = math.sqrt(math.fsum(value * value for value in query_embedding))
    article_norm = math.sqrt(math.fsum(value * value for value in article_embedding))
    if query_norm == 0 or article_norm == 0:
        raise ValueError("Cannot calculate cosine similarity for a zero-length vector")

    dot_product = math.fsum(
        query_value * article_value
        for query_value, article_value in zip(query_embedding, article_embedding)
    )
    return dot_product / (query_norm * article_norm)


def find_similar_articles(query_text: str, top_k: int = 5) -> list[ArticleSimilarity]:
    """Return the most similar articles as article_id/similarity dictionaries."""
    if not isinstance(query_text, str):
        raise TypeError("query_text must be a string")
    if not query_text.strip():
        raise ValueError("query_text cannot be empty")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k <= 0:
        raise ValueError("top_k must be a positive integer")

    db_path = _database_path()
    if not db_path.is_file():
        raise FileNotFoundError(f"Article database not found: {db_path}")

    connection = _connect_database(db_path)
    try:
        table_exists = connection.execute(
            """
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_schema = 'diamond'
              AND table_name = 'article_enriched'
            """
        ).fetchone()[0]
        if not table_exists:
            raise RuntimeError(
                "Article embeddings are unavailable; run the pipeline to create "
                "diamond.article_enriched"
            )

        rows = connection.execute(
            """
            SELECT article_id, embedding
            FROM diamond.article_enriched
            WHERE article_id IS NOT NULL
              AND embedding IS NOT NULL
            ORDER BY article_id
            """
        ).fetchall()
    finally:
        connection.close()

    embeddings_by_id = {}
    for article_id, embedding in rows:
        embeddings_by_id.setdefault(article_id, embedding)
    if not embeddings_by_id:
        raise RuntimeError("diamond.article_enriched contains no article embeddings")

    model = _load_model()
    encoded_query = model.encode(
        query_text,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )
    if hasattr(encoded_query, "tolist"):
        encoded_query = encoded_query.tolist()
    if not isinstance(encoded_query, (list, tuple)) or any(
        isinstance(value, (list, tuple)) for value in encoded_query
    ):
        raise ValueError("The embedding model did not return a one-dimensional vector")

    ranked_articles = [
        {
            "article_id": article_id,
            "similarity": _cosine_similarity(encoded_query, embedding),
        }
        for article_id, embedding in embeddings_by_id.items()
    ]
    ranked_articles.sort(key=lambda article: article["similarity"], reverse=True)
    return ranked_articles[:top_k]


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Search for similar articles.")
    parser.add_argument("query_text", help="Text to find similar articles for.")
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of similar articles to return (default: 5).",
    )
    args = parser.parse_args(argv)

    try:
        results = find_similar_articles(args.query_text, top_k=args.top_k)
    except (FileNotFoundError, RuntimeError, TypeError, ValueError) as exc:
        parser.error(str(exc))

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
