import sqlite3
import tempfile
import unittest
from pathlib import Path

from briefing_store import BriefingStore


class StoreSafetyTests(unittest.TestCase):
    def test_text_primary_keys_are_not_null(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = BriefingStore(str(Path(tmpdir) / "history.sqlite3"))
            with store._connect() as connection:
                items = {
                    row["name"]: row
                    for row in connection.execute("PRAGMA table_info(items)")
                }
                appearances = {
                    row["name"]: row
                    for row in connection.execute("PRAGMA table_info(appearances)")
                }
                source_runs = {
                    row["name"]: row
                    for row in connection.execute("PRAGMA table_info(source_runs)")
                }

            self.assertEqual(items["item_key"]["notnull"], 1)
            self.assertEqual(items["item_key"]["pk"], 1)
            self.assertEqual(appearances["run_date"]["notnull"], 1)
            self.assertEqual(appearances["item_key"]["notnull"], 1)
            self.assertEqual(source_runs["run_date"]["notnull"], 1)
            self.assertEqual(source_runs["source"]["notnull"], 1)

    def test_foreign_keys_are_enforced(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = BriefingStore(str(Path(tmpdir) / "history.sqlite3"))
            with self.assertRaises(sqlite3.IntegrityError):
                with store._connect() as connection:
                    connection.execute(
                        """
                        INSERT INTO appearances (
                            run_date, item_key, rank, section, score,
                            source_count, selected
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        ("2026-08-30", "missing-item", 1, "ai", 10, 1, 0),
                    )

    def test_connections_are_closed(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = BriefingStore(str(Path(tmpdir) / "history.sqlite3"))
            with store._connect() as connection:
                self.assertEqual(connection.execute("SELECT 1").fetchone()[0], 1)
                live = connection
            with self.assertRaises(sqlite3.ProgrammingError):
                live.execute("SELECT 1")


if __name__ == "__main__":
    unittest.main()
