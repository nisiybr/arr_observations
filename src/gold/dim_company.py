from src.utils.data_transformation import process_dimension
from src.utils.file_handler import read_csv

def process():
    silver_path = "E:\\Git\\yipitdata\\assets\\silver\\company.csv"
    dimension_path = "E:\\Git\\yipitdata\\assets\\gold\\dim_company.csv"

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

    NOT_FOUND_VALUE = 'NOT FOUND'
    NOT_FOUND_ROW = {        
        "company_name": NOT_FOUND_VALUE,
        "founded_year": None,
        "headquarters": NOT_FOUND_VALUE,
        "employee_count": 0,
        "company_size_category": NOT_FOUND_VALUE,
        "is_public": False,
        "industry": NOT_FOUND_VALUE,
        "stock_ticker": NOT_FOUND_VALUE,
    }
    data.append(NOT_FOUND_ROW)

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