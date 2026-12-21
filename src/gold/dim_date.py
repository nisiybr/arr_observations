from datetime import datetime, timedelta
from src.utils.file_handler import write_csv
from pathlib import Path



def get_quarter(month: int):
    if month <= 3:
        return 1
    elif month <= 6:
        return 2
    elif month <= 9:
        return 3
    elif month <= 12:
        return 4
    else:
        return None


def get_semester(month: int):
    if month <= 6:
        return 1
    elif month <= 12:
        return 2
    else:
        return None

def process():

    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    print(PROJECT_ROOT)

    start = datetime(2020, 1, 1)
    end = datetime(2027, 1, 1)

    calendar = []
    date = start
    while date < end:
        calendar.append(
            {
                "SK_DIM_DATE": int(date.strftime("%Y%m%d")),
                "DAT_DATE": date.strftime("%Y-%m-%d"),
                "DAT_DATETIME": date.strftime("%Y-%m-%d %H:%M:%S"),
                "YEAR": int(date.strftime("%Y")),
                "MONTH": int(date.strftime("%m")),
                "DAY": int(date.strftime("%d")),
                "QUARTER": get_quarter(int(date.strftime("%m"))),
                "SEMESTER": get_semester(int(date.strftime("%m"))),
                "DAY_OF_WEEK": date.strftime("%A"),
                "MONTH_FULL_NAME": date.strftime("%B"),
                "MONTH_ABR": date.strftime("%b"),
            }
        )
        date = date + timedelta(days=1)

    path_dim_date = PROJECT_ROOT / "assets" / "gold"  / "dim_date.csv"
    columns = [
        "SK_DIM_DATE",
        "DAT_DATE",
        "DAT_DATETIME",
        "YEAR",
        "MONTH",
        "DAY",
        "QUARTER",
        "SEMESTER",
        "DAY_OF_WEEK",
        "MONTH_FULL_NAME",
        "MONTH_ABR",
    ]
    write_csv(path_dim_date, columns, calendar)

if __name__ == "__main__":
    process()