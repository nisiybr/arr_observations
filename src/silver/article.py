import logging
from src.utils.data_transformation import (
    cast_string_to_integer,
    convert_currency,
    get_clean_money_value,
    get_company_age_at_published_date,
    get_company_name_from_aliases,
    get_currency_type,
    get_most_recent_row,
    parse_date_string,
    summarize_category,
)
from src.utils.file_handler import read_csv, write_csv
from pathlib import Path


logger = logging.getLogger(__name__)

def write_silver(target_path,result):
    columns = [
        "article_id",
        "title",
        "original_company_name",
        "company_name",
        "is_company_found",
        "company_founded_year",
        "company_age",
        "company_headquarters",
        "company_employee_count",
        "company_size_category",
        "company_industry",
        "company_original_industry",
        "company_is_public",
        "company_stock_ticker",
        "published_date",
        "published_date_year",
        "category",
        "revenue",
        "summary",
        "url",
        "author",
        "word_count",
        "revenue_raw",
        "revenue_cleaned",
        "is_range_mid_point",
        "original_currency",
        "revenue_in_usd",
        "conversion_rate_to_usd",
        "original_published_date",
        "original_category",
        "batch_id",
        "ingested_at",
    ]
    write_csv(path=target_path, columns=columns, data=result)


def get_company_data():

    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    
    company_path = PROJECT_ROOT / "assets" / "silver" / "company.csv"
    return read_csv(company_path)


def get_company_names():

    company_data = get_company_data()
    company_names = [c["company_name"] for c in company_data]
    return list(set(company_names))


def lookup_company_name(company_name: str):
    from difflib import get_close_matches

    distinct_company_names = get_company_names()
    company_name_for_lookup = company_name.upper()
    
    for lookup_company in distinct_company_names:
        found = False
        if company_name_for_lookup == lookup_company:            
            found = True
            break

    if found:
        return company_name_for_lookup, True
    else:
        company_for_fuzzy_lookup = (
            get_company_name_from_aliases(company_name_for_lookup)
            .replace(" AI", "")
            .replace("INC.", "")
            .replace("CORPORATION", "")
            .replace(" ", "")
            .strip()
        )
        company_name_found = get_close_matches(
            company_for_fuzzy_lookup, distinct_company_names, n=1, cutoff=0.7
        )
        if len(company_name_found) > 0:
            return company_name_found[0], True
        else:
            logger.error(f"Company Name {company_name_for_lookup} don't have a match with company metadata")
            return company_name_for_lookup, False


def get_company_metadata(company_name: str):

    not_found = "NOT FOUND"
    company_data = get_company_data()
    filtered_company_data = [
        i for i in company_data if company_name == i["company_name"]
    ]

    if len(filtered_company_data) > 0:
        company_data = filtered_company_data[0]
        return {
            "company_name": company_data["company_name"],
            "founded_year": company_data["founded_year"],
            "headquarters": company_data["headquarters"],
            "employee_count": company_data["employee_count"],
            "company_size_category": company_data["company_size_category"],
            "industry": company_data["industry"],
            "original_industry": company_data["original_industry"],
            "is_public": company_data["is_public"],
            "stock_ticker": company_data["stock_ticker"],
        }
    else:
        return {
            "company_name": not_found,
            "founded_year": None,
            "headquarters": not_found,
            "employee_count": None,
            "company_size_category": not_found,
            "industry": not_found,
            "original_industry": not_found,
            "is_public": not_found,
            "stock_ticker": not_found,
        }

def process():

    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    source_path = PROJECT_ROOT / "assets" / "bronze" / "article.csv"
    target_path = PROJECT_ROOT / "assets" / "silver" / "article.csv"

    result = read_csv(source_path)

    for row in result:
        revenue_cleaned, is_range_mid_point = get_clean_money_value(row["revenue"])

        row["revenue_raw"] = row["revenue"]
        row["revenue_cleaned"] = revenue_cleaned
        row["is_range_mid_point"] = is_range_mid_point
        row["original_currency"] = get_currency_type(row, "revenue")
        revenue_converted, conversion_rate_to_usd = convert_currency(
            value=row["revenue_cleaned"],
            from_currency=row["original_currency"],
            to_currency="USD",
        )
        row["revenue_in_usd"] = revenue_converted
        row["revenue"] = row["revenue_in_usd"]
        row["conversion_rate_to_usd"] = conversion_rate_to_usd

        row["original_published_date"] = row["published_date"]
        row["published_date"] = parse_date_string(row["original_published_date"])
        row["published_date_year"] = row["published_date"].year

        row["original_category"] = row["category"]
        row["category"] = summarize_category(row["original_category"])

        try:
            row["word_count"] = cast_string_to_integer(row["word_count"])
        except ValueError as e:
            logger.warning(
                "Erro ao converter %r para inteiro: %s",
                row["word_count"], e,
            )
            row["word_count"] = None


        row["original_company_name"] = row["company_name"]
        company_name_lookup, is_company_found = lookup_company_name(row["company_name"])
        row["company_name"] = company_name_lookup
        row["is_company_found"] = is_company_found

        company_metadata = get_company_metadata(row["company_name"])
        row["company_founded_year"] = company_metadata["founded_year"]
        row["company_headquarters"] = company_metadata["headquarters"]
        row["company_employee_count"] = company_metadata["employee_count"]
        row["company_size_category"] = company_metadata["company_size_category"]
        row["company_industry"] = company_metadata["industry"]
        row["company_original_industry"] = company_metadata["original_industry"]
        row["company_is_public"] = company_metadata["is_public"]
        row["company_stock_ticker"] = company_metadata["stock_ticker"]

        row["company_age"] = get_company_age_at_published_date(row["company_founded_year"],row["published_date_year"])

    deduplicated_rows = get_most_recent_row(source=result,strong_key="article_id")
    write_silver(target_path,deduplicated_rows)


if __name__ == "__main__":
    process()