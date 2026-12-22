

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

# Search for similar articles
Run the pipeline first to generate the article embeddings. Then query them from
the command line:

Fill similar articles in duckDb articles enriched table

```bash
py -m src.diamond.find_similar
```

The result is a JSON list containing each `article_id` and its cosine
`similarity` score. The function can also be imported:

```python
from src.utils.cosine_similarity_search import find_similar_articles

results = find_similar_articles("AI-powered customer support", top_k=5)
```

# Generate required csv outputs
Be aware to not lock the .duckdb file with other tool like dbeaver or other DBMS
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
- **Internet Connection Required?:** Yes, for embedding model download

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