import duckdb

def process():
    with duckdb.connect("arr_observation.duckdb") as conn:

        conn.execute("CREATE SCHEMA IF NOT EXISTS gold")

        conn.execute("""
            CREATE OR REPLACE TABLE gold.dim_date (
                SK_DIM_DATE INTEGER,
                DAT_DATE DATE,
                DAT_DATETIME DATETIME,
                YEAR INTEGER,
                MONTH INTEGER,
                DAY INTEGER,
                QUARTER INTEGER,
                SEMESTER INTEGER,
                DAY_OF_WEEK VARCHAR,
                MONTH_FULL_NAME VARCHAR,
                MONTH_ABR VARCHAR
            )

        """)


        conn.execute("""
            CREATE OR REPLACE TABLE gold.fact_arr (
                SK_DIM_DATE INTEGER,
                SK_DIM_ARTICLE INTEGER,
                SK_DIM_COMPANY INTEGER,
                COMPANY_NAME VARCHAR,
                COMPANY_AGE INTEGER,
                VL_ARR_USD LONG,
                _INSERTED_AT DATETIME
                )
        """)

        conn.execute("""
            CREATE OR REPLACE TABLE gold.dim_company (
                SK_DIM_COMPANY        INTEGER,
                COMPANY_NAME          VARCHAR,
                FOUNDED_YEAR          INTEGER,
                HQ_LOCATION           VARCHAR,
                EMPLOYEE_COUNT        INTEGER,
                COMPANY_SIZE_CATEGORY VARCHAR,
                IS_PUBLIC             BOOLEAN,
                INDUSTRY_NAME         VARCHAR,
                STOCK_TICKER          VARCHAR,
                _INSERTED_AT          DATETIME,
                _UPDATED_AT           DATETIME
            )
        """)


        conn.execute("""
        CREATE OR REPLACE TABLE gold.dim_article (
            SK_DIM_ARTICLE          INTEGER,
            ARTICLE_CODE            VARCHAR,
            ARTICLE_TITLE           VARCHAR,
            COMPANY_NAME            VARCHAR,
            IS_COMPANY_FOUND        BOOLEAN,
            ORIGINAL_CATEGORY_NAME  VARCHAR,
            CATEGORY_NAME           VARCHAR,
            ORIGINAL_PUBLISHED_DATE VARCHAR,
            PUBLISHED_DATE          TIMESTAMP,
            PUBLISHED_DATE_YEAR     INTEGER,
            SUMMARY                 VARCHAR,
            URL                     VARCHAR,
            AUTHOR                  VARCHAR,
            WORD_COUNT              INTEGER,
            ORIGINAL_CURRENCY       VARCHAR,
            REVENUE_RAW             VARCHAR,
            IS_RANGE_MIDPOINT       BOOLEAN,
            _INSERTED_AT            DATETIME,
            _UPDATED_AT             DATETIME
        );
        """)

        conn.close()
if __name__ == "__main__":
    process()