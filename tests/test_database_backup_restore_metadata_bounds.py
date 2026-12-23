import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database_backup import DatabaseBundleError, _validate_original_object_inventory


class RestoreMetadataBoundTests(unittest.TestCase):
    def _tenant_snapshot(self, root: Path, name: str, firm_id: int, count: int) -> str:
        relative = f"tenants/{name}.sqlite3"
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute(
            "CREATE TABLE original_file_objects ("
            "object_id TEXT, firm_id INTEGER, sha256 TEXT, byte_size INTEGER, "
            "state TEXT, purged_at TEXT, purged_by_user_id INTEGER, purge_reason TEXT)"
        )
        db.executemany(
            "INSERT INTO original_file_objects VALUES(?,?,?,1,'purged',?,7,'retention')",
            [
                (f"{index:032x}", firm_id, "0" * 64, "2026-01-01T00:00:00Z")
                for index in range(count)
            ],
        )
        db.commit()
        db.close()
        return relative

    def test_restore_accepts_metadata_exactly_at_configured_aggregate_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            relative = self._tenant_snapshot(root, "tenant-1", 1, 2)
            with patch("database_backup._MAX_ORIGINAL_OBJECT_METADATA_ROWS", 2):
                result = _validate_original_object_inventory(
                    root, {}, [{"firm_id": 1, "archive_path": relative}]
                )
            self.assertEqual(result, set())

    def test_restore_rejects_per_tenant_metadata_limit_plus_one(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            relative = self._tenant_snapshot(root, "tenant-1", 1, 3)
            with patch("database_backup._MAX_ORIGINAL_OBJECT_METADATA_ROWS", 2):
                with self.assertRaisesRegex(
                    DatabaseBundleError, "too many original-file metadata rows for restore"
                ):
                    _validate_original_object_inventory(
                        root, {}, [{"firm_id": 1, "archive_path": relative}]
                    )

    def test_restore_rejects_aggregate_metadata_overflow_across_tenants(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = self._tenant_snapshot(root, "tenant-1", 1, 1)
            second = self._tenant_snapshot(root, "tenant-2", 2, 2)
            records = [
                {"firm_id": 1, "archive_path": first},
                {"firm_id": 2, "archive_path": second},
            ]
            with patch("database_backup._MAX_ORIGINAL_OBJECT_METADATA_ROWS", 2):
                with self.assertRaisesRegex(
                    DatabaseBundleError, "aggregate original-file metadata rows"
                ):
                    _validate_original_object_inventory(root, {}, records)


if __name__ == "__main__":
    unittest.main()
