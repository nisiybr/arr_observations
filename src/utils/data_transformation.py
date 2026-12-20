from datetime import datetime
from typing import Literal


def get_currency_type(object: dict, attribute_name: str):

    if "USD" in object[attribute_name] or "$" in object[attribute_name]:
        return "USD"
    elif "¥" in object[attribute_name]:
        return "JPY"
    elif "£" in object[attribute_name]:
        return "GBP"
    elif "€" in object[attribute_name]:
        return "EUR"
    else:
        return "NOT REGISTERED"


def get_multiplier(money_string: str):

    money_string = money_string.upper()

    if "M" in money_string or "MILLION" in money_string:
        return 1_000_000
    elif "B" in money_string or "BILLION" in money_string:
        return 1_000_000_000
    elif "T" in money_string or "TRILLION" in money_string:
        return 1_000_000_000_000
    else:
        return 1


def get_clean_money_value(money_string: str):
    import re

    try:
        if money_string == "":
            return None, False

        values = money_string.split("-")
        for i, value in enumerate(values):
            new_value = value.replace(",", "")
            new_value = (
                float(re.sub(r"[^0-9.]", "", new_value)),
                get_multiplier(value),
            )
            values[i] = new_value[0] * new_value[1]

        is_range_midpoint = len(values) > 1

        if is_range_midpoint:
            return int(sum(values) / len(values)), True
        else:
            return int(values[0]), False
    except ValueError:
        return None, None


def convert_currency(
    value,
    from_currency: Literal["USD", "JPY", "GBP", "EUR", "NOT REGISTERED"],
    to_currency: Literal["USD", "JPY", "GBP", "EUR", "NOT REGISTERED"],
):
    allowed_currencies = [
        "USD",
        "JPY",
        "GBP",
        "EUR",
    ]
    conversion_rates = {
        "USD": {"USD": 1},
        "EUR": {"USD": 1.1},
        "GBP": {"USD": 1.27},
        "JPY": {"USD": 1 / 150},
    }

    if from_currency in allowed_currencies and to_currency in allowed_currencies:
        conversion_rate = conversion_rates[from_currency][to_currency]
        return int(value * conversion_rate), conversion_rate
    else:
        return None, None

    # "$1.470B",1470000000
    # "$1,470 million",1470000000
    # "$1950.0 million",1950000000
    # "$1.077B", 1077000000
    # "$602.0M", 602000000
    # "", None


def parse_date_string(date_string: str) -> datetime:
    mask = ""
    if "T" in date_string:
        mask = "%Y-%m-%dT%H:%M:%SZ"
    elif "/" in date_string:
        mask = "%m/%d/%Y"
    elif "," in date_string:
        mask = "%B %d, %Y"
    elif " " in date_string:
        mask = "%d %b %Y"
    elif "-" in date_string:
        mask = "%Y-%m-%d"
    try:
        return datetime.strptime(date_string, mask)
    except ValueError as e:
        # print(e)
        try:
            return datetime.strptime(date_string, "%m-%d-%Y")
        except ValueError as e:
            # print(e)
            return datetime.strptime(date_string, "%d-%m-%Y")


def summarize_category(
    category_name: str,
) -> Literal[
    "FINTECH",
    "SOFTWARE",
    "DATA",
    "AI_ML",
    "SECURITY",
    "CLOUD",
]:

    category_name = category_name.upper().strip()
    categories = {
        "ARTIFICIAL INTELLIGENCE": "AI_ML",
        "AI & ML": "AI_ML",
        "AI/ML": "AI_ML",
        "MACHINE LEARNING": "AI_ML",
        "CLOUD COMPUTING": "CLOUD",
        "CLOUD": "CLOUD",
        "CLOUD SERVICES": "CLOUD",
        "ANALYTICS": "DATA",
        "BIG DATA": "DATA",
        "DATA ANALYTICS": "DATA",
        "FINANCIAL TECHNOLOGY": "FINTECH",
        "FINTECH": "FINTECH",
        "FINANCE": "FINTECH",
        "SECURITY": "SECURITY",
        "INFOSEC": "SECURITY",
        "CYBERSECURITY": "SECURITY",
        "SOFTWARE": "SOFTWARE",
        "ENTERPRISE SOFTWARE": "SOFTWARE",
        "SAAS": "SOFTWARE",
    }
    try:
        return categories[category_name]
    except Exception as e:
        print(e)
        return


def explode_json(json_dict: dict):

    rows = []
    for key, value in json_dict.items():
        value["company_name"] = key
        rows.append(value)

    return rows


def get_company_size(employee_count):

    if employee_count < 0:
        raise ValueError("employee_count cannot be negative")

    if employee_count < 10_000:
        company_size = "small"
    elif employee_count < 30_000:
        company_size = "medium"
    elif employee_count >= 30_000:
        company_size = "large"

    return company_size


def get_company_age_at_published_date(year_founded: int, published_year: int) -> int:
    return int(published_year - year_founded)
