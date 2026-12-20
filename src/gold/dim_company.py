from src.utils.file_handler import read_csv
from src.utils.data_transformation import process_dimension

def get_company_data():
    path = "E:\\Git\\yipitdata\\assets\\silver\\company.csv"
    return read_csv(path)


def get_remmaped_columns():
    return 


if __name__ == "__main__":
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
        ]

    remmaped_columns = {
        "company_name":"COMPANY_NAME",
        "founded_year":"FOUNDED_YEAR",
        "headquarters":"HQ_LOCATION",
        "employee_count":"EMPLOYEE_COUNT",
        "company_size_category":"COMPANY_SIZE_CATEGORY",
        "is_public":"IS_PUBLIC",
        "industry":"INDUSTRY_NAME",
        "stock_ticker":"STOCK_TICKER",
    }

    data = get_company_data()
    
    process_dimension(
        path=dimension_path,
        columns=columns,
        remmaped_columns=remmaped_columns,
        sk="SK_DIM_COMPANY",
        data=data,
        overwrite=True
    )

    

