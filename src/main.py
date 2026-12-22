import logging
from concurrent.futures import ThreadPoolExecutor, as_completed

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


def _run_process(name, process):
    logger.info("Starting %s", name)
    process()
    logger.info("Finished %s", name)


def process_bronze_inputs():
    processes = (
        ("process_bronze_article", process_bronze_article),
        ("process_bronze_company", process_bronze_company),
    )
    errors = []

    with ThreadPoolExecutor(max_workers=len(processes)) as executor:
        futures = {
            executor.submit(_run_process, name, process): name
            for name, process in processes
        }
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as error:
                logger.exception("Failed %s", futures[future])
                errors.append(error)

    if errors:
        raise errors[0]


def main():
    logger.info("Execution started")
    logger.info("Starting process_create_table")
    process_create_table()
    logger.info("Finished process_create_table")
    process_bronze_inputs()
    logger.info("Starting process_silver_company")
    process_silver_company()
    logger.info("Finished process_silver_company")
    logger.info("Starting process_silver_article")
    process_silver_article()
    logger.info("Finished process_silver_article")
    logger.info("Starting process_dim_date")
    process_dim_date()
    logger.info("Finished process_dim_date")
    logger.info("Starting process_dim_company")
    process_dim_company()
    logger.info("Finished process_dim_company")
    logger.info("Starting process_dim_article")
    process_dim_article()
    logger.info("Finished process_dim_article")
    logger.info("Starting process_fact_arr")
    process_fact_arr()
    logger.info("Finished process_fact_arr")
    logger.info("Starting process_load_data")
    process_load_data()
    logger.info("Finished process_load_data")
    logger.info("Starting process_diamond")
    process_diamond()
    logger.info("Finished process_diamond")
    logger.info("Execution finished")


if __name__ == "__main__":
    main()