from __future__ import annotations

import argparse
import json
import math
import re
from collections.abc import Sequence
from numbers import Real
from typing import TypedDict

from src.utils.cosine_similarity_search import (
    _connect_database,
    _cosine_similarity,
    _database_path,
    _load_model,
)


RRF_K = 60


class HybridSearchResult(TypedDict):
    article_id: str
    hybrid_score: float
    cosine_similarity: float
    lexical_score: float


def _validate_year(year: int, name: str) -> None:
    if isinstance(year, bool) or not isinstance(year, int) or not 1 <= year <= 9998:
        raise ValueError(f"{name} must be an integer between 1 and 9998")


def _token_overlap(query_text: str, article_text: str) -> float:
    query_tokens = set(re.findall(r"\w+", query_text.casefold()))
    if not query_tokens:
        return 0.0
    article_tokens = set(re.findall(r"\w+", article_text.casefold()))
    return len(query_tokens & article_tokens) / len(query_tokens)


def _as_vector(embedding: object) -> Sequence[float]:
    if hasattr(embedding, "tolist"):
        embedding = embedding.tolist()
    if not isinstance(embedding, (list, tuple)) or any(
        isinstance(value, (list, tuple)) for value in embedding
    ):
        raise ValueError("The embedding must be a one-dimensional vector")
    return embedding


def hybrid_search(
    query_text: str | None = None,
    *,
    article_id: str | None = None,
    top_k: int = 5,
    category: str = "AI_ML",
    start_year: int = 2022,
    end_year: int = 2024,
    min_arr_usd: int | float = 50_000_000,
) -> list[HybridSearchResult]:
    """Search filtered articles using cosine similarity and token-overlap RRF."""
    if (query_text is None) == (article_id is None):
        raise ValueError("Provide exactly one of query_text or article_id")
    if query_text is not None:
        if not isinstance(query_text, str):
            raise TypeError("query_text must be a string")
        if not query_text.strip():
            raise ValueError("query_text cannot be empty")
    if article_id is not None:
        if not isinstance(article_id, str):
            raise TypeError("article_id must be a string")
        if not article_id.strip():
            raise ValueError("article_id cannot be empty")
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k <= 0:
        raise ValueError("top_k must be a positive integer")
    if not isinstance(category, str) or not category.strip():
        raise ValueError("category must be a non-empty string")
    _validate_year(start_year, "start_year")
    _validate_year(end_year, "end_year")
    if start_year > end_year:
        raise ValueError("start_year cannot be greater than end_year")
    if (
        isinstance(min_arr_usd, bool)
        or not isinstance(min_arr_usd, Real)
        or not math.isfinite(min_arr_usd)
    ):
        raise ValueError("min_arr_usd must be a finite number")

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

        if article_id is not None:
            seed_row = connection.execute(
                """
                SELECT title, summary, embedding
                FROM diamond.article_enriched
                WHERE article_id = ?
                  AND embedding IS NOT NULL
                ORDER BY published_date DESC NULLS LAST
                LIMIT 1
                """,
                [article_id],
            ).fetchone()
            if seed_row is None:
                raise ValueError(
                    f"No article embedding found for article_id: {article_id}"
                )
            query_text = f"{seed_row[0] or ''} {seed_row[1] or ''}".strip()
            query_embedding = _as_vector(seed_row[2])
        else:
            if query_text is None:
                raise ValueError("query_text is required when article_id is omitted")
            model = _load_model()
            query_embedding = _as_vector(
                model.encode(
                    query_text,
                    normalize_embeddings=True,
                    convert_to_numpy=True,
                )
            )

        query_start = f"{start_year:04d}-01-01"
        query_end = f"{end_year + 1:04d}-01-01"
        candidate_sql = """
            SELECT article_id, title, summary, embedding
            FROM diamond.article_enriched
            WHERE article_id IS NOT NULL
              AND embedding IS NOT NULL
              AND (category = ? OR industry = ?)
              AND published_date >= CAST(? AS TIMESTAMP)
              AND published_date < CAST(? AS TIMESTAMP)
              AND arr_usd >= ?
        """
        parameters: list[object] = [
            category,
            category,
            query_start,
            query_end,
            min_arr_usd,
        ]
        if article_id is not None:
            candidate_sql += "\n  AND article_id <> ?"
            parameters.append(article_id)
        candidate_sql += """
            QUALIFY ROW_NUMBER() OVER (
                PARTITION BY article_id
                ORDER BY published_date DESC NULLS LAST, arr_usd DESC NULLS LAST
            ) = 1
            ORDER BY article_id
        """
        candidates = connection.execute(candidate_sql, parameters).fetchall()
    finally:
        connection.close()

    if not candidates:
        return []

    lexical_scores = {
        article[0]: _token_overlap(
            query_text or "",
            f"{article[1] or ''} {article[2] or ''}",
        )
        for article in candidates
    }
    cosine_scores = {
        article[0]: _cosine_similarity(query_embedding, article[3])
        for article in candidates
    }

    semantic_ranking = sorted(
        cosine_scores,
        key=lambda candidate_id: (-cosine_scores[candidate_id], candidate_id),
    )
    lexical_ranking = sorted(
        (
            candidate_id
            for candidate_id, score in lexical_scores.items()
            if score > 0
        ),
        key=lambda candidate_id: (-lexical_scores[candidate_id], candidate_id),
    )
    semantic_ranks = {
        candidate_id: rank
        for rank, candidate_id in enumerate(semantic_ranking, start=1)
    }
    lexical_ranks = {
        candidate_id: rank
        for rank, candidate_id in enumerate(lexical_ranking, start=1)
    }

    results = [
        {
            "article_id": candidate_id,
            "hybrid_score": 1 / (RRF_K + semantic_ranks[candidate_id])
            + (
                1 / (RRF_K + lexical_ranks[candidate_id])
                if candidate_id in lexical_ranks
                else 0.0
            ),
            "cosine_similarity": cosine_scores[candidate_id],
            "lexical_score": lexical_scores[candidate_id],
        }
        for candidate_id in cosine_scores
    ]
    results.sort(
        key=lambda result: (
            -result["hybrid_score"],
            -result["cosine_similarity"],
            -result["lexical_score"],
            result["article_id"],
        )
    )
    return results[:top_k]


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Search filtered articles using hybrid semantic and lexical ranking."
    )
    query_group = parser.add_mutually_exclusive_group(required=True)
    query_group.add_argument(
        "--query-text",
        help="Text to embed and search for.",
    )
    query_group.add_argument(
        "--article-id",
        help="Article ID whose stored embedding should be used as the query.",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="Number of results to return (default: 5).",
    )
    parser.add_argument(
        "--category",
        default="AI_ML",
        help=(
            'Filter where category OR industry matches this value '
            '(default: "AI_ML").'
        ),
    )
    parser.add_argument(
        "--start-year",
        type=int,
        default=2022,
        help="First publication year to include (default: 2022).",
    )
    parser.add_argument(
        "--end-year",
        type=int,
        default=2024,
        help="Last publication year to include (default: 2024).",
    )
    parser.add_argument(
        "--min-arr-usd",
        type=float,
        default=50_000_000,
        help="Minimum ARR in USD, inclusive (default: 50000000).",
    )
    args = parser.parse_args(argv)

    try:
        results = hybrid_search(
            query_text=args.query_text,
            article_id=args.article_id,
            top_k=args.top_k,
            category=args.category,
            start_year=args.start_year,
            end_year=args.end_year,
            min_arr_usd=args.min_arr_usd,
        )
    except (FileNotFoundError, RuntimeError, TypeError, ValueError) as exc:
        parser.error(str(exc))

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()