from src.utils.file_handler import read_csv, write_csv
from src.utils.data_transformation import get_company_size, summarize_category,get_most_recent_row
from pathlib import Path


def process():
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    source_path = PROJECT_ROOT / "assets" / "bronze" / "company.csv"
    target_path = PROJECT_ROOT / "assets" / "silver" / "company.csv"

    rows = read_csv(source_path)

    for row in rows:
        try:
            row['company_size_category'] = get_company_size(row['employee_count'])
        except Exception as e:
            print(e)
            row['company_size_category'] = 'NOT INFORMED'

        row['original_industry'] = row['industry']
        row['company_name'] = row['company_name'].upper()
        row['industry'] = summarize_category(row['original_industry'])

        row['stock_ticker'] = 'NOT INFORMED' if row['stock_ticker'] == "" or row['stock_ticker'] == None else row['stock_ticker'].upper()

    columns = [
        "company_name",
        "founded_year",
        "headquarters",
        "employee_count",
        "company_size_category",
        "industry",
        "original_industry",
        "is_public",
        "stock_ticker",
        "batch_id",
        "ingested_at",
    ]

    deduplicated_rows = get_most_recent_row(source=rows,strong_key="company_name")

    write_csv(path=target_path,columns=columns,data=deduplicated_rows)

if __name__ == "__main__":
    process()