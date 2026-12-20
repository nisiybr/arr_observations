select 
dc.COMPANY_NAME,
dd.DAT_DATE,
dd."YEAR",
dd."SEMESTER",
dd."QUARTER",
fa.VL_ARR_USD,
da.URL AS ARTICLE_SOURCE
from gold.fact_arr fa
left join gold.dim_company dc USING (SK_DIM_COMPANY)
left join gold.dim_article da USING (SK_DIM_ARTICLE)
left join gold.dim_date dd USING (SK_DIM_DATE)
ORDER BY da.COMPANY_NAME, DAT_DATE