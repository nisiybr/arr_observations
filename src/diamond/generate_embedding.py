from sentence_transformers import SentenceTransformer
from pathlib import Path
import duckdb


def process():
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    db_path = PROJECT_ROOT / "arr_observation.duckdb"

    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    conn = duckdb.connect(str(db_path))

    try:
        conn.execute("BEGIN TRANSACTION")
        conn.execute("CREATE SCHEMA IF NOT EXISTS diamond")

        # 1. Retrieve data from Gold
        conn.execute("""
            CREATE TEMP TABLE article_source AS
            SELECT
                ROW_NUMBER() OVER () AS _row_id,
                da.ARTICLE_CODE AS article_id,
                CAST(NULL AS VARCHAR[]) AS top_similar_articles,
                da.ARTICLE_TITLE AS title,
                fa.COMPANY_NAME AS company_name,
                da.PUBLISHED_DATE AS published_date,
                da.CATEGORY_NAME AS category,
                fa.VL_ARR_USD AS arr_usd,
                da.SUMMARY AS summary,
                da.URL AS url,
                dc.INDUSTRY_NAME AS industry,
                dc.FOUNDED_YEAR AS founded_year,
                dc.HQ_LOCATION AS headquarters,
                dc.EMPLOYEE_COUNT AS employee_count,
                dc.IS_PUBLIC AS is_public,
                dc.STOCK_TICKER AS stock_ticker,
                fa.COMPANY_AGE AS company_age,
                dc.COMPANY_SIZE_CATEGORY AS company_size_category
            FROM gold.fact_arr fa
            LEFT JOIN gold.dim_company dc USING (SK_DIM_COMPANY)
            LEFT JOIN gold.dim_article da USING (SK_DIM_ARTICLE)
            LEFT JOIN gold.dim_date dd USING (SK_DIM_DATE)
        """)

        total = conn.execute("""
            SELECT COUNT(*) FROM article_source
        """).fetchone()[0]

        print(f"Total source records: {total}")

        # 2. Create temporary embedding table
        conn.execute("""
            CREATE TEMP TABLE article_embeddings (
                _row_id BIGINT,
                embedding FLOAT[384]
            )
        """)

        # 3. Process records in batches
        batch_size = 512
        last_row_id = 0
        processed = 0

        while True:
            data = conn.execute("""
                SELECT _row_id, title, summary
                FROM article_source
                WHERE _row_id > ?
                ORDER BY _row_id
                LIMIT ?
            """, [last_row_id, batch_size]).fetchall()

            if not data:
                break

            texts = [
                f"Article: {title or ''}\nSummary: {summary or ''}"
                for _, title, summary in data
            ]

            embeddings = model.encode(
                texts,
                normalize_embeddings=True,
                convert_to_numpy=True,
                batch_size=32
            )

            # 4. Associate each embedding with its source row
            records = [
                (row[0], embedding.tolist())
                for row, embedding in zip(data, embeddings, strict=True)
            ]

            conn.executemany("""
                INSERT INTO article_embeddings
                VALUES (?, CAST(? AS FLOAT[384]))
            """, records)

            last_row_id = data[-1][0]
            processed += len(records)

            print(f"Processed {processed}/{total} records")

        # 5. Create the enriched table
        conn.execute("""
            CREATE OR REPLACE TABLE diamond.article_enriched AS
            SELECT
                s.* EXCLUDE (_row_id),
                e.embedding
            FROM article_source s
            LEFT JOIN article_embeddings e USING (_row_id)
        """)

        conn.execute("COMMIT")

        count = conn.execute("""
            SELECT COUNT(*) FROM diamond.article_enriched
        """).fetchone()[0]

        print(f"Successfully saved {count} enriched records")

    except Exception:
        conn.execute("ROLLBACK")
        raise

    finally:
        conn.close()

if __name__ == "__main__":
    process()