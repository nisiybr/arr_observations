

# Clone repo
```bash
git clone https://github.com/nisiybr/arr_observations.git
```

# Create python virtual environment
```bash
py -3.12 -m venv .venv
```

# Activate venv (Windows/Linux)
```bash
.\.venv\Scripts\Activate.ps1 (Windows)
source .venv/bin/activate (Linux)
```

# Install requirements
```bash
pip install -r requirements.txt
```

# Run the pipeline
```bash
py -m src.main
```

# Generate required csv outputs
```bash
py -m src.export_csvs
```

# Run unit tests
```bash
coverage run --source=src -m unittest discover
```

## Export coverage

```bash
coverage html
```

# System Requirements

- **OS:** Windows, Linux, or macOS
- **Python:** 3.12 (recommended)
- **RAM:** 4 GB or more recommended
- **Architecture:** 64-bit

# Example Queries

## Latest Quarter ARR View
```sql
select
dc.COMPANY_NAME
,dd.YEAR
,dd.QUARTER
,dd.DAT_DATE
,fa.VL_ARR_USD
from gold.fact_arr fa 
inner join gold.dim_date dd using (SK_DIM_DATE)
inner join gold.dim_company dc using (SK_DIM_COMPANY)
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY dc.COMPANY_NAME, dd."YEAR", dd."QUARTER"
    ORDER BY dd.DAT_DATE DESC
) = 1
order by COMPANY_NAME, YEAR, QUARTER;
```

## Latest ARR View
```sql
select
dc.COMPANY_NAME
,dd.YEAR
,dd.QUARTER
,dd.DAT_DATE
,fa.VL_ARR_USD
from gold.fact_arr fa 
inner join gold.dim_date dd using (SK_DIM_DATE)
inner join gold.dim_company dc using (SK_DIM_COMPANY)
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY dc.COMPANY_NAME
    ORDER BY dd.DAT_DATE DESC
) = 1
order by COMPANY_NAME, YEAR, QUARTER, DAT_DATE;
```