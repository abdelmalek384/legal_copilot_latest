import hashlib
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from original_file_reconciliation import (
    TenantDatabase,
    reconcile_original_file_storage,
)


class OriginalFileReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.objects = self.root / "objects"
        self.objects.mkdir()
        self.db = self.root / "tenant.sqlite3"
        self.firm_id = 7
        self.object_id = "a" * 32
        self.payload = b"reconciliation fixture bytes"

    def tearDown(self):
        self.temp.cleanup()

    def _create_database(self, *, firm_id=7, rows=None):
        connection = sqlite3.connect(self.db)
        connection.executescript("""
            CREATE TABLE tenant_database_binding(singleton INTEGER PRIMARY KEY, firm_id INTEGER NOT NULL);
            CREATE TABLE original_file_objects(
                object_id TEXT PRIMARY KEY,
                storage_backend TEXT NOT NULL DEFAULT 'local',
                sha256 TEXT NOT NULL,
                byte_size INTEGER NOT NULL,
                state TEXT NOT NULL,
                purged_at TEXT,
                purged_by_user_id INTEGER,
                purge_reason TEXT
            );
        """)
        connection.execute(
            "INSERT INTO tenant_database_binding(singleton,firm_id) VALUES(1,?)", (firm_id,)
        )
        for object_id, payload, state in rows or []:
            connection.execute(
                "INSERT INTO original_file_objects(object_id,sha256,byte_size,state) VALUES(?,?,?,?)",
                (object_id, hashlib.sha256(payload).hexdigest(), len(payload), state),
            )
        connection.commit()
        connection.close()

    def _reconcile(self, *, firm_id=7):
        return reconcile_original_file_storage(
            self.objects, [TenantDatabase(firm_id=firm_id, path=self.db)]
        )

    def test_clean_ready_object_passes_integrity_check(self):
        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        directory = self.objects / "firm-7"
        directory.mkdir()
        (directory / f"{self.object_id}.blob").write_bytes(self.payload)

        report = self._reconcile()

        self.assertTrue(report.clean, report.findings)
        self.assertEqual(report.checked_databases, 1)
        self.assertEqual(report.checked_metadata_rows, 1)
        self.assertEqual(report.checked_objects, 1)

    def test_local_reconciler_reports_backend_mismatch_without_false_missing_blob(self):
        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        connection = sqlite3.connect(self.db)
        connection.execute(
            "UPDATE original_file_objects SET storage_backend='s3' WHERE object_id=?",
            (self.object_id,),
        )
        connection.commit()
        connection.close()

        report = self._reconcile()
        codes = {finding.code for finding in report.findings}
        self.assertIn("backend_mismatch", codes)
        self.assertNotIn("missing_object", codes)

    def test_detects_corrupt_bytes_and_missing_ready_object(self):
        self._create_database(rows=[
            (self.object_id, self.payload, "ready"),
            ("b" * 32, self.payload, "ready"),
        ])
        directory = self.objects / "firm-7"
        directory.mkdir()
        (directory / f"{self.object_id}.blob").write_bytes(b"tampered bytes")

        report = self._reconcile()
        codes = {finding.code for finding in report.findings}

        self.assertIn("object_integrity_mismatch", codes)
        self.assertIn("missing_object", codes)

    def test_valid_purge_tombstone_does_not_require_retained_bytes(self):
        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        connection = sqlite3.connect(self.db)
        connection.execute(
            "UPDATE original_file_objects SET purged_at='2026-10-27 12:00:00',"
            "purged_by_user_id=99,purge_reason='Approved evidence retention purge' "
            "WHERE object_id=?",
            (self.object_id,),
        )
        connection.commit()
        connection.close()

        report = self._reconcile()

        self.assertTrue(report.clean, report.findings)

    def test_invalid_purge_tombstone_is_reported(self):
        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        connection = sqlite3.connect(self.db)
        connection.execute(
            "UPDATE original_file_objects SET purged_at='2026-10-27 12:00:00' WHERE object_id=?",
            (self.object_id,),
        )
        connection.commit()
        connection.close()

        report = self._reconcile()

        self.assertIn("invalid_purge_tombstone", {finding.code for finding in report.findings})

    def test_reports_orphaned_file_without_deleting_it(self):
        self._create_database()
        directory = self.objects / "firm-7"
        directory.mkdir()
        orphan = directory / f"{self.object_id}.blob"
        orphan.write_bytes(self.payload)

        report = self._reconcile()

        self.assertIn("orphaned_object", {finding.code for finding in report.findings})
        self.assertTrue(orphan.exists(), "reconciliation must be read-only")

    def test_reports_finalized_blob_with_staged_metadata_as_crash_window(self):
        self._create_database(rows=[(self.object_id, self.payload, "staged")])
        directory = self.objects / "firm-7"
        directory.mkdir()
        (directory / f"{self.object_id}.blob").write_bytes(self.payload)

        report = self._reconcile()

        self.assertIn(
            "finalized_object_state_not_committed",
            {finding.code for finding in report.findings},
        )
        self.assertFalse(any(f.code == "missing_object" for f in report.findings))

    def test_flags_matching_staged_upload_for_manual_recovery(self):
        self._create_database(rows=[(self.object_id, self.payload, "staged")])
        directory = self.objects / "firm-7"
        directory.mkdir()
        (directory / f"{self.object_id}.staged").write_bytes(self.payload)

        report = self._reconcile()

        self.assertIn(
            "staged_upload_requires_review",
            {finding.code for finding in report.findings},
        )

    def test_refuses_database_firm_binding_mismatch(self):
        self._create_database(firm_id=99)

        report = self._reconcile(firm_id=7)

        self.assertIn("tenant_binding_mismatch", {finding.code for finding in report.findings})

    def test_refuses_duplicate_firm_database_inputs(self):
        self._create_database()
        with self.assertRaises(ValueError):
            reconcile_original_file_storage(
                self.objects,
                [
                    TenantDatabase(firm_id=7, path=self.db),
                    TenantDatabase(firm_id=7, path=self.db),
                ],
            )

    def test_reconciliation_stops_reading_oversized_object_at_hard_limit(self):
        from unittest.mock import patch
        import original_file_reconciliation as reconciliation

        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        directory = self.objects / "firm-7"
        directory.mkdir()
        oversized = directory / f"{self.object_id}.blob"
        oversized.write_bytes(b"x" * 128)

        with patch.object(reconciliation, "_MAX_RECONCILIATION_OBJECT_BYTES", 16):
            report = self._reconcile()

        self.assertIn(
            "object_size_limit_exceeded",
            {finding.code for finding in report.findings},
        )
        self.assertTrue(oversized.exists(), "reconciliation must remain read-only")

    @unittest.skipUnless(os.name == "posix", "POSIX directory descriptors are required")
    def test_reconciliation_detects_object_name_swap_before_open(self):
        from unittest.mock import patch
        import original_file_reconciliation as reconciliation

        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        directory = self.objects / "firm-7"
        directory.mkdir()
        object_path = directory / f"{self.object_id}.blob"
        object_path.write_bytes(self.payload)
        parked = self.root / "parked-object"
        real_open = os.open
        swapped = False

        def swap_before_open(path, flags, *args, **kwargs):
            nonlocal swapped
            if path == object_path.name and kwargs.get("dir_fd") is not None and not swapped:
                object_path.rename(parked)
                object_path.write_bytes(b"replacement with a different inode")
                swapped = True
            return real_open(path, flags, *args, **kwargs)

        with patch.object(reconciliation.os, "open", side_effect=swap_before_open):
            report = self._reconcile()

        self.assertTrue(swapped)
        self.assertIn("unreadable_object", {finding.code for finding in report.findings})
        self.assertTrue(parked.exists())
        self.assertTrue(object_path.exists())

    @unittest.skipUnless(os.name == "posix", "POSIX directory descriptors are required")
    def test_reconciliation_detects_object_name_swap_after_open(self):
        from unittest.mock import patch
        import original_file_reconciliation as reconciliation

        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        directory = self.objects / "firm-7"
        directory.mkdir()
        object_path = directory / f"{self.object_id}.blob"
        object_path.write_bytes(self.payload)
        parked = self.root / "parked-object"
        real_fdopen = os.fdopen
        swapped = False

        def swap_before_fdopen(descriptor, *args, **kwargs):
            nonlocal swapped
            if not swapped:
                object_path.rename(parked)
                object_path.write_bytes(b"replacement during hash")
                swapped = True
            return real_fdopen(descriptor, *args, **kwargs)

        with patch.object(reconciliation.os, "fdopen", side_effect=swap_before_fdopen):
            report = self._reconcile()

        self.assertTrue(swapped)
        self.assertIn("unreadable_object", {finding.code for finding in report.findings})
        self.assertTrue(parked.exists())
        self.assertTrue(object_path.exists())

    @unittest.skipUnless(os.name == "posix", "POSIX directory descriptors are required")
    def test_reconciliation_rejects_replaced_object_root(self):
        from unittest.mock import patch

        self._create_database()
        parked = self.root / "objects-parked"
        real_open = os.open
        swapped = False

        def replace_root_before_open(path, flags, *args, **kwargs):
            nonlocal swapped
            if path == self.objects.name and kwargs.get("dir_fd") is not None and not swapped:
                self.objects.rename(parked)
                self.objects.mkdir()
                swapped = True
            return real_open(path, flags, *args, **kwargs)

        with patch("original_file_reconciliation.os.open", side_effect=replace_root_before_open):
            with self.assertRaisesRegex(ValueError, "root changed during reconciliation"):
                self._reconcile()

        self.assertTrue(swapped)
        self.assertEqual(list(self.objects.iterdir()), [])
        self.assertTrue(parked.is_dir())

    @unittest.skipUnless(os.name == "posix", "POSIX hard links are required")
    def test_reconciliation_flags_hardlinked_object_without_following_alias(self):
        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        directory = self.objects / "firm-7"
        directory.mkdir()
        object_path = directory / f"{self.object_id}.blob"
        object_path.write_bytes(self.payload)
        outside = self.root / "outside-hardlink"
        os.link(object_path, outside)

        report = self._reconcile()

        self.assertIn("unsafe_object_entry", {finding.code for finding in report.findings})
        self.assertEqual(outside.read_bytes(), self.payload)

    @unittest.skipUnless(os.name == "posix", "POSIX directory symlinks are required")
    def test_reconciliation_rejects_firm_namespace_symlink_swap(self):
        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        directory = self.objects / "firm-7"
        directory.mkdir()
        (directory / f"{self.object_id}.blob").write_bytes(self.payload)
        parked = self.objects / "firm-7-parked"
        outside = self.root / "outside-namespace"
        outside.mkdir()
        sentinel = outside / f"{self.object_id}.blob"
        sentinel.write_bytes(self.payload)
        real_open = os.open
        swapped = False

        def swap_before_namespace_open(path, flags, *args, **kwargs):
            nonlocal swapped
            if path == "firm-7" and kwargs.get("dir_fd") is not None and not swapped:
                directory.rename(parked)
                directory.symlink_to(outside, target_is_directory=True)
                swapped = True
            return real_open(path, flags, *args, **kwargs)

        try:
            with patch("original_file_reconciliation.os.open", side_effect=swap_before_namespace_open):
                report = self._reconcile()
        finally:
            if directory.is_symlink():
                directory.unlink()
            if parked.exists():
                parked.rename(directory)

        self.assertTrue(swapped)
        self.assertIn("unsafe_firm_directory", {finding.code for finding in report.findings})
        self.assertEqual(sentinel.read_bytes(), self.payload)
        self.assertEqual(
            (directory / f"{self.object_id}.blob").read_bytes(), self.payload
        )

    def test_does_not_follow_symlinked_object(self):
        self._create_database(rows=[(self.object_id, self.payload, "ready")])
        directory = self.objects / "firm-7"
        directory.mkdir()
        outside = self.root / "outside.blob"
        outside.write_bytes(self.payload)
        (directory / f"{self.object_id}.blob").symlink_to(outside)

        report = self._reconcile()

        self.assertIn("unsafe_object_entry", {finding.code for finding in report.findings})
        self.assertEqual(outside.read_bytes(), self.payload)


