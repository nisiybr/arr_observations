from src.utils.data_transformation import process_dimension
from src.utils.file_handler import read_csv
from pathlib import Path

def process():
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    print(PROJECT_ROOT)

    silver_path = PROJECT_ROOT / "assets" / "silver"  / "company.csv"
    dimension_path = PROJECT_ROOT / "assets" / "gold"  / "dim_company.csv"    

    columns = [
        "SK_DIM_COMPANY",
        "COMPANY_NAME",
        "FOUNDED_YEAR",
        "HQ_LOCATION",
        "EMPLOYEE_COUNT",
        "COMPANY_SIZE_CATEGORY",
        "IS_PUBLIC",
        "INDUSTRY_NAME",
        "STOCK_TICKER",
        "_INSERTED_AT",
        "_UPDATED_AT",
    ]

    remmaped_columns = {
        "company_name": "COMPANY_NAME",
        "founded_year": "FOUNDED_YEAR",
        "headquarters": "HQ_LOCATION",
        "employee_count": "EMPLOYEE_COUNT",
        "company_size_category": "COMPANY_SIZE_CATEGORY",
        "is_public": "IS_PUBLIC",
        "industry": "INDUSTRY_NAME",
        "stock_ticker": "STOCK_TICKER",
    }

    data = read_csv(silver_path)

    process_dimension(
        path=dimension_path,
        columns=columns,
        remmaped_columns=remmaped_columns,
        sk="SK_DIM_COMPANY",
        natural_key = "COMPANY_NAME",
        data=data,
        overwrite=False,
    )

if __name__ == "__main__":
    process()