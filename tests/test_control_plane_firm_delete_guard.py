"""Regression for the control-plane firm-to-tenant deletion boundary."""
import sqlite3
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MIGRATION = ROOT / "migrations" / "control_plane" / "0028_prevent_firm_delete_with_tenant_database.sql"


class FirmTenantDeleteGuardTests(unittest.TestCase):
    def test_firm_with_tenant_catalog_entry_cannot_be_deleted_even_if_fk_cascades(self):
        db = sqlite3.connect(":memory:")
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("CREATE TABLE firms(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
            # Deliberately use CASCADE to prove the trigger independently protects
            # the mapping if a future schema change weakens the declared FK.
            db.execute("""
                CREATE TABLE tenant_database_catalog (
                    firm_id INTEGER PRIMARY KEY REFERENCES firms(id) ON DELETE CASCADE,
                    database_file TEXT,
                    status TEXT NOT NULL
                )
            """)
            db.execute("INSERT INTO firms(id,name) VALUES(41,'Fixture firm')")
            db.execute("""
                INSERT INTO tenant_database_catalog(firm_id,database_file,status)
                VALUES(41,'tenant-41-fixture.sqlite3','provisioned')
            """)
            db.commit()
            db.executescript(MIGRATION.read_text(encoding="utf-8"))

            with self.assertRaisesRegex(
                sqlite3.IntegrityError, "explicit offboarding is required"
            ):
                db.execute("DELETE FROM firms WHERE id=41")

            self.assertEqual(
                db.execute("SELECT id FROM firms WHERE id=41").fetchone(), (41,)
            )
            self.assertEqual(
                db.execute(
                    "SELECT firm_id,status FROM tenant_database_catalog WHERE firm_id=41"
                ).fetchone(),
                (41, "provisioned"),
            )
        finally:
            db.close()

    def test_firm_without_tenant_catalog_entry_can_be_deleted(self):
        db = sqlite3.connect(":memory:")
        try:
            db.execute("CREATE TABLE firms(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
            db.execute("""
                CREATE TABLE tenant_database_catalog (
                    firm_id INTEGER PRIMARY KEY REFERENCES firms(id) ON DELETE CASCADE,
                    database_file TEXT,
                    status TEXT NOT NULL
                )
            """)
            db.execute("INSERT INTO firms(id,name) VALUES(42,'Fixture firm')")
            db.commit()
            db.executescript(MIGRATION.read_text(encoding="utf-8"))
            db.execute("DELETE FROM firms WHERE id=42")
            self.assertIsNone(db.execute("SELECT id FROM firms WHERE id=42").fetchone())
        finally:
            db.close()


if __name__ == "__main__":
    unittest.main()
