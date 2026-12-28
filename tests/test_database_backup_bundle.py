import hashlib
import os
import io
import json
import sqlite3
import tempfile
import unittest
import sys
import zipfile
from pathlib import Path

from cryptography.fernet import Fernet

from database_backup import (
    DatabaseBundleError,
    create_backup_bundle,
    restore_backup_bundle,
)
from database_runtime import DatabaseRuntime


class DatabaseBackupBundleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.runtime = DatabaseRuntime(
            self.root / "source" / "control.sqlite3",
            self.root / "source" / "tenants",
            self.root / "source" / "corpus.sqlite3",
        )
        self.runtime.initialize()
        self.firm_a, _ = self.runtime.provision_firm("Backup Firm A")
        self.firm_b, _ = self.runtime.provision_firm("Backup Firm B")
        self.user_id = self.runtime.create_initial_firm_owner(
            self.firm_a, "Backup Owner", "backup-owner@example.test", "test-password-hash"
        )
        self.runtime.create_firm_membership(self.user_id, self.firm_b, "lawyer")
        context = self.runtime.resolve_context(self.user_id, self.firm_a)
        firm_db = self.runtime.firm_connection(context)
        firm_db.execute(
            "INSERT INTO cases(title,firm_id) VALUES('Snapshot Matter',?)", (self.firm_a,)
        )
        firm_db.commit()
        self.key = Fernet.generate_key()
        self.cipher = Fernet(self.key)
        self.backup_dir = self.root / "backups"
        self.backup_dir.mkdir()

    def tearDown(self):
        try:
            self.runtime.close_current_thread()
        except Exception:
            pass
        self.temp.cleanup()

    def test_inventory_rejects_cross_firm_tombstones_and_duplicate_bindings(self):
        from database_backup import _validate_original_bindings
        row = {"firm_id":self.firm_a, "object_id":"a"*32, "purged_at":"2026-01-01"}
        with self.assertRaises(DatabaseBundleError):
            _validate_original_bindings([row],self.firm_b)
        with self.assertRaises(DatabaseBundleError):
            _validate_original_bindings([row,row],self.firm_a)

    def test_retention_preserves_new_bundle_after_clock_rollback(self):
        def create():
            return create_backup_bundle(self.runtime, self.cipher, self.backup_dir,
                                        keep=1, quiesced=True)
        previous = create()
        future = previous.stat().st_mtime + 3600
        os.utime(previous, (future, future))
        if os.name == "posix":
            alias = self.backup_dir / "tenancy-alias.dbbundle.enc"
            alias.symlink_to(previous)
        latest = create()
        if os.name == "posix":
            self.assertTrue(alias.is_symlink())
        self.assertTrue(latest.is_file())
        self.assertFalse(previous.exists())

    def test_backup_publication_never_overwrites_existing_timestamp_path(self):
        import database_backup
        from unittest.mock import patch

        fixed_ns = 987654321
        existing = self.backup_dir / (
            f"tenancy-{database_backup.time.strftime('%Y%m%d-%H%M%S')}-{fixed_ns}.dbbundle.enc"
        )
        existing_bytes = b"pre-existing backup must be preserved"
        existing.write_bytes(existing_bytes)
        with patch("database_backup.time.time_ns", return_value=fixed_ns):
            with self.assertRaises(DatabaseBundleError):
                create_backup_bundle(
                    self.runtime, self.cipher, self.backup_dir, quiesced=True
                )
        self.assertEqual(existing.read_bytes(), existing_bytes)
        self.assertFalse(any(self.backup_dir.glob(".dbbundle-*.tmp")))

    def test_separate_original_budget(self):
        from unittest.mock import patch
        from database_backup import _check_entry_budget

        first = "objects/firm-1/" + "a" * 32 + ".blob"
        second = "objects/firm-1/" + "b" * 32 + ".blob"
        with patch("database_backup._MAX_ENTRIES", 1), patch("database_backup._MAX_ORIGINAL_ENTRIES", 1):
            _check_entry_budget(["manifest.json", first])
            for extra in [second, "objects/firm-1/bad.blob", first + "/", "extra.db"]:
                with self.assertRaisesRegex(DatabaseBundleError, "too many entries"):
                    _check_entry_budget(["manifest.json", first, extra])

    def test_backup_rejects_entry_count_before_hashing_or_zip_creation(self):
        from unittest.mock import patch

        with patch("database_backup._MAX_ENTRIES", 1), patch(
            "database_backup._sha256"
        ) as hash_file, patch("database_backup.zipfile.ZipFile") as zip_file:
            with self.assertRaisesRegex(DatabaseBundleError, "too many entries"):
                create_backup_bundle(
                    self.runtime, self.cipher, self.backup_dir, quiesced=True
                )

        hash_file.assert_not_called()
        zip_file.assert_not_called()

    def test_backup_rejects_expanded_payload_before_hashing_or_zip_creation(self):
        import database_backup
        from unittest.mock import patch

        with patch("database_backup._MAX_ARCHIVE_BYTES", 1), patch(
            "database_backup._sha256"
        ) as hash_file, patch("database_backup.zipfile.ZipFile") as zip_file:
            with self.assertRaisesRegex(DatabaseBundleError, "expanded size"):
                create_backup_bundle(
                    self.runtime, self.cipher, self.backup_dir, quiesced=True
                )

        hash_file.assert_not_called()
        zip_file.assert_not_called()

    def test_backup_requires_literal_quiescence_and_positive_integer_retention(self):
        for false_like in (False, None, 0, "true", "yes", 1):
            with self.subTest(quiesced=false_like):
                with self.assertRaises(DatabaseBundleError):
                    create_backup_bundle(
                        self.runtime, self.cipher, self.backup_dir,
                        quiesced=false_like,
                    )
        for invalid_keep in (True, False, 0, -1, 1.5, "2", None):
            with self.subTest(keep=invalid_keep):
                with self.assertRaises(ValueError):
                    create_backup_bundle(
                        self.runtime, self.cipher, self.backup_dir,
                        quiesced=True, keep=invalid_keep,
                    )

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_encrypted_bundle_restores_control_corpus_and_each_firm(self):
        with self.assertRaises(DatabaseBundleError):
            create_backup_bundle(self.runtime, self.cipher, self.backup_dir)

        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, keep=3, quiesced=True
        )
        self.assertTrue(bundle.is_file())
        self.assertFalse(bundle.read_bytes().startswith(b"PK"))

        target = self.root / "restored"
        restored = restore_backup_bundle(bundle, self.cipher, target)
        self.assertEqual(restored["root"], target)
        self.assertTrue(restored["control_plane"].is_file())
        self.assertTrue(restored["legal_corpus"].is_file())

        # Restore itself, before runtime initialization, must establish the
        # concurrency mode expected by the application for every database.
        restored_databases = [
            restored["control_plane"],
            restored["legal_corpus"],
            *sorted(restored["tenant_root"].glob("tenant-*.sqlite3")),
        ]
        self.assertGreaterEqual(len(restored_databases), 4)
        for database_path in restored_databases:
            connection = sqlite3.connect(database_path)
            try:
                journal_mode = connection.execute("PRAGMA journal_mode").fetchone()[0]
                self.assertEqual(str(journal_mode).lower(), "wal", database_path.name)
            finally:
                connection.close()

        restored_runtime = DatabaseRuntime(
            restored["control_plane"], restored["tenant_root"], restored["legal_corpus"]
        )
        restored_runtime.initialize()
        context_a = restored_runtime.resolve_context(self.user_id, self.firm_a)
        context_b = restored_runtime.resolve_context(self.user_id, self.firm_b)
        db_a = restored_runtime.firm_connection(context_a)
        db_b = restored_runtime.firm_connection(context_b)
        self.assertEqual(
            db_a.execute("SELECT title FROM cases").fetchone()[0], "Snapshot Matter"
        )
        self.assertEqual(db_b.execute("SELECT COUNT(*) FROM cases").fetchone()[0], 0)
        self.assertEqual(
            restored_runtime.legal_corpus_connection()
            .execute("SELECT profile FROM database_profile").fetchone()[0],
            "legal_corpus",
        )
        restored_runtime.close_current_thread()

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_original_object_inventory_rejects_dangling_and_nested_symlinks(self):
        from database_backup import _scan_original_object_root

        missing_target = self.root / "missing-object-root"
        dangling_root = self.root / "dangling-object-root"
        try:
            dangling_root.symlink_to(missing_target, target_is_directory=True)
        except (NotImplementedError, OSError) as exc:
            self.skipTest(f"symlinks unavailable: {exc}")
        with self.assertRaises(DatabaseBundleError):
            _scan_original_object_root(dangling_root)

        object_root = self.root / "object-inventory"
        object_root.mkdir()
        outside = self.root / "outside-firm-objects"
        outside.mkdir()
        (object_root / "firm-1").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(DatabaseBundleError):
            _scan_original_object_root(object_root)

    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_original_object_inventory_rejects_hardlinked_files(self):
        from database_backup import _scan_original_object_root

        object_root = self.root / "hardlink-object-root"
        namespace = object_root / "firm-1"
        namespace.mkdir(parents=True)
        source = namespace / ("c" * 32 + ".blob")
        source.write_bytes(b"hardlinked original")
        os.link(source, self.root / "hardlink-outside")

        with self.assertRaisesRegex(DatabaseBundleError, "unexpected object"):
            _scan_original_object_root(object_root)

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_original_object_inventory_rejects_root_directory_replacement(self):
        import os
        from unittest.mock import patch
        import database_backup

        object_root = self.root / "object-root-race"
        object_root.mkdir()
        (object_root / f"firm-{self.firm_a}").mkdir()
        replacement = self.root / "replacement-object-root"
        replacement.mkdir()
        (replacement / f"firm-{self.firm_b}").mkdir()
        moved = self.root / "original-object-root"
        real_open = os.open
        replaced = False

        def replace_root_before_open(path, flags, *args, **kwargs):
            nonlocal replaced
            if Path(path) == object_root and not replaced:
                replaced = True
                object_root.rename(moved)
                replacement.rename(object_root)
            return real_open(path, flags, *args, **kwargs)

        supported = set(os.supports_dir_fd)
        supported.add(replace_root_before_open)
        with (
            patch.object(database_backup.os, "open", new=replace_root_before_open),
            patch.object(database_backup.os, "supports_dir_fd", supported),
        ):
            with self.assertRaises(DatabaseBundleError):
                database_backup._scan_original_object_root(object_root)

    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_backup_object_copy_rejects_external_hardlink(self):
        from database_backup import _copy_verified_original_object

        source = self.root / "hardlinked-source.blob"
        target = self.root / "hardlinked-target.blob"
        outside = self.root / "hardlinked-outside.blob"
        payload = b"must not archive aliased object bytes"
        source.write_bytes(payload)
        os.link(source, outside)

        with self.assertRaisesRegex(DatabaseBundleError, "single-link regular non-symlink file"):
            _copy_verified_original_object(
                source, target,
                expected_size=len(payload),
                expected_sha256=hashlib.sha256(payload).hexdigest(),
            )

        self.assertFalse(target.exists())
        self.assertEqual(outside.read_bytes(), payload)

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_backup_object_copy_rejects_size_above_original_object_ceiling(self):
        from database_backup import _copy_verified_original_object

        source = self.root / "oversized-metadata-source.blob"
        target = self.root / "oversized-metadata-target.blob"
        source.write_bytes(b"small")
        with self.assertRaisesRegex(DatabaseBundleError, "integrity metadata"):
            _copy_verified_original_object(
                source, target,
                expected_size=15_000_001,
                expected_sha256=hashlib.sha256(b"small").hexdigest(),
            )
        self.assertFalse(target.exists())

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_backup_original_copy_rejects_root_directory_replacement(self):
        from unittest.mock import patch
        import database_backup

        import sqlite3
        self.db = self.root / "race.sqlite3"
        self.firm_id, self.object_id, self.payload = self.firm_a, "b"*32, b"fictional"
        db = sqlite3.connect(self.db)
        try:
            db.execute("CREATE TABLE original_file_objects(object_id,firm_id,storage_backend,sha256,byte_size,state)")
            db.execute("INSERT INTO original_file_objects VALUES (?,?,'local',?,?,'ready')",
                       (self.object_id, self.firm_id, hashlib.sha256(self.payload).hexdigest(), len(self.payload)))
            db.commit()
        finally:
            db.close()
        object_root = self.root / "copy-root-race"
        namespace = object_root / f"firm-{self.firm_id}"
        namespace.mkdir(parents=True)
        (namespace / f"{self.object_id}.blob").write_bytes(self.payload)
        replacement = self.root / "replacement-copy-root"
        replacement_namespace = replacement / f"firm-{self.firm_id}"
        replacement_namespace.mkdir(parents=True)
        (replacement_namespace / f"{self.object_id}.blob").write_bytes(self.payload)
        parked = self.root / "parked-copy-root"
        real_open = os.open
        swapped = False
        payload = self.root / "backup-payload"
        payload.mkdir()

        def swap_root_before_open(path, flags, *args, **kwargs):
            nonlocal swapped
            if Path(path) == object_root and not swapped:
                object_root.rename(parked)
                replacement.rename(object_root)
                swapped = True
            return real_open(path, flags, *args, **kwargs)

        with (
            patch.object(database_backup.os, "open", new=swap_root_before_open),
            patch.object(os, "supports_dir_fd", os.supports_dir_fd | {swap_root_before_open}),
        ):
            with self.assertRaisesRegex(DatabaseBundleError, "root changed during backup"):
                database_backup._copy_original_objects(
                    self.db, self.firm_id, object_root, payload
                )

        self.assertTrue(swapped)
        self.assertFalse((payload / "objects").exists())
        self.assertEqual(
            (parked / f"firm-{self.firm_id}" / f"{self.object_id}.blob").read_bytes(),
            self.payload,
        )

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_backup_object_copy_hashes_the_same_no_follow_descriptor(self):
        from database_backup import _copy_verified_original_object

        source = self.root / "source-object.blob"
        target = self.root / "payload-object.blob"
        content = b"verified original evidence bytes"
        source.write_bytes(content)
        _copy_verified_original_object(
            source,
            target,
            expected_size=len(content),
            expected_sha256=hashlib.sha256(content).hexdigest(),
        )
        self.assertEqual(target.read_bytes(), content)
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_backup_object_copy_stays_anchored_to_open_namespace(self):
        import os
        if os.open not in getattr(os, "supports_dir_fd", set()):
            self.skipTest("directory-descriptor relative opens are unavailable")
        from database_backup import _copy_verified_original_object

        namespace = self.root / "firm-namespace"
        outside = self.root / "outside-namespace"
        namespace.mkdir()
        outside.mkdir()
        filename = "b" * 32 + ".blob"
        approved = b"approved namespace object"
        (namespace / filename).write_bytes(approved)
        (outside / filename).write_bytes(b"outside replacement")
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
        namespace_fd = os.open(namespace, flags)
        target = self.root / "anchored-copy.blob"
        moved = self.root / "original-namespace"
        try:
            namespace.rename(moved)
            namespace.symlink_to(outside, target_is_directory=True)
            _copy_verified_original_object(
                namespace / filename,
                target,
                expected_size=len(approved),
                expected_sha256=hashlib.sha256(approved).hexdigest(),
                source_dir_fd=namespace_fd,
            )
        finally:
            os.close(namespace_fd)
        self.assertEqual(target.read_bytes(), approved)
        self.assertEqual((outside / filename).read_bytes(), b"outside replacement")

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_backup_object_copy_rejects_symlink_substitution_before_open(self):
        import os
        from unittest.mock import patch
        import database_backup

        source = self.root / "source-object.blob"
        outside = self.root / "outside-object.blob"
        target = self.root / "payload-object.blob"
        outside_bytes = b"outside file must never be copied"
        source.write_bytes(b"approved object")
        outside.write_bytes(outside_bytes)
        real_open = os.open
        replaced = False

        def replace_before_open(path, flags, *args, **kwargs):
            nonlocal replaced
            if Path(path) == source and not replaced:
                replaced = True
                source.unlink()
                source.symlink_to(outside)
            return real_open(path, flags, *args, **kwargs)

        with patch.object(database_backup.os, "open", side_effect=replace_before_open):
            with self.assertRaises(DatabaseBundleError):
                database_backup._copy_verified_original_object(
                    source,
                    target,
                    expected_size=len(b"approved object"),
                    expected_sha256=hashlib.sha256(b"approved object").hexdigest(),
                )
        self.assertFalse(target.exists())
        self.assertEqual(outside.read_bytes(), outside_bytes)

    def test_s3_backup_copy_bounds_stream_and_rejects_invalid_metadata(self):
        import io
        import sqlite3
        from database_backup import _copy_s3_original_objects

        object_id = "a" * 32
        snapshot = self.root / "s3-object-metadata.sqlite3"
        connection = sqlite3.connect(snapshot)
        connection.execute(
            "CREATE TABLE original_file_objects (object_id TEXT, firm_id INTEGER, "
            "storage_backend TEXT, sha256 TEXT, byte_size, state TEXT, purged_at TEXT)"
        )
        connection.execute(
            "INSERT INTO original_file_objects VALUES(?,?, 's3', ?, ?, 'ready', NULL)",
            (object_id, self.firm_a, hashlib.sha256(b"small").hexdigest(), 5),
        )
        connection.commit()
        connection.close()

        class FakeStore:
            def __init__(self, payload):
                self.payload = payload
                self.presence_calls = 0

            def object_presence(self, firm_id, object_id):
                self.presence_calls += 1
                return False, True

            def verify(self, *args, **kwargs):
                return True

            def open(self, *args, **kwargs):
                return io.BytesIO(self.payload)

        store = FakeStore(b"this stream is larger than five bytes")
        payload = self.root / "s3-backup-payload"
        payload.mkdir()
        with self.assertRaises(DatabaseBundleError):
            _copy_s3_original_objects(snapshot, self.firm_a, store, payload)
        self.assertFalse((payload / f"objects/firm-{self.firm_a}/{object_id}.blob").exists())

        connection = sqlite3.connect(snapshot)
        connection.execute("UPDATE original_file_objects SET byte_size='invalid'")
        connection.commit()
        connection.close()
        store = FakeStore(b"small")
        with self.assertRaises(DatabaseBundleError):
            _copy_s3_original_objects(snapshot, self.firm_a, store, payload)
        self.assertEqual(store.presence_calls, 0)

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_backup_rejects_purge_tombstones_without_actor_or_reason_for_local_and_s3(self):
        import sqlite3
        from database_backup import _copy_original_objects, _copy_s3_original_objects

        object_id = "c" * 32
        digest = hashlib.sha256(b"already purged").hexdigest()

        class NeverReadStore:
            def object_presence(self, *_args, **_kwargs):
                raise AssertionError("purged tombstone must not trigger object-store reads")

        for backend in ("local", "s3"):
            snapshot = self.root / f"{backend}-invalid-purge-tombstone.sqlite3"
            connection = sqlite3.connect(snapshot)
            connection.execute(
                "CREATE TABLE original_file_objects (object_id TEXT, firm_id INTEGER, "
                "storage_backend TEXT, sha256 TEXT, byte_size INTEGER, state TEXT, "
                "purged_at TEXT, purged_by_user_id INTEGER, purge_reason TEXT)"
            )
            connection.execute(
                "INSERT INTO original_file_objects VALUES(?,?,?,?,?,'ready',?,NULL,'   ')",
                (object_id, self.firm_a, backend, digest, len(b"already purged"), "2026-11-26 09:00:00"),
            )
            connection.commit()
            connection.close()

            payload = self.root / f"{backend}-invalid-purge-payload"
            payload.mkdir()
            with self.assertRaises(DatabaseBundleError):
                if backend == "local":
                    _copy_original_objects(
                        snapshot, self.firm_a, self.root / "absent-object-root", payload
                    )
                else:
                    _copy_s3_original_objects(
                        snapshot, self.firm_a, NeverReadStore(), payload
                    )

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_original_objects_restore_with_tenant_metadata_and_verified_bytes(self):
        import hashlib
        import app
        from original_file_storage import LocalPrivateObjectStore

        context = self.runtime.resolve_context(self.user_id, self.firm_a)
        firm_db = self.runtime.firm_connection(context)
        case_id = firm_db.execute(
            "SELECT id FROM cases WHERE title='Snapshot Matter'"
        ).fetchone()[0]
        original = b"synthetic confidential original evidence bytes"
        _, document_id = app.save_doc(
            firm_db,
            {"id": self.user_id, "firm_id": self.firm_a, "name": "Backup Owner"},
            case_id,
            "original-evidence.txt",
            "Extracted evidence text retained separately from original bytes.",
            content_hash=hashlib.sha256(original).hexdigest(),
            content_type="text/plain",
            byte_size=len(original),
        )

        object_root = self.root / "source" / "objects"
        store = LocalPrivateObjectStore(object_root)
        staged = store.stage(self.firm_a, original)
        store.finalize(self.firm_a, staged.object_id)
        firm_db.execute(
            "INSERT INTO original_file_objects(object_id,document_id,firm_id,storage_backend,sha256,byte_size,content_type,state) "
            "VALUES(?,?,?,'local',?,?,?,'ready')",
            (staged.object_id, document_id, self.firm_a, staged.sha256, staged.byte_size, "text/plain"),
        )
        firm_db.commit()

        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, quiesced=True
        )
        restored = restore_backup_bundle(bundle, self.cipher, self.root / "restored-with-objects")
        restored_object = (
            restored["object_storage"] / f"firm-{self.firm_a}" / f"{staged.object_id}.blob"
        )
        self.assertTrue(restored_object.is_file())
        self.assertEqual(restored_object.read_bytes(), original)

        from tools.run_database_recovery_drill import run_recovery_drill
        drill = run_recovery_drill(bundle, self.cipher, self.root)
        self.assertTrue(drill["verified"], drill["findings"])
        self.assertEqual(drill["object_file_count"], 1)
        self.assertEqual(drill["active_firm_routing_checks"], 2)

        restored_runtime = DatabaseRuntime(
            restored["control_plane"], restored["tenant_root"], restored["legal_corpus"]
        )
        restored_runtime.initialize()
        restored_context = restored_runtime.resolve_context(self.user_id, self.firm_a)
        restored_db = restored_runtime.firm_connection(restored_context)
        metadata = restored_db.execute(
            "SELECT state,sha256,byte_size FROM original_file_objects WHERE object_id=?",
            (staged.object_id,),
        ).fetchone()
        self.assertEqual(metadata["state"], "ready")
        self.assertEqual(metadata["sha256"], hashlib.sha256(original).hexdigest())
        self.assertEqual(metadata["byte_size"], len(original))
        restored_runtime.close_current_thread()

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_backup_fails_closed_on_cross_firm_original_object_metadata(self):
        import app
        from original_file_storage import LocalPrivateObjectStore

        context = self.runtime.resolve_context(self.user_id, self.firm_a)
        firm_db = self.runtime.firm_connection(context)
        case_id = firm_db.execute(
            "SELECT id FROM cases WHERE title='Snapshot Matter'"
        ).fetchone()[0]
        original = b"object bytes must not be attributed to another firm"
        _, document_id = app.save_doc(
            firm_db,
            {"id": self.user_id, "firm_id": self.firm_a, "name": "Backup Owner"},
            case_id,
            "cross-firm-metadata.txt",
            "Synthetic extraction text.",
            content_hash=hashlib.sha256(original).hexdigest(),
            content_type="text/plain",
            byte_size=len(original),
        )
        store = LocalPrivateObjectStore(self.root / "source" / "objects")
        staged = store.stage(self.firm_a, original)
        store.finalize(self.firm_a, staged.object_id)
        # Simulate corrupted metadata after bypassing the database-level tenant guard.
        firm_db.execute("DROP TRIGGER original_file_objects_tenant_insert")
        firm_db.execute(
            "INSERT INTO original_file_objects(object_id,document_id,firm_id,storage_backend,"
            "sha256,byte_size,content_type,state) VALUES(?,?,?,'local',?,?,?,'ready')",
            (
                staged.object_id, document_id, self.firm_b, staged.sha256,
                staged.byte_size, "text/plain",
            ),
        )
        firm_db.commit()

        with self.assertRaisesRegex(DatabaseBundleError, "metadata is invalid"):
            create_backup_bundle(
                self.runtime, self.cipher, self.backup_dir, quiesced=True
            )
        self.assertEqual(list(self.backup_dir.glob("*.enc")), [])

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_recovery_drill_restores_and_exercises_active_firm_routing(self):
        from tools.run_database_recovery_drill import run_recovery_drill

        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, quiesced=True
        )
        report = run_recovery_drill(bundle, self.cipher, self.root)

        self.assertTrue(report["verified"], report["findings"])
        self.assertGreaterEqual(report["database_count"], 4)
        self.assertEqual(report["active_firm_routing_checks"], 2)
        self.assertFalse(report["plaintext_retained"])

    @unittest.skipUnless(sys.platform == "darwin", "requires native Darwin renameatx_np")
    def test_macos_restore_publication_is_exclusive(self):
        from database_backup import _publish_restore_directory_no_replace

        staged = self.root / "darwin-stage"
        staged.mkdir()
        (staged / "marker").write_text("restored", encoding="utf-8")
        destination = self.root / "darwin-target"
        destination.mkdir()
        (destination / "marker").write_text("existing", encoding="utf-8")
        with self.assertRaisesRegex(DatabaseBundleError, "appeared during publication"):
            _publish_restore_directory_no_replace(staged, destination, self.root)
        self.assertEqual((destination / "marker").read_text(encoding="utf-8"), "existing")
        self.assertTrue(staged.is_dir())
        (destination / "marker").unlink()
        destination.rmdir()
        _publish_restore_directory_no_replace(staged, destination, self.root)
        self.assertFalse(staged.exists())
        self.assertEqual((destination / "marker").read_text(encoding="utf-8"), "restored")

    @unittest.skipUnless(os.name == "posix", "requires POSIX directory descriptors")
    def test_darwin_restore_publication_fails_closed_without_primitive(self):
        from database_backup import _publish_restore_directory_no_replace
        from unittest.mock import patch

        staged = self.root / "darwin-missing-stage"
        staged.mkdir()
        destination = self.root / "darwin-missing-target"
        with patch("database_backup.sys.platform", "darwin"), patch("ctypes.CDLL", return_value=object()):
            with self.assertRaisesRegex(DatabaseBundleError, "requires renameatx_np support"):
                _publish_restore_directory_no_replace(staged, destination, self.root)
        self.assertTrue(staged.is_dir())
        self.assertFalse(destination.exists())

    @unittest.skipUnless(sys.platform == "darwin", "requires native Darwin restore")
    def test_macos_encrypted_bundle_restore(self):
        bundle = create_backup_bundle(self.runtime, self.cipher, self.backup_dir, quiesced=True)
        destination = self.root / "darwin-bundle-restore"
        restore_backup_bundle(bundle, self.cipher, destination)
        self.assertTrue(destination.is_dir())

    def test_restore_publication_preserves_target_created_after_preflight(self):
        import ctypes
        import database_backup
        from unittest.mock import patch

        staged = self.root / "staged-restore"
        staged.mkdir()
        (staged / "control_plane.sqlite3").write_text("staged", encoding="utf-8")
        destination = self.root / "raced-restore"
        marker = destination / "operator-data.txt"

        class FakeRenameAt2:
            argtypes = None
            restype = None

            def __call__(self, old_dir_fd, old_path, new_dir_fd, new_path, flags):
                destination.mkdir()
                marker.write_text("preserve", encoding="utf-8")
                ctypes.set_errno(17)  # EEXIST from RENAME_NOREPLACE
                return -1

        fake_libc = type("FakeLibC", (), {"renameat2": FakeRenameAt2()})()
        with patch("database_backup.sys.platform", "linux"), patch("ctypes.CDLL", return_value=fake_libc):
            with self.assertRaisesRegex(
                DatabaseBundleError, "appeared during publication"
            ):
                database_backup._publish_restore_directory_no_replace(staged, destination, self.root)

        self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")
        self.assertTrue((staged / "control_plane.sqlite3").is_file())

    def test_restore_publication_fails_closed_without_renameat2(self):
        import database_backup
        from unittest.mock import patch

        staged = self.root / "staged-no-renameat2"
        staged.mkdir()
        (staged / "control_plane.sqlite3").write_text("staged", encoding="utf-8")
        destination = self.root / "restore-no-renameat2"
        fake_libc = type("FakeLibCWithoutRenameAt2", (), {})()

        with patch("database_backup.sys.platform", "linux"), patch("ctypes.CDLL", return_value=fake_libc):
            with self.assertRaisesRegex(DatabaseBundleError, "requires renameat2 support"):
                database_backup._publish_restore_directory_no_replace(
                    staged, destination, self.root
                )

        self.assertFalse(destination.exists())
        self.assertEqual(
            (staged / "control_plane.sqlite3").read_text(encoding="utf-8"), "staged"
        )

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_publication_rejects_parent_directory_symlink_swap(self):
        import os
        import database_backup
        from unittest.mock import patch

        parent = self.root / "restore-parent"
        parent.mkdir()
        outside = self.root / "outside-parent"
        outside.mkdir()
        (outside / "keep.txt").write_text("outside-preserved", encoding="utf-8")
        staged = parent / ".dbbundle-restore-stage" / "restored"
        staged.mkdir(parents=True)
        (staged / "control_plane.sqlite3").write_text("staged", encoding="utf-8")
        destination = parent / "new-restore"
        moved_parent = self.root / "moved-restore-parent"
        real_open = os.open
        replaced = False

        def swap_parent_before_open(path, flags, *args, **kwargs):
            nonlocal replaced
            if Path(path) == parent and not replaced:
                replaced = True
                parent.rename(moved_parent)
                parent.symlink_to(outside, target_is_directory=True)
            return real_open(path, flags, *args, **kwargs)

        with patch.object(database_backup.os, "open", side_effect=swap_parent_before_open):
            with self.assertRaisesRegex(
                DatabaseBundleError, "Could not atomically publish restored databases"
            ):
                database_backup._publish_restore_directory_no_replace(
                    staged, destination, parent
                )

        self.assertTrue(replaced)
        self.assertTrue(parent.is_symlink())
        self.assertEqual((outside / "keep.txt").read_text(encoding="utf-8"), "outside-preserved")
        self.assertTrue((moved_parent / ".dbbundle-restore-stage" / "restored" / "control_plane.sqlite3").is_file())
        self.assertFalse((outside / "new-restore").exists())

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_refuses_existing_target_and_wrong_encryption_key(self):
        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, quiesced=True
        )
        existing = self.root / "existing"
        existing.mkdir()
        marker = existing / "keep.txt"
        marker.write_text("preserve", encoding="utf-8")
        with self.assertRaises(DatabaseBundleError):
            restore_backup_bundle(bundle, self.cipher, existing)
        self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")
        with self.assertRaises(DatabaseBundleError):
            restore_backup_bundle(bundle, Fernet(Fernet.generate_key()), self.root / "wrong-key")

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_rejects_symlinked_backup_input(self):
        bundle = self.backup_dir / "linked-backup.enc"
        target = self.backup_dir / "target.enc"
        target.write_bytes(self.cipher.encrypt(b"not a real bundle"))
        bundle.symlink_to(target)
        with self.assertRaisesRegex(DatabaseBundleError, "must not be a symlink"):
            restore_backup_bundle(bundle, self.cipher, self.root / "linked-restore")
        self.assertFalse((self.root / "linked-restore").exists())

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_rejects_fifo_backup_input_without_blocking(self):
        import os

        if not hasattr(os, "mkfifo") or os.name != "posix":
            self.skipTest("FIFO behavior is POSIX-specific")
        fifo = self.backup_dir / "waiting-backup.enc"
        os.mkfifo(fifo)
        with self.assertRaisesRegex(DatabaseBundleError, "must be a regular file"):
            restore_backup_bundle(fifo, self.cipher, self.root / "fifo-restore")
        self.assertFalse((self.root / "fifo-restore").exists())

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_rejects_oversized_encrypted_input_before_reading(self):
        from unittest.mock import patch
        import database_backup

        bundle = self.backup_dir / "oversized-backup.enc"
        bundle.write_bytes(b"x" * 17)
        with patch.object(database_backup, "_MAX_ENCRYPTED_BUNDLE_BYTES", 16):
            with self.assertRaisesRegex(DatabaseBundleError, "size limit"):
                restore_backup_bundle(bundle, self.cipher, self.root / "oversized-restore")
        self.assertFalse((self.root / "oversized-restore").exists())

    def test_archive_member_preflight_rejects_unsupported_and_encrypted_members(self):
        from database_backup import _safe_archive_members

        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w", compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("manifest.json", b"{}")

        with zipfile.ZipFile(io.BytesIO(payload.getvalue()), "r") as archive:
            archive.infolist()[0].compress_type = 99
            with self.assertRaisesRegex(DatabaseBundleError, "unsupported compression"):
                _safe_archive_members(archive)

        with zipfile.ZipFile(io.BytesIO(payload.getvalue()), "r") as archive:
            archive.infolist()[0].flag_bits |= 0x1
            with self.assertRaisesRegex(DatabaseBundleError, "encrypted ZIP members"):
                _safe_archive_members(archive)

    def test_archive_member_preflight_rejects_noncanonical_and_special_paths(self):
        from database_backup import _safe_archive_members

        for unsafe_name in (
            "objects//item.blob",
            "objects/./item.blob",
            "C:/outside.txt",
            "objects/item.blob:alternate",
            "objects/CON.txt",
            "objects/item.blob.",
            "objects/item.blob ",
        ):
            with self.subTest(name=unsafe_name):
                payload = io.BytesIO()
                with zipfile.ZipFile(payload, "w") as archive:
                    archive.writestr(unsafe_name, b"untrusted")
                with zipfile.ZipFile(io.BytesIO(payload.getvalue()), "r") as archive:
                    with self.assertRaisesRegex(DatabaseBundleError, "unsafe or non-canonical"):
                        _safe_archive_members(archive)

        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as archive:
            special = zipfile.ZipInfo("fifo-entry")
            special.external_attr = (0o010600 << 16)
            archive.writestr(special, b"not a regular file")
        with zipfile.ZipFile(io.BytesIO(payload.getvalue()), "r") as archive:
            with self.assertRaisesRegex(DatabaseBundleError, "special filesystem entries"):
                _safe_archive_members(archive)

    def test_archive_preflight_rejects_file_directory_name_collisions(self):
        from database_backup import _safe_archive_members

        invalid_cases = (
            (("folder", b"file"), ("folder/", b"directory")),
            (("folder", b"file"), ("folder/item.sqlite3", b"nested")),
            (("folder/item.sqlite3", b"nested"), ("folder", b"file")),
            (("Folder", b"file"), ("folder/item.sqlite3", b"nested")),
            (("folder/item.sqlite3", b"nested"), ("Folder", b"file")),
            (("Folder", b"first"), ("folder", b"second")),
            (("évidence.txt", b"first"), ("e\u0301vidence.txt", b"second")),
        )
        for members in invalid_cases:
            with self.subTest(invalid_members=tuple(name for name, _ in members)):
                payload = io.BytesIO()
                with zipfile.ZipFile(payload, "w") as archive:
                    for name, data in members:
                        archive.writestr(name, data)
                with zipfile.ZipFile(io.BytesIO(payload.getvalue()), "r") as archive:
                    with self.assertRaisesRegex(
                        DatabaseBundleError, "conflicting file and directory paths|duplicate paths|filesystem-alias paths"
                    ):
                        _safe_archive_members(archive)

        # An explicit directory entry is a valid parent for a regular file.
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as archive:
            archive.writestr("folder/", b"")
            archive.writestr("folder/item.sqlite3", b"nested")
        with zipfile.ZipFile(io.BytesIO(payload.getvalue()), "r") as archive:
            self.assertEqual(
                _safe_archive_members(archive),
                {"folder", "folder/item.sqlite3"},
            )

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_rejects_traversal_symlink_and_duplicate_zip_members(self):
        import warnings

        cases = (
            ("traversal", (("../escape.txt", b"outside"),)),
            ("symlink", (("linked.txt", b"target"),)),
            ("duplicate", (("duplicate.txt", b"first"), ("duplicate.txt", b"second"))),
        )
        for label, extra_members in cases:
            with self.subTest(archive_case=label):
                payload = io.BytesIO()
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    with zipfile.ZipFile(payload, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                        archive.writestr("manifest.json", b"{}")
                        for name, data in extra_members:
                            info = zipfile.ZipInfo(name)
                            if label == "symlink":
                                info.external_attr = (0o120777 << 16)
                            archive.writestr(info, data)
                bundle = self.backup_dir / f"unsafe-{label}.enc"
                bundle.write_bytes(self.cipher.encrypt(payload.getvalue()))
                target = self.root / f"unsafe-restore-{label}"
                with self.assertRaises(DatabaseBundleError):
                    restore_backup_bundle(bundle, self.cipher, target)
                self.assertFalse(target.exists())
        self.assertFalse((self.root / "escape.txt").exists())

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_rejects_checksum_tampering_even_with_valid_encryption(self):
        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, quiesced=True
        )
        plaintext = self.cipher.decrypt(bundle.read_bytes())
        with zipfile.ZipFile(io.BytesIO(plaintext), "r") as archive:
            members = {name: archive.read(name) for name in archive.namelist()}
        tenant_path = next(name for name in members if name.startswith("tenants/"))
        members[tenant_path] += b"tampered"
        changed = io.BytesIO()
        with zipfile.ZipFile(changed, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, data in members.items():
                archive.writestr(name, data)
        tampered_bundle = self.backup_dir / "tampered.dbbundle.enc"
        tampered_bundle.write_bytes(self.cipher.encrypt(changed.getvalue()))
        with self.assertRaises(DatabaseBundleError):
            restore_backup_bundle(
                tampered_bundle, self.cipher, self.root / "tampered-restore"
            )

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_rejects_malformed_tenant_manifest_records(self):
        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, quiesced=True
        )
        plaintext = self.cipher.decrypt(bundle.read_bytes())
        with zipfile.ZipFile(io.BytesIO(plaintext), "r") as archive:
            members = {name: archive.read(name) for name in archive.namelist()}
        manifest = json.loads(members["manifest.json"])
        self.assertTrue(manifest["tenants"])
        manifest["tenants"][0] = "not-a-tenant-record"
        members["manifest.json"] = json.dumps(
            manifest, ensure_ascii=False, sort_keys=True
        ).encode("utf-8")
        changed = io.BytesIO()
        with zipfile.ZipFile(changed, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, data in members.items():
                archive.writestr(name, data)
        malformed_bundle = self.backup_dir / "malformed-tenant-record.dbbundle.enc"
        malformed_bundle.write_bytes(self.cipher.encrypt(changed.getvalue()))
        with self.assertRaises(DatabaseBundleError):
            restore_backup_bundle(
                malformed_bundle, self.cipher, self.root / "malformed-tenant-restore"
            )

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_rejects_manifest_firm_status_drift(self):
        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, quiesced=True
        )
        plaintext = self.cipher.decrypt(bundle.read_bytes())
        with zipfile.ZipFile(io.BytesIO(plaintext), "r") as archive:
            members = {name: archive.read(name) for name in archive.namelist()}
        manifest = json.loads(members["manifest.json"])
        manifest["tenants"][0]["firm_status"] = "suspended"
        members["manifest.json"] = json.dumps(
            manifest, ensure_ascii=False, sort_keys=True
        ).encode("utf-8")
        changed = io.BytesIO()
        with zipfile.ZipFile(changed, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, data in members.items():
                archive.writestr(name, data)
        drifted_bundle = self.backup_dir / "firm-status-drift.dbbundle.enc"
        drifted_bundle.write_bytes(self.cipher.encrypt(changed.getvalue()))
        with self.assertRaises(DatabaseBundleError):
            restore_backup_bundle(
                drifted_bundle, self.cipher, self.root / "firm-status-drift-restore"
            )

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_rejects_duplicate_manifest_json_keys(self):
        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, quiesced=True
        )
        plaintext = self.cipher.decrypt(bundle.read_bytes())
        with zipfile.ZipFile(io.BytesIO(plaintext), "r") as archive:
            members = {name: archive.read(name) for name in archive.namelist()}
        manifest = members["manifest.json"]
        self.assertIn(b'"format_version": 2', manifest)
        members["manifest.json"] = manifest.replace(
            b'"format_version": 2',
            b'"format_version": 2, "format_version": 2',
            1,
        )
        changed = io.BytesIO()
        with zipfile.ZipFile(changed, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, data in members.items():
                archive.writestr(name, data)
        ambiguous_bundle = self.backup_dir / "duplicate-manifest-key.dbbundle.enc"
        ambiguous_bundle.write_bytes(self.cipher.encrypt(changed.getvalue()))
        with self.assertRaises(DatabaseBundleError):
            restore_backup_bundle(
                ambiguous_bundle, self.cipher, self.root / "duplicate-manifest-restore"
            )

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_real_bundle_roundtrips_through_versioned_s3_archive_before_isolated_restore(self):
        import hashlib
        from database_backup import verify_backup_bundle
        from database_backup_archive import (
            upload_encrypted_bundle,
            download_encrypted_bundle_version,
        )

        class FakeS3:
            def __init__(self):
                self.items = {}
                self.version = "integration-version-001"

            def get_bucket_versioning(self, **kwargs):
                return {"Status": "Enabled"}

            def put_object(self, **kwargs):
                data = kwargs["Body"].read()
                self.items[(kwargs["Bucket"], kwargs["Key"], self.version)] = {
                    "data": data,
                    "metadata": kwargs["Metadata"],
                    "encryption": kwargs["ServerSideEncryption"],
                    "kms": kwargs["SSEKMSKeyId"],
                }
                return {"VersionId": self.version}

            def head_object(self, **kwargs):
                item = self.items[(kwargs["Bucket"], kwargs["Key"], kwargs["VersionId"])]
                return {
                    "VersionId": kwargs["VersionId"],
                    "ServerSideEncryption": item["encryption"],
                    "SSEKMSKeyId": item["kms"],
                    "ContentLength": len(item["data"]),
                    "Metadata": item["metadata"],
                }

            def get_object(self, **kwargs):
                import io
                item = self.items[(kwargs["Bucket"], kwargs["Key"], kwargs["VersionId"])]
                return {"VersionId": kwargs["VersionId"], "Body": io.BytesIO(item["data"])}

        class FakeKMS:
            def describe_key(self, **kwargs):
                return {"KeyMetadata": {
                    "Arn": "arn:aws:kms:eu-west-1:123456789012:key/integration-archive-key",
                    "KeyState": "Enabled",
                    "KeyUsage": "ENCRYPT_DECRYPT",
                    "KeySpec": "SYMMETRIC_DEFAULT",
                    "KeyManager": "CUSTOMER",
                }}

        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, quiesced=True
        )
        s3 = FakeS3()
        kms = FakeKMS()
        config = {
            "bucket": "isolated-recovery-archive",
            "kms_key_id": "alias/integration-archive-key",
        }
        locator = upload_encrypted_bundle(
            s3, kms, bundle,
            expected_sha256=hashlib.sha256(bundle.read_bytes()).hexdigest(),
            **config,
        )
        self.assertEqual(locator["version_id"], s3.version)
        self.assertEqual(locator["sha256"], hashlib.sha256(bundle.read_bytes()).hexdigest())

        downloaded = download_encrypted_bundle_version(
            s3, kms, locator, self.root / "archive-roundtrip.enc", **config
        )
        self.assertEqual(downloaded.read_bytes(), bundle.read_bytes())
        report = verify_backup_bundle(downloaded, self.cipher)
        self.assertTrue(report["verified"])
        self.assertEqual(report["sha256"], hashlib.sha256(downloaded.read_bytes()).hexdigest())
        self.assertEqual(report["tenant_database_count"], 2)

        restored = restore_backup_bundle(
            downloaded, self.cipher, self.root / "archive-isolated-restore"
        )
        self.assertTrue(restored["control_plane"].is_file())
        restored_runtime = DatabaseRuntime(
            restored["control_plane"], restored["tenant_root"], restored["legal_corpus"]
        )
        try:
            restored_runtime.initialize()
            context = restored_runtime.resolve_context(self.user_id, self.firm_a)
            database = restored_runtime.firm_connection(context)
            self.assertEqual(
                database.execute("SELECT title FROM cases").fetchone()[0],
                "Snapshot Matter",
            )
            self.assertEqual(
                restored_runtime.legal_corpus_connection()
                .execute("SELECT profile FROM database_profile").fetchone()[0],
                "legal_corpus",
            )
        finally:
            restored_runtime.close_current_thread()

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_verify_bundle_validates_all_profiles_without_retaining_plaintext(self):
        from database_backup import verify_backup_bundle
        bundle = create_backup_bundle(self.runtime, self.cipher, self.backup_dir, quiesced=True)
        result = verify_backup_bundle(bundle, self.cipher)
        self.assertTrue(result["verified"])
        self.assertEqual(result["format_version"], 2)
        self.assertEqual(result["tenant_database_count"], 2)
        self.assertEqual(result["original_object_count"], 0)
        self.assertTrue(result["original_objects_verified"])
        self.assertFalse(result["plaintext_retained"])
        self.assertIn("not guaranteed secure erasure", result["warning"])

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_verify_bundle_rejects_wrong_key_without_persistent_restore(self):
        from database_backup import verify_backup_bundle
        bundle = create_backup_bundle(self.runtime, self.cipher, self.backup_dir, quiesced=True)
        before = {p.name for p in self.root.iterdir()}
        with self.assertRaises(DatabaseBundleError):
            verify_backup_bundle(bundle, Fernet(Fernet.generate_key()))
        self.assertEqual({p.name for p in self.root.iterdir()}, before)

    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_rejects_filesystem_root_as_target_parent(self):
        target = Path("/") / ("legal-copilot-restore-" + self.root.name)
        self.assertFalse(target.exists())
        with self.assertRaisesRegex(DatabaseBundleError, "directly under a filesystem root"):
            restore_backup_bundle(
                self.root / "does-not-need-to-exist.enc", self.cipher, target
            )
        self.assertFalse(target.exists())

    def test_backup_rejects_tenant_root_as_output_directory(self):
        with self.assertRaises(DatabaseBundleError):
            create_backup_bundle(
                self.runtime, self.cipher, self.runtime.paths.tenant_root, quiesced=True
            )


    def test_backup_rejects_symlink_aliased_protected_output_before_creation(self):
        alias = self.root / "tenant-root-alias"
        target = self.runtime.paths.tenant_root / "new-backup-output"
        try:
            alias.symlink_to(self.runtime.paths.tenant_root, target_is_directory=True)
        except (NotImplementedError, OSError) as exc:
            self.skipTest(f"symlinks unavailable: {exc}")
        requested = alias / "new-backup-output"
        with self.assertRaises(DatabaseBundleError):
            create_backup_bundle(
                self.runtime, self.cipher, requested, quiesced=True
            )
        self.assertFalse(target.exists())

    def test_backup_rejects_unreferenced_tenant_database_files(self):
        rogue = self.runtime.paths.tenant_root / "tenant-999-0123456789abcdef0123456789abcdef.sqlite3"
        rogue.write_bytes(b"unreferenced tenant data")

        with self.assertRaisesRegex(DatabaseBundleError, "unreferenced database files"):
            create_backup_bundle(
                self.runtime, self.cipher, self.backup_dir, quiesced=True
            )

        self.assertEqual(list(self.backup_dir.glob("tenancy-*.dbbundle.enc")), [])


    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    def test_backup_readonly_rejects_database_hard_link_alias(self):
        from database_backup import _readonly

        source = self.runtime.paths.control_plane
        alias = self.root / "control-plane-alias.sqlite3"
        os.link(source, alias)
        with self.assertRaisesRegex(DatabaseBundleError, "single-link regular file"):
            _readonly(source)

    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    def test_backup_tenant_catalog_path_rejects_hard_link_alias(self):
        from database_backup import _safe_tenant_path

        control = self.runtime.control_connection()
        row = control.execute(
            "SELECT database_file FROM tenant_database_catalog WHERE firm_id=?",
            (self.firm_a,),
        ).fetchone()
        tenant_path = self.runtime.paths.tenant_root / row["database_file"]
        alias = self.root / "tenant-database-alias.sqlite3"
        os.link(tenant_path, alias)
        with self.assertRaisesRegex(DatabaseBundleError, "single-link regular file"):
            _safe_tenant_path(self.runtime.paths.tenant_root, self.firm_a, row["database_file"])

    def test_backup_rejects_cataloged_tenant_database_replaced_by_symlink(self):
        control = self.runtime.control_connection()
        row = control.execute(
            "SELECT database_file FROM tenant_database_catalog WHERE firm_id=?",
            (self.firm_a,),
        ).fetchone()
        self.assertIsNotNone(row)
        firm_a_path = self.runtime.paths.tenant_root / row["database_file"]
        firm_b_path = next(
            path for path in self.runtime.paths.tenant_root.glob("tenant-*.sqlite3")
            if path != firm_a_path
        )

        self.runtime.close_current_thread()
        firm_a_path.unlink()
        try:
            firm_a_path.symlink_to(firm_b_path)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlink creation is unavailable: {exc}")

        # The catalog's current fail-closed guard reports unsafe database
        # leaves using the shared single-link regular-file error. The security
        # contract here is rejection of the symlink, not a specific message.
        with self.assertRaises(DatabaseBundleError):
            create_backup_bundle(
                self.runtime, self.cipher, self.backup_dir, quiesced=True
            )

        self.assertEqual(list(self.backup_dir.glob("tenancy-*.dbbundle.enc")), [])


    @unittest.skipUnless(sys.platform.startswith("linux") or sys.platform == "darwin", "requires Linux or macOS")
    def test_restore_preserves_disabled_firm_and_suspended_membership(self):
        from tenant_context import FirmContextError

        control = self.runtime.control_connection()
        control.execute(
            "UPDATE firm_memberships SET status='suspended' "
            "WHERE user_id=? AND firm_id=?",
            (self.user_id, self.firm_b),
        )
        control.commit()
        self.assertTrue(self.runtime.disable_firm(self.firm_b))

        # Also retain an independently suspended membership in an otherwise
        # active firm, so denial is not explained only by the disabled tenant.
        suspended_user_id = self.runtime.create_global_identity(
            "Suspended Member", "suspended-member@example.test", "test-password-hash"
        )
        self.runtime.create_firm_membership(suspended_user_id, self.firm_a, "lawyer")
        control.execute(
            "UPDATE firm_memberships SET status='suspended' "
            "WHERE user_id=? AND firm_id=?",
            (suspended_user_id, self.firm_a),
        )
        control.commit()

        bundle = create_backup_bundle(
            self.runtime, self.cipher, self.backup_dir, quiesced=True
        )
        target = self.root / "lifecycle-restore"
        restored = restore_backup_bundle(bundle, self.cipher, target)
        restored_runtime = DatabaseRuntime(
            restored["control_plane"], restored["tenant_root"], restored["legal_corpus"]
        )
        try:
            restored_runtime.initialize()
            restored_control = restored_runtime.control_connection()
            firm = restored_control.execute(
                "SELECT status FROM firms WHERE id=?", (self.firm_b,)
            ).fetchone()
            catalog = restored_control.execute(
                "SELECT status,database_file FROM tenant_database_catalog WHERE firm_id=?",
                (self.firm_b,),
            ).fetchone()
            membership = restored_control.execute(
                "SELECT status FROM firm_memberships WHERE user_id=? AND firm_id=?",
                (self.user_id, self.firm_b),
            ).fetchone()

            self.assertEqual(firm["status"], "disabled")
            self.assertEqual(catalog["status"], "disabled")
            self.assertEqual(membership["status"], "suspended")
            self.assertTrue((restored["tenant_root"] / catalog["database_file"]).is_file())

            # Recovery must preserve denial state, not reactivate a tenant or membership.
            with self.assertRaises(FirmContextError):
                restored_runtime.resolve_context(self.user_id, self.firm_b)
            with self.assertRaises(FirmContextError):
                restored_runtime.resolve_context(suspended_user_id, self.firm_a)

            restored_suspension = restored_control.execute(
                "SELECT status FROM firm_memberships WHERE user_id=? AND firm_id=?",
                (suspended_user_id, self.firm_a),
            ).fetchone()
            self.assertEqual(restored_suspension["status"], "suspended")

            context_a = restored_runtime.resolve_context(self.user_id, self.firm_a)
            db_a = restored_runtime.firm_connection(context_a)
            self.assertEqual(
                db_a.execute("SELECT title FROM cases").fetchone()[0], "Snapshot Matter"
            )
        finally:
            restored_runtime.close_current_thread()


if __name__ == "__main__":
    unittest.main()
