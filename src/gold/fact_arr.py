from src.utils.file_handler import read_csv, write_csv
from src.utils.data_transformation import cast_string_to_integer
from datetime import datetime
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

def process():
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    arr_path = PROJECT_ROOT / "assets" / "silver" / "article.csv"
    dim_date_path = PROJECT_ROOT / "assets" / "gold" / "dim_date.csv"
    dim_article_path = PROJECT_ROOT / "assets" / "gold" / "dim_article.csv"
    dim_company_path = PROJECT_ROOT / "assets" / "gold" / "dim_company.csv"
    fact_arr_path = PROJECT_ROOT / "assets" / "gold" / "fact_arr.csv"

    arr = read_csv(arr_path)
    dim_date = read_csv(dim_date_path)
    dim_article = read_csv(dim_article_path)
    dim_company = read_csv(dim_company_path)

    fact_rows = []
    for arr_row in arr:
        try:
            revenue = cast_string_to_integer(arr_row["revenue"])
        except ValueError as e:
            logger.warning(
                "Erro ao converter %r para inteiro: %s",
                arr_row["revenue"], e,
            )
            revenue = None

        if not(revenue):
            continue

            


        fact_row = {}

        # fact fields
        fact_row["COMPANY_NAME"] = arr_row["company_name"]
        fact_row["COMPANY_AGE"] = arr_row["company_age"]
        fact_row["VL_ARR_USD"] = arr_row["revenue"]
        
        
        # lookup dimension
        found_date = False
        for date_row in dim_date:            
            if arr_row["published_date"] == date_row["DAT_DATETIME"]:
                fact_row["SK_DIM_DATE"] = date_row["SK_DIM_DATE"]
                found_date = True
                break
        
        found_article = False
        for article_row in dim_article:
            if arr_row["article_id"] == article_row["ARTICLE_CODE"]:
                fact_row["SK_DIM_ARTICLE"] = article_row["SK_DIM_ARTICLE"]
                found_article = True
                break

        found_company = False
        for company_row in dim_company:            
            if arr_row["company_name"] == company_row["COMPANY_NAME"]:
                fact_row["SK_DIM_COMPANY"] = company_row["SK_DIM_COMPANY"]
                found_company = True
                break

        if found_date == False:
            fact_row["SK_DIM_DATE"] = -1
        if found_article == False:
            fact_row["SK_DIM_ARTICLE"] = -1
        if found_company == False:
            fact_row["SK_DIM_COMPANY"] = -1

        fact_row['_INSERTED_AT'] = datetime.now()
        fact_rows.append(fact_row)

    columns = [
        "SK_DIM_DATE",
        "SK_DIM_ARTICLE",
        "SK_DIM_COMPANY",
        "COMPANY_NAME",
        "COMPANY_AGE",
        "VL_ARR_USD",
        "_INSERTED_AT",
    ]

    write_csv(fact_arr_path, columns, fact_rows)

if __name__ == "__main__":
    process()