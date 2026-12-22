

# Clone repo
```bash
git clone https://github.com/nisiybr/arr_observations.git
```

# Create python virtual environment
```bash
cd arr_observations
python -m venv .venv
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
This command will:
- ingest data from landing to bronze (if it gets an error source file will be moved for quarantine folder, else it will be moved to processed folder)
- process the article and company bronze inputs in parallel; both are attempted, and the pipeline continues only if both succeed
- read data from bronze folder, apply treatments, enrich data and save it on the silver folder
- read data from silver folder, and model it in a dimensional model star schema on gold folder
- read from gold and save on duckdb tables
- read from duckdb gold tables and embed data saving it on diamond schema (semantic layer)
- a log file is generated at: assets\logs
- a duckDB database is generated at .\arr_observation.duckdb

```bash
python -m src.main
```

# Landing file validation

The landing inputs are checked before bronze ingestion. `assets/landing/tech_news.csv`
must contain the expected 10 columns (`article_id`, `title`, `company_name`,
`published_date`, `category`, `revenue`, `summary`, `url`, `author`, and
`word_count`); each data row must have the same number of values. Column order
does not matter. Each company record in `assets/landing/company_metadata.json`
must contain exactly `founded_year`, `headquarters`, `employee_count`,
`industry`, `is_public`, and `stock_ticker`.

If either file does not match its schema, the pipeline logs an error, moves the
file to `assets/quarantine` with a unique filename, and raises an exception
instead of ingesting it. Execution logs are written under `assets/logs`.

# Generate required csv outputs
Be aware to not lock the .duckdb file with other tool like dbeaver or other DBMS
Files will be generated at: database\export
```bash
python -m src.export_csvs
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




# Example of Use and Queries

## Search for similar articles
Run the pipeline first to generate the article embeddings. Then query them from
the command line:

Fill similar articles in duckDb articles enriched table

```bash
python -m src.diamond.find_similar
```

The result is a JSON list containing each `article_id` and its cosine
`similarity` score. The function can also be imported:

```python
from src.utils.cosine_similarity_search import find_similar_articles

results = find_similar_articles("AI-powered customer support", top_k=5)
```

## Hybrid article search

Run the pipeline first to create `diamond.article_enriched` and its article
embeddings. The module can be run from the command line with either text or an
article ID:

```bash
python -m src.utils.hybrid_search --query-text "AI-powered customer support"
python -m src.utils.hybrid_search --article-id ART0002
```

Override the result count and SQL filters with command-line options:

```powershell
python -m src.utils.hybrid_search `
  --query-text "AI-powered customer support" `
  --top-k 10 `
  --category AI_ML `
  --start-year 2022 `
  --end-year 2024 `
  --min-arr-usd 50000000
```

In Bash, replace the line-ending backticks with `\`. Run
`python -m src.utils.hybrid_search --help` to see all options.

The function filters `diamond.article_enriched` in SQL, then combines embedding
similarity with title/summary token overlap using reciprocal-rank fusion. The
same search is available from Python:

```python
from src.utils.hybrid_search import hybrid_search

results = hybrid_search(query_text="AI-powered customer support")
similar_articles = hybrid_search(article_id="ART0002", top_k=10)
```

Pass exactly one of `query_text` or `article_id`. Article-ID searches reuse that
article's embedding and exclude it from the results. The function returns a
list of dictionaries containing `article_id`, `hybrid_score`,
`cosine_similarity`, and `lexical_score`.

By default, candidates must match `AI_ML` in either the `category` or
`industry` column, have a publication date from 2022 through 2024 (inclusive),
and have `arr_usd >= 50000000`; up to 5 results are returned. The `--category`
option (or `category` Python argument) sets the value matched against both
columns. Override these defaults as needed:

```python
results = hybrid_search(
    query_text="AI-powered customer support",
    top_k=10,
    category="AI_ML",
    start_year=2022,
    end_year=2024,
    min_arr_usd=50_000_000,
)
```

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
