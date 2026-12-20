select 
da.ARTICLE_CODE AS article_id
,da.ARTICLE_TITLE AS article_ticle
,dc.COMPANY_NAME AS company_name
,da.PUBLISHED_DATE AS published_date
,da.CATEGORY_NAME as category
,fa.VL_ARR_USD  as arr_arr_usd
,da.SUMMARY  as summary
,da.URL as url 
,dc.INDUSTRY_NAME as industry
,dc.FOUNDED_YEAR as founded_year
,dc.HQ_LOCATION as headquarters
,dc.EMPLOYEE_COUNT as employee_count
,dc.is_public as is_public
,dc.STOCK_TICKER as stock_ticker
,da.COMPANY_AGE as company_age
,dc.COMPANY_SIZE_CATEGORY  as company_size_category
from gold.fact_arr fa
left join gold.dim_company dc USING (SK_DIM_COMPANY)
left join gold.dim_article da USING (SK_DIM_ARTICLE)
left join gold.dim_date dd USING (SK_DIM_DATE)
ORDER BY da.COMPANY_NAME, DAT_DATE