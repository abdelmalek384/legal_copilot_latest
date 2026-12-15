"""Tests for safe tenant catalog and SQLite database provisioning."""
import os
import sqlite3
import stat
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from tenant_catalog import (
    TenantCatalogError,
    initialize_catalog,
    provision_tenant_database,
    resolve_tenant_database,
    resolve_tenant_database_for_maintenance,
)


class TenantCatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "tenants"
        self.catalog = sqlite3.connect(":memory:")
        self.catalog.execute("CREATE TABLE firms(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        for firm_id in (3, 4, 8, 9, 10, 11, 12, 17, 21, 22, 23, 24, 30, 31, 32, 33, 34):
            self.catalog.execute(
                "INSERT INTO firms(id,name) VALUES(?,?)", (firm_id, f"Firm {firm_id}")
            )
        self.catalog.execute("""
            CREATE TABLE database_profile (
                singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                profile TEXT NOT NULL
            )
        """)
        self.catalog.execute(
            "INSERT INTO database_profile(singleton,profile) VALUES(1,'control_plane')"
        )
        self.catalog.executescript("""
            CREATE TRIGGER database_profile_no_update
            BEFORE UPDATE ON database_profile
            BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
            CREATE TRIGGER database_profile_no_delete
            BEFORE DELETE ON database_profile
            BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
        """)
        self.catalog.execute("""
            CREATE TABLE tenant_database_catalog (
                firm_id INTEGER PRIMARY KEY CHECK(firm_id > 0)
                    REFERENCES firms(id) ON DELETE RESTRICT,
                database_file TEXT UNIQUE,
                status TEXT NOT NULL CHECK(status IN ('provisioning','provisioned','failed','disabled')),
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                last_error_code TEXT
            )
        """)
        self.catalog.commit()
        initialize_catalog(self.catalog)

    def tearDown(self):
        self.catalog.close()
        self.temp.cleanup()

    def test_macos_var_folders_alias_can_provision_and_resolve_tenant_database(self):
        if os.name != "posix" or not Path("/private/var").is_dir():
            self.skipTest("macOS /private/var alias is not available")
        var_alias = Path("/var")
        try:
            mode = os.lstat(var_alias).st_mode
        except OSError as exc:
            self.skipTest(f"Cannot inspect /var alias: {exc}")
        if not stat.S_ISLNK(mode) or var_alias.resolve() != Path("/private/var"):
            self.skipTest("/var is not the exact macOS /private/var system alias")
        canonical_temp = Path(self.temp.name).resolve()
        if not canonical_temp.is_relative_to(Path("/private/var")):
            self.skipTest("Temporary test directory is not under /private/var")
        alias_root = var_alias.joinpath(*canonical_temp.parts[3:], "tenants")
        provisioned = provision_tenant_database(
            self.catalog, 3, alias_root, self.initialize_tenant
        )
        resolved = resolve_tenant_database(self.catalog, 3, alias_root)
        self.assertEqual(resolved, provisioned)
        self.assertTrue(resolved.is_file())
        self.assertTrue(resolved.is_relative_to(Path("/private/var")))

    @staticmethod
    def initialize_tenant(db):
        db.execute("CREATE TABLE tenant_marker (value TEXT NOT NULL)")
        db.execute("INSERT INTO tenant_marker(value) VALUES('initialized')")
        db.execute("""
            CREATE TABLE database_profile (
                singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                profile TEXT NOT NULL
            )
        """)
        db.execute("INSERT INTO database_profile(singleton,profile) VALUES(1,'firm')")
        db.executescript("""
            CREATE TRIGGER database_profile_no_update
            BEFORE UPDATE ON database_profile
            BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
            CREATE TRIGGER database_profile_no_delete
            BEFORE DELETE ON database_profile
            BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
        """)
        db.executescript("""
            CREATE TABLE tenant_database_binding (
                singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                firm_id INTEGER NOT NULL CHECK(firm_id>0),
                bound_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TRIGGER tenant_database_binding_no_update
            BEFORE UPDATE ON tenant_database_binding
            BEGIN SELECT RAISE(ABORT, 'tenant database firm binding is immutable'); END;
            CREATE TRIGGER tenant_database_binding_no_delete
            BEFORE DELETE ON tenant_database_binding
            BEGIN SELECT RAISE(ABORT, 'tenant database firm binding is immutable'); END;
        """)
        db.commit()

    def test_catalog_rejects_wrong_profile_or_noop_profile_guards(self):
        db = sqlite3.connect(":memory:")
        try:
            db.execute("CREATE TABLE firms(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
            db.execute("""
                CREATE TABLE tenant_database_catalog (
                    firm_id INTEGER PRIMARY KEY CHECK(firm_id > 0)
                        REFERENCES firms(id) ON DELETE RESTRICT,
                    database_file TEXT UNIQUE,
                    status TEXT NOT NULL CHECK(status IN ('provisioning','provisioned','failed','disabled')),
                    created_at TEXT NOT NULL DEFAULT (datetime('now')),
                    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                    last_error_code TEXT
                )
            """)
            db.execute("CREATE TABLE database_profile (singleton INTEGER PRIMARY KEY CHECK(singleton=1), profile TEXT NOT NULL)")
            db.execute("INSERT INTO database_profile(singleton,profile) VALUES(1,'firm')")
            db.executescript("""
                CREATE TRIGGER database_profile_no_update BEFORE UPDATE ON database_profile
                BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
                CREATE TRIGGER database_profile_no_delete BEFORE DELETE ON database_profile
                BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
            """)
            db.commit()
            with self.assertRaisesRegex(TenantCatalogError, "trusted control-plane profile"):
                initialize_catalog(db)
        finally:
            db.close()

    def test_catalog_rejects_noop_profile_guards(self):
        db = sqlite3.connect(":memory:")
        try:
            db.execute("CREATE TABLE firms(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
            db.execute("""
                CREATE TABLE tenant_database_catalog (
                    firm_id INTEGER PRIMARY KEY CHECK(firm_id > 0)
                        REFERENCES firms(id) ON DELETE RESTRICT,
                    database_file TEXT UNIQUE,
                    status TEXT NOT NULL CHECK(status IN ('provisioning','provisioned','failed','disabled')),
                    created_at TEXT NOT NULL DEFAULT (datetime('now')),
                    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                    last_error_code TEXT
                )
            """)
            db.execute("CREATE TABLE database_profile (singleton INTEGER PRIMARY KEY CHECK(singleton=1), profile TEXT NOT NULL)")
            db.execute("INSERT INTO database_profile(singleton,profile) VALUES(1,'control_plane')")
            db.executescript("""
                CREATE TRIGGER database_profile_no_update BEFORE UPDATE ON database_profile
                BEGIN SELECT 1; END;
                CREATE TRIGGER database_profile_no_delete BEFORE DELETE ON database_profile
                BEGIN SELECT 1; END;
            """)
            db.commit()
            with self.assertRaisesRegex(TenantCatalogError, "trusted control-plane profile"):
                initialize_catalog(db)
        finally:
            db.close()

    def test_untrusted_catalog_is_not_modified_before_profile_validation(self):
        db = sqlite3.connect(":memory:")
        try:
            db.execute("CREATE TABLE firms(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
            db.commit()
            with self.assertRaisesRegex(TenantCatalogError, "trusted control-plane profile"):
                initialize_catalog(db)
            self.assertIsNone(db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='tenant_database_catalog'"
            ).fetchone())
        finally:
            db.close()

    def test_catalog_initialization_requires_migration_managed_catalog_table(self):
        db = sqlite3.connect(":memory:")
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("CREATE TABLE firms(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
            db.execute("""
                CREATE TABLE database_profile (
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                    profile TEXT NOT NULL
                )
            """)
            db.execute("INSERT INTO database_profile(singleton,profile) VALUES(1,'control_plane')")
            db.executescript("""
                CREATE TRIGGER database_profile_no_update BEFORE UPDATE ON database_profile
                BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
                CREATE TRIGGER database_profile_no_delete BEFORE DELETE ON database_profile
                BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
            """)
            db.commit()
            with self.assertRaisesRegex(TenantCatalogError, "catalog table must be created by control-plane migrations"):
                initialize_catalog(db)
            self.assertIsNone(db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='tenant_database_catalog'"
            ).fetchone())
        finally:
            db.close()

    def test_catalog_initialization_requires_migration_managed_firms_table(self):
        db = sqlite3.connect(":memory:")
        try:
            with self.assertRaisesRegex(TenantCatalogError, "firms table must be created by migrations"):
                initialize_catalog(db)
            self.assertIsNone(db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='tenant_database_catalog'"
            ).fetchone())
        finally:
            db.close()

    def test_existing_catalog_without_firm_foreign_key_is_rejected(self):
        db = sqlite3.connect(":memory:")
        try:
            db.execute("CREATE TABLE firms(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
            db.execute("CREATE TABLE database_profile (singleton INTEGER PRIMARY KEY CHECK(singleton=1), profile TEXT NOT NULL)")
            db.execute("INSERT INTO database_profile(singleton,profile) VALUES(1,'control_plane')")
            db.executescript("""
                CREATE TRIGGER database_profile_no_update BEFORE UPDATE ON database_profile
                BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
                CREATE TRIGGER database_profile_no_delete BEFORE DELETE ON database_profile
                BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
            """)
            db.execute("""
                CREATE TABLE tenant_database_catalog (
                    firm_id INTEGER PRIMARY KEY,
                    database_file TEXT UNIQUE,
                    status TEXT NOT NULL CHECK(status IN ('provisioning','provisioned','failed','disabled')),
                    created_at TEXT NOT NULL DEFAULT (datetime('now')),
                    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                    last_error_code TEXT
                )
            """)
            db.commit()
            with self.assertRaisesRegex(TenantCatalogError, "missing its firm ownership constraint"):
                initialize_catalog(db)
        finally:
            db.close()

    def test_catalog_with_existing_orphan_firm_reference_is_rejected(self):
        db = sqlite3.connect(":memory:")
        try:
            db.execute("CREATE TABLE firms(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
            db.execute("CREATE TABLE database_profile (singleton INTEGER PRIMARY KEY CHECK(singleton=1), profile TEXT NOT NULL)")
            db.execute("INSERT INTO database_profile(singleton,profile) VALUES(1,'control_plane')")
            db.executescript("""
                CREATE TRIGGER database_profile_no_update BEFORE UPDATE ON database_profile
                BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
                CREATE TRIGGER database_profile_no_delete BEFORE DELETE ON database_profile
                BEGIN SELECT RAISE(ABORT, 'database profile binding is immutable'); END;
            """)
            db.execute("""
                CREATE TABLE tenant_database_catalog (
                    firm_id INTEGER PRIMARY KEY CHECK(firm_id > 0)
                        REFERENCES firms(id) ON DELETE RESTRICT,
                    database_file TEXT UNIQUE,
                    status TEXT NOT NULL CHECK(status IN ('provisioning','provisioned','failed','disabled')),
                    created_at TEXT NOT NULL DEFAULT (datetime('now')),
                    updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                    last_error_code TEXT
                )
            """)
            db.execute("PRAGMA foreign_keys=OFF")
            db.execute("""
                INSERT INTO tenant_database_catalog(firm_id,database_file,status)
                VALUES(404,NULL,'failed')
            """)
            db.commit()
            with self.assertRaisesRegex(TenantCatalogError, "invalid firm ownership references"):
                initialize_catalog(db)
        finally:
            db.close()

    def test_provision_requires_an_existing_firm(self):
        with self.assertRaisesRegex(sqlite3.IntegrityError, "FOREIGN KEY"):
            provision_tenant_database(self.catalog, 404, self.root, self.initialize_tenant)
        self.assertIsNone(self.catalog.execute(
            "SELECT 1 FROM tenant_database_catalog WHERE firm_id=404"
        ).fetchone())

    @unittest.skipUnless(os.name == "posix", "POSIX directory permission enforcement is required")
    def test_existing_storage_root_permissions_are_restricted(self):
        self.root.mkdir(parents=True, mode=0o755)
        os.chmod(self.root, 0o755)
        provision_tenant_database(self.catalog, 17, self.root, self.initialize_tenant)
        self.assertEqual(stat.S_IMODE(os.lstat(self.root).st_mode), 0o700)

    def test_provision_and_resolve_uses_catalog_not_client_path(self):
        initialize_catalog(self.catalog)
        path = provision_tenant_database(self.catalog, 17, self.root, self.initialize_tenant)
        self.assertTrue(path.is_file())
        self.assertEqual(resolve_tenant_database(self.catalog, 17, self.root), path)
        tenant = sqlite3.connect(path)
        try:
            self.assertEqual(tenant.execute("SELECT value FROM tenant_marker").fetchone()[0], "initialized")
        finally:
            tenant.close()
        row = self.catalog.execute(
            "SELECT status,database_file FROM tenant_database_catalog WHERE firm_id=17"
        ).fetchone()
        self.assertEqual(row[0], "provisioned")
        self.assertEqual(Path(row[1]).name, row[1])

    def test_provision_is_idempotent_for_existing_tenant(self):
        first = provision_tenant_database(self.catalog, 3, self.root, self.initialize_tenant)
        second = provision_tenant_database(
            self.catalog, 3, self.root,
            lambda db: (_ for _ in ()).throw(AssertionError("must not reinitialize")),
        )
        self.assertEqual(first, second)

    def test_failed_initialization_cleans_file_and_records_failure(self):
        def fail(db):
            db.execute("CREATE TABLE partial (id INTEGER)")
            raise RuntimeError("initializer failed")

        with self.assertRaisesRegex(RuntimeError, "initializer failed"):
            provision_tenant_database(self.catalog, 4, self.root, fail)
        row = self.catalog.execute(
            "SELECT database_file,status,last_error_code FROM tenant_database_catalog WHERE firm_id=4"
        ).fetchone()
        self.assertEqual(row, (None, "failed", "provisioning_failed"))
        self.assertEqual(list(self.root.glob("tenant-4-*.sqlite3")), [])

    @unittest.skipUnless(os.name == "posix", "POSIX file permission enforcement is required")
    def test_posix_chmod_failure_aborts_provisioning_and_cleans_file(self):
        real_chmod = os.chmod

        def fail_database_file_chmod(path, mode):
            if str(path).endswith(".sqlite3"):
                raise OSError("permission denied")
            return real_chmod(path, mode)

        with patch("tenant_catalog.os.chmod", side_effect=fail_database_file_chmod):
            with self.assertRaisesRegex(TenantCatalogError, "Cannot enforce restrictive permissions"):
                provision_tenant_database(self.catalog, 34, self.root, self.initialize_tenant)
        row = self.catalog.execute(
            "SELECT database_file,status,last_error_code FROM tenant_database_catalog WHERE firm_id=34"
        ).fetchone()
        self.assertEqual(row, (None, "failed", "provisioning_failed"))
        self.assertEqual(list(self.root.glob("tenant-34-*.sqlite3")), [])

    def test_provision_enables_foreign_key_enforcement_for_initializer(self):
        def initialize_with_invalid_reference(db):
            self.initialize_tenant(db)
            db.execute("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
            db.execute("CREATE TABLE child (parent_id INTEGER REFERENCES parent(id))")
            db.execute("INSERT INTO child(parent_id) VALUES(404)")

        with self.assertRaises(sqlite3.IntegrityError):
            provision_tenant_database(
                self.catalog, 24, self.root, initialize_with_invalid_reference
            )

        row = self.catalog.execute(
            "SELECT database_file,status,last_error_code FROM tenant_database_catalog WHERE firm_id=24"
        ).fetchone()
        self.assertEqual(row, (None, "failed", "provisioning_failed"))
        self.assertEqual(list(self.root.glob("tenant-24-*.sqlite3")), [])

    def test_provision_rejects_foreign_key_violations_and_cleans_partial_file(self):
        def initialize_with_broken_reference(db):
            self.initialize_tenant(db)
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("CREATE TABLE parent (id INTEGER PRIMARY KEY)")
            db.execute("CREATE TABLE child (parent_id INTEGER REFERENCES parent(id))")
            # Deliberately disable enforcement to simulate a malformed schema/data
            # initializer; foreign_key_check must catch what integrity_check misses.
            db.execute("PRAGMA foreign_keys=OFF")
            db.execute("INSERT INTO child(parent_id) VALUES(404)")

        with self.assertRaisesRegex(TenantCatalogError, "foreign-key validation"):
            provision_tenant_database(
                self.catalog, 23, self.root, initialize_with_broken_reference
            )

        row = self.catalog.execute(
            "SELECT database_file,status,last_error_code FROM tenant_database_catalog WHERE firm_id=23"
        ).fetchone()
        self.assertEqual(row, (None, "failed", "provisioning_failed"))
        self.assertEqual(list(self.root.glob("tenant-23-*.sqlite3")), [])


    def test_provision_rejects_missing_or_wrong_firm_profile(self):
        def without_profile(db):
            db.execute("CREATE TABLE marker (value TEXT)")

        def wrong_profile(db):
            self.initialize_tenant(db)
            db.execute("DROP TRIGGER database_profile_no_update")
            db.execute("DROP TRIGGER database_profile_no_delete")
            db.execute("UPDATE database_profile SET profile='legal_corpus' WHERE singleton=1")

        def without_profile_guards(db):
            db.execute("CREATE TABLE marker (value TEXT)")
            db.execute("""
                CREATE TABLE database_profile (
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                    profile TEXT NOT NULL
                )
            """)
            db.execute("INSERT INTO database_profile(singleton,profile) VALUES(1,'firm')")

        def with_noop_binding_guards(db):
            self.initialize_tenant(db)
            db.execute("DROP TRIGGER tenant_database_binding_no_update")
            db.execute("DROP TRIGGER tenant_database_binding_no_delete")
            db.executescript("""
                CREATE TRIGGER tenant_database_binding_no_update
                BEFORE UPDATE ON tenant_database_binding
                BEGIN SELECT 1; END;
                CREATE TRIGGER tenant_database_binding_no_delete
                BEFORE DELETE ON tenant_database_binding
                BEGIN SELECT 1; END;
            """)

        for firm_id, initializer, message in (
            (30, without_profile, "missing its required firm schema profile binding"),
            (31, wrong_profile, "not bound to the firm schema profile"),
            (32, without_profile_guards, "profile binding lacks effective immutable guards"),
            (33, with_noop_binding_guards, "firm binding lacks effective immutable guards"),
        ):
            with self.subTest(firm_id=firm_id), self.assertRaisesRegex(TenantCatalogError, message):
                provision_tenant_database(self.catalog, firm_id, self.root, initializer)
            row = self.catalog.execute(
                "SELECT database_file,status,last_error_code FROM tenant_database_catalog WHERE firm_id=?",
                (firm_id,),
            ).fetchone()
            self.assertEqual(row, (None, "failed", "provisioning_failed"))
            self.assertEqual(list(self.root.glob(f"tenant-{firm_id}-*.sqlite3")), [])


    def test_unprovisioned_or_unknown_tenant_is_denied(self):
        with self.assertRaises(TenantCatalogError):
            resolve_tenant_database(self.catalog, 999, self.root)

    def test_invalid_firm_id_rejected(self):
        for value in (0, -1, True, "17"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                provision_tenant_database(self.catalog, value, self.root, self.initialize_tenant)

    def test_catalog_path_tampering_is_rejected(self):
        provision_tenant_database(self.catalog, 8, self.root, self.initialize_tenant)
        self.catalog.execute(
            "UPDATE tenant_database_catalog SET database_file=? WHERE firm_id=8",
            ("../../other.sqlite3",),
        )
        with self.assertRaises(TenantCatalogError):
            resolve_tenant_database(self.catalog, 8, self.root)

    def test_missing_provisioned_database_fails_closed(self):
        path = provision_tenant_database(self.catalog, 9, self.root, self.initialize_tenant)
        path.unlink()
        with self.assertRaisesRegex(TenantCatalogError, "missing"):
            resolve_tenant_database(self.catalog, 9, self.root)

    def test_symlink_to_another_tenant_database_is_rejected(self):
        first = provision_tenant_database(self.catalog, 11, self.root, self.initialize_tenant)
        second = provision_tenant_database(self.catalog, 12, self.root, self.initialize_tenant)
        # Catalog filenames are validated; use the exact catalog filename for
        # firm 11 and replace its directory entry with a symlink to firm 12.
        row = self.catalog.execute(
            "SELECT database_file FROM tenant_database_catalog WHERE firm_id=11"
        ).fetchone()
        first.unlink()
        (self.root / row[0]).symlink_to(second)
        with self.assertRaisesRegex(TenantCatalogError, "symlink"):
            resolve_tenant_database(self.catalog, 11, self.root)

    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    def test_hardlinked_tenant_database_is_rejected(self):
        path = provision_tenant_database(self.catalog, 17, self.root, self.initialize_tenant)
        external_alias = Path(self.temp.name) / "outside-tenant-root.sqlite3"
        os.link(path, external_alias)
        self.assertEqual(path.stat().st_nlink, 2)
        with self.assertRaisesRegex(TenantCatalogError, "must not be hard-linked"):
            resolve_tenant_database(self.catalog, 17, self.root)

    def test_disabled_tenant_cannot_be_resolved(self):
        provision_tenant_database(self.catalog, 10, self.root, self.initialize_tenant)
        self.catalog.execute(
            "UPDATE tenant_database_catalog SET status='disabled' WHERE firm_id=10"
        )
        with self.assertRaises(TenantCatalogError):
            resolve_tenant_database(self.catalog, 10, self.root)


    def test_maintenance_resolution_allows_disabled_tenant_but_not_failed_tenant(self):
        path = provision_tenant_database(self.catalog, 10, self.root, self.initialize_tenant)
        self.catalog.execute(
            "UPDATE tenant_database_catalog SET status='disabled' WHERE firm_id=10"
        )
        self.catalog.commit()
        self.assertEqual(
            resolve_tenant_database_for_maintenance(self.catalog, 10, self.root), path
        )
        self.catalog.execute(
            "INSERT INTO tenant_database_catalog(firm_id,status,last_error_code) "
            "VALUES(9,'failed','provisioning_failed')"
        )
        self.catalog.commit()
        with self.assertRaises(TenantCatalogError):
            resolve_tenant_database_for_maintenance(self.catalog, 9, self.root)

    @unittest.skipUnless(os.name == "posix", "POSIX symbolic links are required")
    def test_symlinked_storage_root_parent_is_rejected_before_provisioning(self):
        real_parent = Path(self.temp.name) / "real-parent"
        real_parent.mkdir()
        alias_parent = Path(self.temp.name) / "parent-alias"
        alias_parent.symlink_to(real_parent, target_is_directory=True)
        real_root = real_parent / "tenants"
        alias_root = alias_parent / "tenants"
        with self.assertRaisesRegex(TenantCatalogError, "storage root.*symlink"):
            provision_tenant_database(self.catalog, 23, alias_root, self.initialize_tenant)
        self.assertFalse(real_root.exists())

    @unittest.skipUnless(os.name == "posix", "POSIX symbolic links are required")
    def test_symlinked_storage_root_parent_is_rejected_during_resolution(self):
        real_parent = Path(self.temp.name) / "real-parent"
        real_parent.mkdir()
        real_root = real_parent / "tenants"
        provision_tenant_database(self.catalog, 24, real_root, self.initialize_tenant)
        alias_parent = Path(self.temp.name) / "parent-alias"
        alias_parent.symlink_to(real_parent, target_is_directory=True)
        with self.assertRaisesRegex(TenantCatalogError, "storage root.*symlink"):
            resolve_tenant_database(self.catalog, 24, alias_parent / "tenants")

    def test_catalog_rejects_junctioned_storage_root_ancestor(self):
        junction = Path(self.temp.name) / "junction-parent"
        junction.mkdir()

        def is_junction(path):
            return path == junction

        with patch.object(Path, "is_junction", new=is_junction):
            with self.assertRaisesRegex(TenantCatalogError, "storage root.*symlink"):
                provision_tenant_database(
                    self.catalog, 30, junction / "tenants", self.initialize_tenant
                )
        self.assertFalse((junction / "tenants").exists())

    def test_symlinked_storage_root_is_rejected_before_provisioning(self):
        real_root = Path(self.temp.name) / "real-tenants"
        real_root.mkdir()
        link_root = Path(self.temp.name) / "tenants-link"
        link_root.symlink_to(real_root, target_is_directory=True)
        with self.assertRaisesRegex(TenantCatalogError, "storage root.*symlink"):
            provision_tenant_database(self.catalog, 21, link_root, self.initialize_tenant)
        self.assertEqual(list(real_root.iterdir()), [])

    def test_symlinked_storage_root_is_rejected_during_resolution(self):
        real_root = Path(self.temp.name) / "real-tenants"
        real_root.mkdir()
        link_root = Path(self.temp.name) / "tenants-link"
        link_root.symlink_to(real_root, target_is_directory=True)
        with self.assertRaisesRegex(TenantCatalogError, "storage root.*symlink"):
            resolve_tenant_database(self.catalog, 22, link_root)


if __name__ == "__main__":
    unittest.main()