class ReconciliationCliFailureTests(unittest.TestCase):
    def _invoke(self, argv, env, runtime_failure=None):
        import io
        import sys
        from contextlib import redirect_stdout, redirect_stderr
        from unittest.mock import patch
        import tools.reconcile_original_file_storage as cli

        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.object(sys, "argv", argv), patch.dict(os.environ, env, clear=False):
            with redirect_stdout(stdout), redirect_stderr(stderr):
                if runtime_failure is None:
                    code = cli.main()
                else:
                    with patch.object(cli.DatabaseRuntime, "from_env", side_effect=runtime_failure):
                        code = cli.main()
        return code, stdout.getvalue(), stderr.getvalue()

    def _assert_incomplete_json(self, stdout, *, error_code, error_type):
        import json

        report = json.loads(stdout)
        self.assertEqual(report["status"], "error")
        self.assertFalse(report["report_complete"])
        self.assertFalse(report["findings_complete"])
        self.assertTrue(report["manual_review_required"])
        self.assertIsNone(report["clean"])
        self.assertIsNone(report["checked_databases"])
        self.assertIsNone(report["checked_metadata_rows"])
        self.assertIsNone(report["checked_objects"])
        self.assertEqual(report["findings"], [])
        self.assertEqual(report["mutations_performed"], 0)
        self.assertEqual(report["error"]["code"], error_code)
        self.assertEqual(report["error"]["type"], error_type)

    def test_missing_object_root_emits_incomplete_json(self):
        code, stdout, stderr = self._invoke(
            ["reconcile", "--json"],
            {"COPILOT_OBJECT_STORAGE_ROOT": "", "COPILOT_ENV": "development"},
        )
        self.assertEqual(code, 2)
        self._assert_incomplete_json(
            stdout, error_code="reconciliation_preflight_failed", error_type="ValueError"
        )
        self.assertIn("set COPILOT_OBJECT_STORAGE_ROOT", stderr)

    def test_production_refusal_emits_incomplete_json(self):
        code, stdout, stderr = self._invoke(
            ["reconcile", "--object-root", "/synthetic/objects", "--json"],
            {"COPILOT_ENV": "production", "COPILOT_OBJECT_STORAGE_BACKEND": "local"},
        )
        self.assertEqual(code, 2)
        self._assert_incomplete_json(
            stdout, error_code="reconciliation_preflight_failed", error_type="RuntimeError"
        )
        self.assertIn("disabled in production", stderr)

    def test_backend_mismatch_emits_incomplete_json(self):
        code, stdout, stderr = self._invoke(
            ["reconcile", "--object-root", "/synthetic/objects", "--json"],
            {"COPILOT_ENV": "development", "COPILOT_OBJECT_STORAGE_BACKEND": "s3"},
        )
        self.assertEqual(code, 2)
        self._assert_incomplete_json(
            stdout, error_code="reconciliation_preflight_failed", error_type="RuntimeError"
        )
        self.assertIn("local development storage backend", stderr)

    def test_runtime_failure_emits_json_and_keeps_diagnostic_on_stderr(self):
        code, stdout, stderr = self._invoke(
            ["reconcile", "--object-root", "/synthetic/objects", "--json"],
            {"COPILOT_ENV": "development", "COPILOT_OBJECT_STORAGE_BACKEND": "local"},
            runtime_failure=OSError("synthetic read failure"),
        )
        self.assertEqual(code, 2)
        self._assert_incomplete_json(
            stdout, error_code="reconciliation_incomplete", error_type="OSError"
        )
        self.assertIn("synthetic read failure", stderr)

    def test_runtime_failure_without_json_keeps_stdout_empty(self):
        code, stdout, stderr = self._invoke(
            ["reconcile", "--object-root", "/synthetic/objects"],
            {"COPILOT_ENV": "development", "COPILOT_OBJECT_STORAGE_BACKEND": "local"},
            runtime_failure=OSError("synthetic read failure"),
        )
        self.assertEqual(code, 2)
        self.assertEqual(stdout, "")
        self.assertIn("synthetic read failure", stderr)




if __name__ == "__main__":
    unittest.main()
