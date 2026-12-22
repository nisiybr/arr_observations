import logging

from database.create_table import process as process_create_table
from src.bronze.article import process as process_bronze_article
from src.bronze.company import process as process_bronze_company
from src.silver.article import process as process_silver_article
from src.silver.company import process as process_silver_company
from src.gold.dim_article import process as process_dim_article
from src.gold.dim_company import process as process_dim_company
from src.gold.dim_date import process as process_dim_date
from src.gold.fact_arr import process as process_fact_arr
from database.load_data import process as process_load_data
from src.diamond.generate_embedding import process as process_diamond

from src.utils.logger import setup_logging

setup_logging()

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logger.info("Execução iniciada")
    logger.info("Iniciando process_create_table")
    process_create_table()
    logger.info("Finalizado process_create_table")
    logger.info("Iniciando process_bronze_article")
    process_bronze_article()
    logger.info("Finalizado process_bronze_article")
    logger.info("Iniciando process_bronze_company")
    process_bronze_company()
    logger.info("Finalizado process_bronze_company")
    logger.info("Iniciando process_silver_company")
    process_silver_company()
    logger.info("Finalizado process_silver_company")
    logger.info("Iniciando process_silver_article")
    process_silver_article()
    logger.info("Finalizado process_silver_article")
    logger.info("Iniciando process_dim_date")
    process_dim_date()
    logger.info("Finalizado process_dim_date")
    logger.info("Iniciando process_dim_company")
    process_dim_company()
    logger.info("Finalizado process_dim_company")
    logger.info("Iniciando process_dim_article")
    process_dim_article()
    logger.info("Finalizado process_dim_article")
    logger.info("Iniciando process_fact_arr")
    process_fact_arr()
    logger.info("Finalizado process_fact_arr")
    logger.info("Iniciando process_load_data")
    process_load_data()
    logger.info("Finalizado process_load_data")
    logger.info("Iniciando process_diamond")
    process_diamond()
    logger.info("Finalizado process_diamond")
    logger.info("Execução finalizada")