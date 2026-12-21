import duckdb
from pathlib import Path


def process():
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    print(PROJECT_ROOT)
    dim_date_path = PROJECT_ROOT / "assets" / "gold" / "dim_date.csv"
    dim_article_path = PROJECT_ROOT / "assets" / "gold" / "dim_article.csv"
    dim_company_path = PROJECT_ROOT / "assets" / "gold" / "dim_company.csv"
    fact_arr_path = PROJECT_ROOT / "assets" / "gold" / "fact_arr.csv"

    with duckdb.connect("arr_observation.duckdb") as conn:
        conn.execute(f"""
            INSERT INTO gold.dim_date BY NAME
            SELECT *
            FROM read_csv(
                '{dim_date_path}',
                header = true,
                all_varchar = true
            )
        """)
    
        conn.execute(f"""
            INSERT INTO gold.dim_article BY NAME
            SELECT *
            FROM read_csv(
                '{dim_article_path}',
                header = true,
                all_varchar = true
            )
        """)



        conn.execute(f"""
            INSERT INTO gold.dim_company BY NAME
            SELECT *
            FROM read_csv(
                '{dim_company_path}',
                header = true,
                all_varchar = true
            )
        """)  

        conn.execute(f"""
            INSERT INTO gold.fact_arr BY NAME
            SELECT *
            FROM read_csv(
                '{fact_arr_path}',
                header = true,
                all_varchar = true
            )
        """)
if __name__ == "__main__":
    process()        