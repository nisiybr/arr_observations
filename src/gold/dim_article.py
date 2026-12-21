from src.utils.data_transformation import process_dimension
from src.utils.file_handler import read_csv
from pathlib import Path

def process():

    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    print(PROJECT_ROOT)

    silver_path = PROJECT_ROOT / "assets" / "silver"  / "article.csv"
    dimension_path = PROJECT_ROOT / "assets" / "gold"  / "dim_article.csv"

    columns = [
        "SK_DIM_ARTICLE",
        "ARTICLE_CODE",
        "ARTICLE_TITLE",
        "COMPANY_NAME",
        "IS_COMPANY_FOUND",
        "ORIGINAL_CATEGORY_NAME",
        "CATEGORY_NAME",
        "ORIGINAL_PUBLISHED_DATE",
        "PUBLISHED_DATE",
        "PUBLISHED_DATE_YEAR",
        "SUMMARY",
        "URL",
        "AUTHOR",
        "WORD_COUNT",
        "ORIGINAL_CURRENCY",
        "REVENUE_RAW",
        "IS_RANGE_MIDPOINT",
        "_INSERTED_AT",
        "_UPDATED_AT",
    ]

    remmaped_columns = {
        "article_id": "ARTICLE_CODE",
        "title": "ARTICLE_TITLE",
        "company_name": "COMPANY_NAME",
        "is_company_found": "IS_COMPANY_FOUND",
        "original_category": "ORIGINAL_CATEGORY_NAME",
        "category": "CATEGORY_NAME",
        "original_published_date": "ORIGINAL_PUBLISHED_DATE",
        "published_date": "PUBLISHED_DATE",
        "published_date_year": "PUBLISHED_DATE_YEAR",
        "summary": "SUMMARY",
        "url": "URL",
        "author": "AUTHOR",
        "word_count": "WORD_COUNT",
        "original_currency": "ORIGINAL_CURRENCY",
        "revenue_raw": "REVENUE_RAW",
        "is_range_mid_point": "IS_RANGE_MIDPOINT",
    }

    data = read_csv(silver_path)

    process_dimension(
        path=dimension_path,
        columns=columns,
        remmaped_columns=remmaped_columns,
        sk="SK_DIM_ARTICLE",
        natural_key="ARTICLE_CODE",
        data=data,
        overwrite=False,
    )

if __name__ == "__main__":
    process()