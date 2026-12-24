import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database_backup import DatabaseBundleError, _copy_original_objects


class BackupMetadataBoundTests(unittest.TestCase):
    def _snapshot(self, root: Path, count: int) -> Path:
        path = root / "tenant.sqlite3"
        db = sqlite3.connect(path)
        db.execute(
            "CREATE TABLE original_file_objects ("
            "object_id TEXT, firm_id INTEGER, storage_backend TEXT, sha256 TEXT, "
            "byte_size INTEGER, state TEXT, purged_at TEXT, "
            "purged_by_user_id INTEGER, purge_reason TEXT)"
        )
        db.executemany(
            "INSERT INTO original_file_objects VALUES(?,1,'local',?,1,'purged',?,7,'retention')",
            [(f"{index:032x}", "0" * 64, "2026-01-01T00:00:00Z") for index in range(count)],
        )
        db.commit()
        db.close()
        return path

    def test_backup_accepts_metadata_exactly_at_configured_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = self._snapshot(root, 2)
            payload = root / "payload"
            payload.mkdir()
            with patch("database_backup._MAX_ORIGINAL_OBJECT_METADATA_ROWS", 2):
                result = _copy_original_objects(
                    snapshot, 1, root / "absent-object-root", payload
                )
            self.assertEqual(result, set())
            self.assertFalse((payload / "objects").exists())

    def test_backup_rejects_metadata_limit_plus_one_before_object_storage_access(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = self._snapshot(root, 3)
            payload = root / "payload"
            payload.mkdir()
            with patch("database_backup._MAX_ORIGINAL_OBJECT_METADATA_ROWS", 2):
                with self.assertRaisesRegex(DatabaseBundleError, "too many original-file metadata rows"):
                    _copy_original_objects(
                        snapshot, 1, root / "absent-object-root", payload
                    )
            self.assertFalse((payload / "objects").exists())


    def _s3_snapshot(self, root: Path, count: int) -> Path:
        path = root / "s3-tenant.sqlite3"
        db = sqlite3.connect(path)
        db.execute(
            "CREATE TABLE original_file_objects ("
            "object_id TEXT, firm_id INTEGER, storage_backend TEXT, sha256 TEXT, "
            "byte_size INTEGER, state TEXT, purged_at TEXT, "
            "purged_by_user_id INTEGER, purge_reason TEXT)"
        )
        db.executemany(
            "INSERT INTO original_file_objects VALUES(?,1,'s3',?,1,'purged',?,7,'retention')",
            [
                (f"{index:032x}", "0" * 64, "2026-01-01T00:00:00Z")
                for index in range(count)
            ],
        )
        db.commit()
        db.close()
        return path

    def test_s3_backup_accepts_metadata_exactly_at_configured_limit(self):
        from database_backup import _copy_s3_original_objects

        class NeverReadStore:
            def object_presence(self, *_args, **_kwargs):
                raise AssertionError("purged metadata must not access S3")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = self._s3_snapshot(root, 2)
            payload = root / "payload"
            payload.mkdir()
            with patch("database_backup._MAX_ORIGINAL_OBJECT_METADATA_ROWS", 2):
                result = _copy_s3_original_objects(
                    snapshot, 1, NeverReadStore(), payload
                )
            self.assertEqual(result, set())
            self.assertFalse((payload / "objects").exists())

    def test_s3_backup_rejects_metadata_limit_plus_one_before_s3_access(self):
        from database_backup import _copy_s3_original_objects

        class NeverReadStore:
            def object_presence(self, *_args, **_kwargs):
                raise AssertionError("metadata overflow must stop before S3 access")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            snapshot = self._s3_snapshot(root, 3)
            payload = root / "payload"
            payload.mkdir()
            with patch("database_backup._MAX_ORIGINAL_OBJECT_METADATA_ROWS", 2):
                with self.assertRaisesRegex(
                    DatabaseBundleError, "too many original-file metadata rows"
                ):
                    _copy_s3_original_objects(
                        snapshot, 1, NeverReadStore(), payload
                    )
            self.assertFalse((payload / "objects").exists())


if __name__ == "__main__":
    unittest.main()
