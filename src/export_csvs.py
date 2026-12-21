import duckdb
from pathlib import Path
import os

def process():

    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    output_path = PROJECT_ROOT / "database" / "export" / "ai_articles_enriched.csv"
    directory = Path(output_path).parent
    os.makedirs(directory,exist_ok=True)

    with duckdb.connect("arr_observation.duckdb") as conn:
        conn.execute(f"""
            COPY (
                SELECT
                    da.ARTICLE_CODE AS article_id,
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
                    dc.COMPANY_SIZE_CATEGORY AS company_size_category,
                    dda.embedding as embedding
                FROM gold.fact_arr fa
                LEFT JOIN gold.dim_company dc USING (SK_DIM_COMPANY)
                LEFT JOIN gold.dim_article da USING (SK_DIM_ARTICLE)
                LEFT JOIN gold.dim_date dd USING (SK_DIM_DATE)
                LEFT JOIN diamond.article_enriched dda on dda.article_id = da.ARTICLE_CODE
                WHERE fa.VL_ARR_USD > 50000000
                AND dd."YEAR" BETWEEN 2022 AND 2024
                AND (
                    da.CATEGORY_NAME = 'AI_ML'
                    OR dc.INDUSTRY_NAME = 'AI_ML'
                )
                ORDER BY fa.COMPANY_NAME, da.PUBLISHED_DATE
            )
            TO '{output_path.as_posix().replace("'", "''")}'
            (FORMAT CSV, HEADER)
        """)


        output_path = PROJECT_ROOT / "database" / "export" / "fact_arr.csv"
        conn.execute(f"""
            COPY (
                SELECT
                    *
                FROM gold.fact_arr fa
            )
            TO '{output_path.as_posix().replace("'", "''")}'
            (FORMAT CSV, HEADER)
        """)

        output_path = PROJECT_ROOT / "database" / "export" / "dim_date.csv"
        conn.execute(f"""
            COPY (
                SELECT
                    *
                FROM gold.dim_date fa
            )
            TO '{output_path.as_posix().replace("'", "''")}'
            (FORMAT CSV, HEADER)
        """)

        output_path = PROJECT_ROOT / "database" / "export" / "dim_company.csv"
        conn.execute(f"""
            COPY (
                SELECT
                    *
                FROM gold.dim_company fa
            )
            TO '{output_path.as_posix().replace("'", "''")}'
            (FORMAT CSV, HEADER)
        """)    

        output_path = PROJECT_ROOT / "database" / "export" / "dim_article.csv"
        conn.execute(f"""
            COPY (
                SELECT
                    *
                FROM gold.dim_article fa
            )
            TO '{output_path.as_posix().replace("'", "''")}'
            (FORMAT CSV, HEADER)
        """)    
        

    print("CSVs exported successfully.")

if __name__ == "__main__":
    process()