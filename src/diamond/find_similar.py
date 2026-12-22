from pathlib import Path

import duckdb

from src.utils.cosine_similarity_search import find_similar_articles


def _database_path() -> Path:
    project_root = Path(__file__).resolve().parents[2]
    return project_root / "arr_observation.duckdb"


def _article_query_text(title: str | None, summary: str | None) -> str:
    return f"Article: {title or ''}\nSummary: {summary or ''}"


def process() -> None:
    db_path = _database_path()
    connection = duckdb.connect(str(db_path), read_only=True)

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

        missing_ids = connection.execute(
            """
            SELECT COUNT(*)
            FROM diamond.article_enriched
            WHERE article_id IS NULL
            """
        ).fetchone()[0]
        if missing_ids:
            raise RuntimeError(
                f"diamond.article_enriched contains {missing_ids} rows without "
                "an article_id"
            )

        rows = connection.execute(
            """
            SELECT article_id, title, summary, embedding IS NOT NULL AS has_embedding
            FROM diamond.article_enriched
            ORDER BY article_id, published_date DESC NULLS LAST
            """
        ).fetchall()
    finally:
        connection.close()

    if not rows:
        raise RuntimeError("diamond.article_enriched contains no articles")

    queries_by_article_id: dict[str, str] = {}
    for article_id, title, summary, has_embedding in rows:
        if not has_embedding:
            raise RuntimeError(
                f"Article {article_id!r} has no stored embedding; "
                "run the embedding pipeline before finding similar articles"
            )
        queries_by_article_id.setdefault(
            article_id, _article_query_text(title, summary)
        )

    updates = []
    for article_id, query_text in queries_by_article_id.items():
        candidates = find_similar_articles(query_text, top_k=4)
        similar_article_ids = []
        for candidate in candidates:
            candidate_id = candidate["article_id"]
            if candidate_id != article_id and candidate_id not in similar_article_ids:
                similar_article_ids.append(candidate_id)
            if len(similar_article_ids) == 3:
                break

        if len(similar_article_ids) != 3:
            raise RuntimeError(
                f"Could not find three other articles similar to {article_id!r}"
            )

        updates.append((similar_article_ids, article_id))

    connection = duckdb.connect(str(db_path))
    transaction_started = False
    try:
        connection.execute("BEGIN TRANSACTION")
        transaction_started = True
        connection.executemany(
            """
            UPDATE diamond.article_enriched
            SET top_similar_articles = CAST(? AS VARCHAR[])
            WHERE article_id = ?
            """,
            updates,
        )
        connection.execute("COMMIT")
        transaction_started = False
    except Exception:
        if transaction_started:
            connection.execute("ROLLBACK")
        raise
    finally:
        connection.close()

    print(f"Successfully updated similar articles for {len(updates)} articles")


if __name__ == "__main__":
    process()