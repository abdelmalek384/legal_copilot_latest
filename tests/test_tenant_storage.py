"""Tests for catalog-backed tenant connection routing (not request authorization)."""
import os
import sqlite3
import shutil
import stat
import tempfile
import threading
import unittest
import sys
from unittest.mock import patch
from pathlib import Path

from schema_profiles import apply_profile_migrations
from tenant_catalog import initialize_catalog, provision_tenant_database, resolve_tenant_database
from tenant_storage import (
    TenantConnectionError, TenantSQLiteConnectionRouter, _path_has_symlink_component,
)

MIGRATIONS = Path(__file__).resolve().parents[1] / "migrations"


class TenantSQLiteConnectionRouterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "tenant-files"
        self.catalog_path = Path(self.temp.name) / "control-plane.sqlite3"
        self._init_catalog()

        def initialize_tenant(db):
            db.execute("PRAGMA journal_mode=WAL")
            apply_profile_migrations(db, "firm", MIGRATIONS)
            db.execute("CREATE TABLE marker (value TEXT NOT NULL)")
            db.execute("INSERT INTO marker(value) VALUES (?)", ("created",))

        with self._catalog() as catalog:
            provision_tenant_database(catalog, 101, self.root, initialize_tenant)
            provision_tenant_database(catalog, 202, self.root, initialize_tenant)

        tenant_paths = []
        for firm_id, value in ((101, "firm-a"), (202, "firm-b")):
            with self._catalog() as catalog:
                path = resolve_tenant_database(catalog, firm_id, self.root)
            tenant_paths.append(path)
            db = sqlite3.connect(path)
            try:
                db.execute("UPDATE marker SET value=?", (value,))
                db.commit()
                db.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            finally:
                db.close()
            # Migration/provisioning writes can leave empty WAL sidecars after
            # the final connection closes. Remove those fixture artifacts so
            # the symlink/FIFO tests can create the exact sidecar they intend.
            for suffix in ("-wal", "-shm"):
                sidecar = Path(str(path) + suffix)
                if sidecar.exists() or sidecar.is_symlink():
                    sidecar.unlink()

        self.router = TenantSQLiteConnectionRouter(self._catalog, self.root)

    def tearDown(self):
        self.router.close_current_thread()
        self.temp.cleanup()

    def test_macos_var_folders_system_alias_is_not_treated_as_untrusted_symlink(self):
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
        alias_path = var_alias.joinpath(*canonical_temp.parts[3:])
        self.assertFalse(_path_has_symlink_component(alias_path))

    def _init_catalog(self):
        with self._catalog() as db:
            apply_profile_migrations(db, "control_plane", MIGRATIONS)
            db.executemany(
                "INSERT INTO firms(id,name) VALUES(?,?)",
                [(101, "Firm A"), (202, "Firm B")],
            )
            db.commit()
            initialize_catalog(db)

    def _catalog(self):
        return sqlite3.connect(self.catalog_path)

    def test_rejects_tenant_database_without_wal_mode(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        with sqlite3.connect(path) as db:
            self.assertEqual(db.execute("PRAGMA journal_mode=DELETE").fetchone()[0].lower(), "delete")

        with self.assertRaisesRegex(TenantConnectionError, "must use WAL journal mode"):
            self.router.connection_for_firm(101)

    def test_routes_to_distinct_catalog_selected_databases(self):
        a = self.router.connection_for_firm(101)
        b = self.router.connection_for_firm(202)
        self.assertEqual(a.execute("SELECT value FROM marker").fetchone()[0], "firm-a")
        self.assertEqual(b.execute("SELECT value FROM marker").fetchone()[0], "firm-b")
        self.assertIsNot(a, b)

    def test_same_path_database_replacement_revokes_cached_tenant_connection(self):
        connection = self.router.connection_for_firm(101)
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        replacement = self.root / "replacement-tenant.sqlite3"
        with sqlite3.connect(replacement) as db:
            db.execute("CREATE TABLE replacement_sentinel(value TEXT)")
            db.execute("INSERT INTO replacement_sentinel VALUES('not firm 101')")
        if os.name == "posix":
            os.chmod(replacement, 0o600)
        os.replace(replacement, path)

        with self.assertRaisesRegex(TenantConnectionError, "database file was replaced"):
            self.router.connection_for_firm(101)
        with self.assertRaisesRegex(sqlite3.ProgrammingError, "closed"):
            connection.execute("SELECT 1")

    @unittest.skipUnless(os.name == "posix", "POSIX file permission bits are required")
    def test_permissive_file_mode_revokes_cached_tenant_connection(self):
        connection = self.router.connection_for_firm(101)
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        os.chmod(path, 0o644)
        with self.assertRaisesRegex(TenantConnectionError, "permissions allow group/other access"):
            self.router.connection_for_firm(101)
        with self.assertRaisesRegex(sqlite3.ProgrammingError, "closed"):
            connection.execute("SELECT 1")

    @unittest.skipUnless(os.name == "posix", "POSIX symlinks are required")
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs Linux syscalls")
    def test_database_symlink_replacement_during_open_is_rejected(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        backup = Path(self.temp.name) / "tenant-original.sqlite3"
        original_connect = sqlite3.connect
        opened = []

        def connect_then_replace_with_symlink(database, *args, **kwargs):
            connection = original_connect(database, *args, **kwargs)
            if str(database) == str(path):
                opened.append(connection)
                os.replace(path, backup)
                path.symlink_to(backup)
            return connection

        with patch("tenant_storage.sqlite3.connect", side_effect=connect_then_replace_with_symlink):
            with self.assertRaisesRegex(
                TenantConnectionError, "changed to a symbolic link while opening"
            ):
                self.router.connection_for_firm(101)

        self.assertEqual(len(opened), 1)
        with self.assertRaises(sqlite3.ProgrammingError):
            opened[0].execute("SELECT 1")

    @unittest.skipUnless(os.name == "posix", "POSIX symbolic links and hard links are required")
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs Linux syscalls")
    def test_symlinked_parent_replacement_during_open_is_rejected(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        outside_root = Path(self.temp.name) / "outside-tenant-root"
        outside_root.mkdir()
        outside_alias = outside_root / path.name
        os.link(path, outside_alias)
        parked_root = Path(self.temp.name) / "parked-tenant-root"
        original_connect = sqlite3.connect
        opened = []

        def connect_then_replace_parent_with_symlink(database, *args, **kwargs):
            connection = original_connect(database, *args, **kwargs)
            if str(database) == str(path):
                opened.append(connection)
                os.rename(self.root, parked_root)
                self.root.symlink_to(outside_root, target_is_directory=True)
            return connection

        with patch("tenant_storage.sqlite3.connect", side_effect=connect_then_replace_parent_with_symlink):
            with self.assertRaisesRegex(
                TenantConnectionError, "changed to a symbolic link while opening"
            ):
                self.router.connection_for_firm(101)

        self.assertEqual(len(opened), 1)
        with self.assertRaises(sqlite3.ProgrammingError):
            opened[0].execute("SELECT 1")
        self.assertTrue(outside_alias.is_file())
        self.assertTrue((parked_root / path.name).is_file())

    def test_router_rejects_junctioned_tenant_database_parent(self):
        junction = Path(self.temp.name) / "junction-parent"
        junction.mkdir()
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)

        def is_junction(candidate):
            return candidate == junction

        with patch.object(Path, "is_junction", new=is_junction), \
             patch("tenant_storage.resolve_tenant_database", return_value=junction / path.name):
            with self.assertRaisesRegex(TenantConnectionError, "symbolic-link component"):
                self.router.connection_for_firm(101)

    @unittest.skipUnless(os.name == "posix", "POSIX file permission bits are required")
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs Linux syscalls")
    def test_database_permissions_changed_during_open_are_rejected(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        original_connect = sqlite3.connect
        opened = []

        def connect_then_expose(database, *args, **kwargs):
            connection = original_connect(database, *args, **kwargs)
            if str(database) == str(path):
                opened.append(connection)
                os.chmod(path, 0o644)
            return connection

        with patch("tenant_storage.sqlite3.connect", side_effect=connect_then_expose):
            with self.assertRaisesRegex(
                TenantConnectionError, "permissions changed while opening"
            ):
                self.router.connection_for_firm(101)

        self.assertEqual(len(opened), 1)
        with self.assertRaises(sqlite3.ProgrammingError):
            opened[0].execute("SELECT 1")

    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs Linux syscalls")
    def test_database_hardlink_added_after_cache_revokes_connection(self):
        connection = self.router.connection_for_firm(101)
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        external_alias = Path(self.temp.name) / "outside-cached-database"
        try:
            os.link(path, external_alias)
            self.assertEqual(path.stat().st_nlink, 2)
            with self.assertRaisesRegex(
                TenantConnectionError, "must not have hard-link aliases"
            ):
                self.router.connection_for_firm(101)
            with self.assertRaises(sqlite3.ProgrammingError):
                connection.execute("SELECT 1")
        finally:
            external_alias.unlink(missing_ok=True)
            self.router.close_current_thread()

    @unittest.skipUnless(os.name == "posix", "POSIX file permission bits are required")
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs Linux syscalls")
    def test_permissive_sqlite_sidecar_revokes_cached_tenant_connection(self):
        connection = self.router.connection_for_firm(101)
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        sidecar = Path(str(path) + "-wal")
        sidecar.write_text("synthetic WAL sidecar", encoding="utf-8")
        os.chmod(sidecar, 0o644)
        with self.assertRaisesRegex(TenantConnectionError, "sidecar permissions allow group/other access"):
            self.router.connection_for_firm(101)
        with self.assertRaisesRegex(sqlite3.ProgrammingError, "closed"):
            connection.execute("SELECT 1")

    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs Linux syscalls")
    def test_hardlinked_sqlite_sidecar_revokes_cached_tenant_connection(self):
        connection = self.router.connection_for_firm(101)
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        sidecar = Path(str(path) + "-wal")
        sidecar.unlink(missing_ok=True)
        sidecar.write_text("synthetic WAL sidecar", encoding="utf-8")
        external_alias = Path(self.temp.name) / "outside-tenant-wal"
        os.link(sidecar, external_alias)
        self.assertEqual(sidecar.stat().st_nlink, 2)
        with self.assertRaisesRegex(TenantConnectionError, "sidecar must not be hard-linked"):
            self.router.connection_for_firm(101)
        with self.assertRaises(sqlite3.ProgrammingError):
            connection.execute("SELECT 1")

    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs Linux syscalls")
    def test_database_hardlink_created_during_open_is_rejected(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        external_alias = Path(self.temp.name) / "outside-database-race"
        original_connect = sqlite3.connect
        opened = []
        injected = {"done": False}

        class InjectHardlinkConnection(sqlite3.Connection):
            def execute(self, sql, parameters=()):
                result = super().execute(sql, parameters)
                if sql.strip().lower() == "pragma journal_mode" and not injected["done"]:
                    os.link(path, external_alias)
                    injected["done"] = True
                return result

        def connect_with_injection(database, *args, **kwargs):
            if str(database) == str(path):
                kwargs["factory"] = InjectHardlinkConnection
            connection = original_connect(database, *args, **kwargs)
            if str(database) == str(path):
                opened.append(connection)
            return connection

        try:
            with patch("tenant_storage.sqlite3.connect", side_effect=connect_with_injection):
                with self.assertRaisesRegex(
                    TenantConnectionError, "gained a hard-link alias while opening"
                ):
                    self.router.connection_for_firm(101)
            self.assertTrue(injected["done"])
            self.assertEqual(external_alias.stat().st_nlink, 2)
            self.assertEqual(len(opened), 1)
            with self.assertRaises(sqlite3.ProgrammingError):
                opened[0].execute("SELECT 1")
        finally:
            external_alias.unlink(missing_ok=True)
            self.router.close_current_thread()

    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    @unittest.skipUnless(sys.platform.startswith("linux"), "needs Linux syscalls")
    def test_sidecar_hardlink_created_during_open_is_rejected(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        sidecar = Path(str(path) + "-wal")
        external_alias = Path(self.temp.name) / "outside-wal-race"
        original_connect = sqlite3.connect
        opened = []
        injected = {"done": False}

        class InjectHardlinkConnection(sqlite3.Connection):
            def execute(self, sql, parameters=()):
                result = super().execute(sql, parameters)
                if sql.strip().lower() == "pragma journal_mode" and not injected["done"]:
                    # Force a real uncommitted WAL write so the sidecar exists
                    # before the external alias is created.
                    super().execute("INSERT INTO marker(value) VALUES (?)", ("hardlink-race",))
                    self.assert_sidecar_ready()
                    os.link(sidecar, external_alias)
                    injected["done"] = True
                return result

            @staticmethod
            def assert_sidecar_ready():
                if not sidecar.exists():
                    raise AssertionError("SQLite WAL sidecar was not created by the journal-mode check")

        def connect_with_injection(database, *args, **kwargs):
            if str(database) == str(path):
                kwargs["factory"] = InjectHardlinkConnection
            connection = original_connect(database, *args, **kwargs)
            if str(database) == str(path):
                opened.append(connection)
            return connection

        try:
            with patch("tenant_storage.sqlite3.connect", side_effect=connect_with_injection):
                with self.assertRaisesRegex(
                    TenantConnectionError, "sidecar gained a hard-link alias while opening"
                ):
                    self.router.connection_for_firm(101)
            self.assertTrue(injected["done"])
            self.assertTrue(external_alias.is_file())
            self.assertEqual(len(opened), 1)
            with self.assertRaises(sqlite3.ProgrammingError):
                opened[0].execute("SELECT 1")
        finally:
            external_alias.unlink(missing_ok=True)
            self.router.close_current_thread()

    @unittest.skipUnless(os.name == "posix", "POSIX filesystem metadata injection")
    def test_post_open_sidecar_metadata_failure_revokes_connection(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        sidecar = Path(str(path) + "-wal")
        original_connect = sqlite3.connect
        original_lstat = os.lstat
        opened = []
        state = {"after_journal_mode": False, "failed": False}

        class TriggerConnection(sqlite3.Connection):
            def execute(self, sql, parameters=()):
                result = super().execute(sql, parameters)
                if sql.strip().lower() == "pragma journal_mode":
                    state["after_journal_mode"] = True
                return result

        def connect_with_trigger(database, *args, **kwargs):
            if str(database) == str(path):
                kwargs["factory"] = TriggerConnection
            connection = original_connect(database, *args, **kwargs)
            if str(database) == str(path):
                opened.append(connection)
            return connection

        def fail_post_open_sidecar(candidate, *args, **kwargs):
            if Path(candidate) == sidecar and state["after_journal_mode"]:
                state["failed"] = True
                raise PermissionError("injected post-open sidecar metadata failure")
            return original_lstat(candidate, *args, **kwargs)

        with patch("tenant_storage.sqlite3.connect", side_effect=connect_with_trigger), \
             patch("tenant_storage.os.lstat", side_effect=fail_post_open_sidecar):
            with self.assertRaisesRegex(
                TenantConnectionError, "sidecar metadata cannot be verified after opening"
            ):
                self.router.connection_for_firm(101)

        self.assertTrue(state["after_journal_mode"])
        self.assertTrue(state["failed"])
        self.assertEqual(len(opened), 1)
        with self.assertRaises(sqlite3.ProgrammingError):
            opened[0].execute("SELECT 1")
        self.router.close_current_thread()

    def test_unreadable_sqlite_sidecar_metadata_revokes_cached_connection(self):
        connection = self.router.connection_for_firm(101)
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        sidecar = Path(str(path) + "-wal")
        original_lstat = os.lstat

        def fail_for_sidecar(candidate, *args, **kwargs):
            if Path(candidate) == sidecar:
                raise PermissionError("injected sidecar metadata failure")
            return original_lstat(candidate, *args, **kwargs)

        with patch("tenant_storage.os.lstat", side_effect=fail_for_sidecar):
            with self.assertRaisesRegex(
                TenantConnectionError, "sidecar metadata cannot be verified"
            ):
                self.router.connection_for_firm(101)
        with self.assertRaisesRegex(sqlite3.ProgrammingError, "closed"):
            connection.execute("SELECT 1")

    @unittest.skipUnless(os.name == "posix", "POSIX symlinks are required")
    def test_symlinked_sqlite_sidecar_revokes_cached_tenant_connection(self):
        connection = self.router.connection_for_firm(101)
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        sidecar = Path(str(path) + "-wal")
        connection.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        sidecar.unlink(missing_ok=True)
        target = Path(self.temp.name) / "external-wal"
        target.write_text("synthetic WAL sidecar", encoding="utf-8")
        sidecar.symlink_to(target)
        with self.assertRaisesRegex(TenantConnectionError, "sidecar must not be a symbolic link"):
            self.router.connection_for_firm(101)
        with self.assertRaisesRegex(sqlite3.ProgrammingError, "closed"):
            connection.execute("SELECT 1")

    @unittest.skipUnless(os.name == "posix", "POSIX named pipes are required")
    def test_fifo_sqlite_sidecar_revokes_cached_tenant_connection(self):
        connection = self.router.connection_for_firm(101)
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        sidecar = Path(str(path) + "-wal")
        connection.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        sidecar.unlink(missing_ok=True)
        os.mkfifo(sidecar)
        with self.assertRaisesRegex(TenantConnectionError, "sidecar must be a regular file"):
            self.router.connection_for_firm(101)
        with self.assertRaisesRegex(sqlite3.ProgrammingError, "closed"):
            connection.execute("SELECT 1")

    def test_rejects_tenant_database_bound_to_non_firm_profile(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        with sqlite3.connect(path) as db:
            # Simulate on-disk corruption by removing the immutable guard first;
            # ordinary application SQL must not be able to rebind this marker.
            db.execute("DROP TRIGGER database_profile_no_update")
            db.execute(
                "UPDATE database_profile SET profile='legal_corpus' WHERE singleton=1"
            )
        router = TenantSQLiteConnectionRouter(self._catalog, self.root)
        with self.assertRaisesRegex(TenantConnectionError, "not bound to the firm schema profile"):
            router.connection_for_firm(101)
        router.close_current_thread()

    def test_rejects_tenant_database_without_profile_binding(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 202, self.root)
        with sqlite3.connect(path) as db:
            db.execute("DROP TABLE database_profile")
        router = TenantSQLiteConnectionRouter(self._catalog, self.root)
        with self.assertRaisesRegex(TenantConnectionError, "missing its required firm profile binding"):
            router.connection_for_firm(202)
        router.close_current_thread()

    def test_rejects_database_file_copied_from_another_firm(self):
        with self._catalog() as catalog:
            source = resolve_tenant_database(catalog, 101, self.root)
            target = resolve_tenant_database(catalog, 202, self.root)
        # Both database connections are closed here; replacing B's contents
        # with A's file must be detected by the immutable in-database binding.
        shutil.copyfile(source, target)
        router = TenantSQLiteConnectionRouter(self._catalog, self.root)
        with self.assertRaisesRegex(TenantConnectionError, "bound to a different firm"):
            router.connection_for_firm(202)
        router.close_current_thread()

    def test_router_rejects_missing_or_ineffective_profile_guards(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        with sqlite3.connect(path) as db:
            db.execute("DROP TRIGGER database_profile_no_update")
            db.execute("DROP TRIGGER database_profile_no_delete")
            db.executescript("""
                CREATE TRIGGER database_profile_no_update
                BEFORE UPDATE ON database_profile
                BEGIN SELECT 1; END;
                CREATE TRIGGER database_profile_no_delete
                BEFORE DELETE ON database_profile
                BEGIN SELECT 1; END;
            """)
        router = TenantSQLiteConnectionRouter(self._catalog, self.root)
        with self.assertRaisesRegex(TenantConnectionError, "profile binding lacks effective immutable guards"):
            router.connection_for_firm(101)
        router.close_current_thread()

    def test_router_rejects_missing_or_ineffective_firm_binding_guards(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        with sqlite3.connect(path) as db:
            db.execute("DROP TRIGGER tenant_database_binding_no_update")
            db.executescript("""
                CREATE TRIGGER tenant_database_binding_no_update
                BEFORE UPDATE ON tenant_database_binding
                BEGIN SELECT 1; END;
            """)
        router = TenantSQLiteConnectionRouter(self._catalog, self.root)
        with self.assertRaisesRegex(TenantConnectionError, "lacks effective immutable guards"):
            router.connection_for_firm(101)
        router.close_current_thread()

    def test_tenant_database_firm_binding_cannot_be_updated_or_deleted(self):
        with self._catalog() as catalog:
            path = resolve_tenant_database(catalog, 101, self.root)
        with sqlite3.connect(path) as db:
            with self.assertRaisesRegex(sqlite3.IntegrityError, "firm binding is immutable"):
                db.execute("UPDATE tenant_database_binding SET firm_id=202 WHERE singleton=1")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "firm binding is immutable"):
                db.execute("DELETE FROM tenant_database_binding WHERE singleton=1")

    def test_reuses_connection_for_same_firm_on_current_thread(self):
        first = self.router.connection_for_firm(101)
        second = self.router.connection_for_firm(101)
        self.assertIs(first, second)

    def test_same_firm_uses_distinct_connections_across_threads(self):
        barrier = threading.Barrier(2)
        connections = []
        errors = []

        def worker():
            try:
                connection = self.router.connection_for_firm(101)
                connections.append(connection)
                barrier.wait(timeout=5)
                self.assertEqual(
                    connection.execute("SELECT value FROM marker").fetchone()[0],
                    "firm-a",
                )
                barrier.wait(timeout=5)
                self.router.close_current_thread()
                with self.assertRaises(sqlite3.ProgrammingError):
                    connection.execute("SELECT 1")
            except BaseException as exc:
                errors.append(exc)

        workers = [threading.Thread(target=worker) for _ in range(2)]
        for worker_thread in workers:
            worker_thread.start()
        for worker_thread in workers:
            worker_thread.join(timeout=10)

        self.assertTrue(all(not worker_thread.is_alive() for worker_thread in workers))
        self.assertEqual(errors, [])
        self.assertEqual(len(connections), 2)
        self.assertIsNot(connections[0], connections[1])

    def test_rejects_invalid_firm_id_shapes(self):
        for value in (0, -1, True, "101", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.router.connection_for_firm(value)

    def test_catalog_open_failure_revokes_cached_connection(self):
        unavailable = {"value": False}

        def catalog_factory():
            if unavailable["value"]:
                raise sqlite3.OperationalError("catalog unavailable")
            return self._catalog()

        router = TenantSQLiteConnectionRouter(catalog_factory, self.root)
        connection = router.connection_for_firm(101)
        unavailable["value"] = True

        with self.assertRaisesRegex(TenantConnectionError, "catalog is unavailable"):
            router.connection_for_firm(101)
        with self.assertRaises(sqlite3.ProgrammingError):
            connection.execute("SELECT 1")

    def test_unknown_firm_fails_closed_without_shared_database_fallback(self):
        with self.assertRaises(TenantConnectionError):
            self.router.connection_for_firm(303)

    def test_disabled_tenant_is_rejected_and_cached_connection_is_closed(self):
        connection = self.router.connection_for_firm(101)
        with self._catalog() as catalog:
            catalog.execute("UPDATE tenant_database_catalog SET status='disabled' WHERE firm_id=101")
            catalog.commit()
        with self.assertRaises(TenantConnectionError):
            self.router.connection_for_firm(101)
        with self.assertRaises(sqlite3.ProgrammingError):
            connection.execute("SELECT 1")

    def test_failed_connection_setup_closes_untracked_connection(self):
        original_connect = sqlite3.connect
        opened = []

        class FailingPragmaConnection(sqlite3.Connection):
            def execute(self, sql, parameters=()):
                if sql.strip().upper() == "PRAGMA FOREIGN_KEYS=ON":
                    raise sqlite3.OperationalError("foreign key pragma failed")
                return super().execute(sql, parameters)

        def connect_with_failure(database, *args, **kwargs):
            if str(database) == str(self.catalog_path):
                return original_connect(database, *args, **kwargs)
            kwargs["factory"] = FailingPragmaConnection
            connection = original_connect(database, *args, **kwargs)
            opened.append(connection)
            return connection

        router = TenantSQLiteConnectionRouter(
            lambda: original_connect(self.catalog_path), self.root
        )
        with patch("tenant_storage.sqlite3.connect", side_effect=connect_with_failure):
            with self.assertRaisesRegex(TenantConnectionError, "unavailable"):
                router.connection_for_firm(101)

        self.assertEqual(len(opened), 1)
        with self.assertRaises(sqlite3.ProgrammingError):
            opened[0].execute("SELECT 1")

    def test_each_tenant_connection_enables_foreign_keys(self):
        for firm_id in (101, 202):
            connection = self.router.connection_for_firm(firm_id)
            self.assertEqual(connection.execute("PRAGMA foreign_keys").fetchone()[0], 1)

    def test_close_current_thread_closes_and_clears_connections(self):
        connection = self.router.connection_for_firm(101)
        self.router.close_current_thread()
        with self.assertRaises(sqlite3.ProgrammingError):
            connection.execute("SELECT 1")
        self.assertEqual(self.router.connection_for_firm(101).execute("SELECT 1").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
