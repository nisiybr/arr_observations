import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from src import export_csvs


class TestExportCsvs(unittest.TestCase):
    def test_process_creates_export_directory_and_exports_all_csvs(self):
        project_root = Path(export_csvs.__file__).resolve().parents[1]
        export_directory = project_root / "database" / "export"

        connection = MagicMock()
        connection_context = MagicMock()
        connection_context.__enter__.return_value = connection

        with patch.object(export_csvs.os, "makedirs") as makedirs:
            with patch.object(
                export_csvs.duckdb, "connect", return_value=connection_context
            ) as connect:
                with patch("builtins.print") as print_mock:
                    export_csvs.process()

        makedirs.assert_called_once_with(export_directory, exist_ok=True)
        connect.assert_called_once_with("arr_observation.duckdb")
        self.assertEqual(connection.execute.call_count, 5)

        executed_queries = [call.args[0] for call in connection.execute.call_args_list]

        expected_tables = [
            "gold.fact_arr",
            "gold.fact_arr fa",
            "gold.dim_date fa",
            "gold.dim_company fa",
            "gold.dim_article fa",
        ]
        for query, table in zip(executed_queries, expected_tables):
            self.assertIn(table, query)

        expected_files = [
            "ai_articles_enriched.csv",
            "fact_arr.csv",
            "dim_date.csv",
            "dim_company.csv",
            "dim_article.csv",
        ]
        for query, filename in zip(executed_queries, expected_files):
            self.assertIn((export_directory / filename).as_posix(), query)
            self.assertIn("(FORMAT CSV, HEADER)", query)

        self.assertIn("WHERE fa.VL_ARR_USD > 50000000", executed_queries[0])
        self.assertIn('AND dd."YEAR" BETWEEN 2022 AND 2024', executed_queries[0])
        self.assertIn("da.CATEGORY_NAME = 'AI_ML'", executed_queries[0])
        print_mock.assert_called_once_with("CSVs exported successfully.")

    def test_process_does_not_connect_when_export_directory_creation_fails(self):
        with patch.object(
            export_csvs.os,
            "makedirs",
            side_effect=OSError("cannot create export directory"),
        ):
            with patch.object(export_csvs.duckdb, "connect") as connect:
                with patch("builtins.print") as print_mock:
                    with self.assertRaisesRegex(
                        OSError, "cannot create export directory"
                    ):
                        export_csvs.process()

        connect.assert_not_called()
        print_mock.assert_not_called()

    def test_process_propagates_database_error_without_printing_success(self):
        connection = MagicMock()
        connection.execute.side_effect = RuntimeError("export query failed")
        connection_context = MagicMock()
        connection_context.__enter__.return_value = connection

        with patch.object(export_csvs.os, "makedirs"):
            with patch.object(
                export_csvs.duckdb, "connect", return_value=connection_context
            ):
                with patch("builtins.print") as print_mock:
                    with self.assertRaisesRegex(
                        RuntimeError, "export query failed"
                    ):
                        export_csvs.process()

        print_mock.assert_not_called()


if __name__ == "__main__":
    unittest.main()
