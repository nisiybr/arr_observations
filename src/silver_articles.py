from src.utils.data_transformation import (
    convert_currency,
    get_clean_money_value,
    get_currency_type,
    parse_date_string,
    summarize_category,
)
from src.utils.file_handler import read_csv

if __name__ == "__main__":
    news_path = "E:\\Git\\yipitdata\\assets\\landing\\tech_news.csv"

    result = read_csv(news_path)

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

        row['original_published_date'] = row['published_date']
        row['published_date'] = parse_date_string(row['original_published_date'])

        row['original_category'] = row['category']
        row['category'] = summarize_category(row['original_category'])


        print(row['category'], row['original_category'], sep="...")




    # print(result)

    # print(row['revenue'], get_currency_type(row,'revenue'), sep=" ... ")
    # print(get_clean_money_value("$57,950.0M - $64050.0M")[0])
    # print(get_clean_money_value("$57,950.0M")[0])


# identify ranges

# Isolate values
# remove commas
# Identify magnitude (million, billion, trillion, none)
# M / million
# B / billion
# T / trillion
