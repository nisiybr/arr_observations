from src.utils.file_handler import read_json, write_csv
from src.utils.data_transformation import explode_json, get_company_size, summarize_category


if __name__ == "__main__":
    source_path = "E:\\Git\\yipitdata\\assets\\landing\\company_metadata.json"
    target_path = "E:\\Git\\yipitdata\\assets\\silver\\company.csv"

    result = read_json(source_path)
    rows = explode_json(result)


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
    ]

    write_csv(path=target_path,columns=columns,data=rows)