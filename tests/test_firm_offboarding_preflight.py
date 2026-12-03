import hashlib
import io
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

import tools.firm_offboarding_preflight as local_preflight_cli
import tools.firm_offboarding_s3_preflight as s3_preflight_cli
from tools.offboarding_preflight_report import complete_offboarding_report

import app
from database_runtime import DatabaseRuntime
from original_file_storage import LocalPrivateObjectStore, ObjectStorageError
from tools.firm_offboarding_preflight import inspect_firm_offboarding


class FirmOffboardingPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.control = self.root / "control.sqlite3"
        self.tenants = self.root / "tenants"
        self.corpus = self.root / "corpus.sqlite3"
        self.objects = self.root / "objects"
        self.objects.mkdir()
        self.runtime = DatabaseRuntime(self.control, self.tenants, self.corpus)
        self.runtime.initialize()
        self.firm_id, _ = self.runtime.provision_firm("Offboarding Preflight Firm")
        self.user_id = self.runtime.create_initial_firm_owner(
            self.firm_id, "Offboarding Owner", "offboarding-owner@example.test", "test-password-hash"
        )

    def tearDown(self):
        try:
            self.runtime.close_current_thread()
        except Exception:
            pass
        self.temp.cleanup()

    def _disable_and_revoke_membership(self):
        self.runtime.disable_firm(self.firm_id)
        control = self.runtime.control_connection()
        control.execute(
            "UPDATE firm_memberships SET status='suspended',updated_at=datetime('now') "
            "WHERE firm_id=?",
            (self.firm_id,),
        )
        control.commit()
        self.runtime.close_current_thread()

    def _inspect(self):
        return inspect_firm_offboarding(
            self.control, self.tenants, self.corpus, self.objects, self.firm_id
        )

    def test_clear_preflight_requires_disabled_firm_and_revoked_membership(self):
        self._disable_and_revoke_membership()

        report = self._inspect()

        self.assertTrue(report["purge_preflight_clear"], report["findings"])
        self.assertEqual(report["firm_status"], "disabled")
        self.assertEqual(report["catalog_status"], "disabled")
        self.assertEqual(report["active_memberships"], 0)
        self.assertEqual(report["active_invitations"], 0)
        self.assertEqual(report["mutations_performed"], 0)

    def test_database_paths_nested_inside_object_root_are_rejected(self):
        nested_control = self.objects / "control.sqlite3"
        nested_corpus = self.objects / "corpus.sqlite3"
        nested_control.write_bytes(b"not opened")
        nested_corpus.write_bytes(b"not opened")

        with self.assertRaisesRegex(ValueError, "object storage must be separate"):
            inspect_firm_offboarding(
                nested_control, self.tenants, self.corpus, self.objects, self.firm_id
            )
        with self.assertRaisesRegex(ValueError, "object storage must be separate"):
            inspect_firm_offboarding(
                self.control, self.tenants, nested_corpus, self.objects, self.firm_id
            )

    def test_active_membership_blocks_purge_preflight(self):
        self.runtime.disable_firm(self.firm_id)
        self.runtime.close_current_thread()

        report = self._inspect()

        self.assertFalse(report["purge_preflight_clear"])
        self.assertIn("active_memberships_remain", {item["code"] for item in report["findings"]})

    def test_active_invitation_blocks_purge_preflight(self):
        control = self.runtime.control_connection()
        control.execute(
            "INSERT INTO identity_invitations("
            "firm_id,email_normalized,email_display,invited_role,token_hash,invited_by_user_id,"
            "created_at,expires_at,status,updated_at"
            ") VALUES(?,?,?,?,?,?,?,?,?,?)",
            (
                self.firm_id,
                "pending-offboarding-invite@example.test",
                "pending-offboarding-invite@example.test",
                "lawyer",
                "a" * 64,
                self.user_id,
                100,
                200,
                "sent",
                100,
            ),
        )
        control.commit()
        self._disable_and_revoke_membership()

        report = self._inspect()

        self.assertFalse(report["purge_preflight_clear"])
        self.assertEqual(report["active_invitations"], 1)
        self.assertIn("active_invitations_remain", {item["code"] for item in report["findings"]})
        self.assertEqual(report["mutations_performed"], 0)
        control_after = self.runtime.control_connection()
        self.assertEqual(
            control_after.execute(
                "SELECT status FROM identity_invitations WHERE firm_id=?", (self.firm_id,)
            ).fetchone()[0],
            "sent",
        )

    def test_active_legal_hold_blocks_purge_preflight(self):
        context = self.runtime.resolve_context(self.user_id, self.firm_id)
        firm_db = self.runtime.firm_connection(context)
        case_id = firm_db.execute(
            "INSERT INTO cases(title,firm_id) VALUES('Held Matter',?)", (self.firm_id,)
        ).lastrowid
        original = b"preserve this original evidence"
        _, document_id = app.save_doc(
            firm_db,
            {"id": self.user_id, "firm_id": self.firm_id, "name": "Offboarding Owner"},
            case_id,
            "held-original.txt",
            "Synthetic extracted evidence text",
            content_hash=hashlib.sha256(original).hexdigest(),
            content_type="text/plain",
            byte_size=len(original),
        )
        store = LocalPrivateObjectStore(self.objects)
        staged = store.stage(self.firm_id, original)
        store.finalize(self.firm_id, staged.object_id)
        firm_db.execute(
            "INSERT INTO original_file_objects("
            "object_id,document_id,firm_id,storage_backend,sha256,byte_size,content_type,state,"
            "legal_hold,hold_reason,hold_set_by,hold_set_at"
            ") VALUES(?,?,?,'local',?,?,?,'ready',1,?,?,datetime('now'))",
            (
                staged.object_id, document_id, self.firm_id, staged.sha256, staged.byte_size,
                "text/plain", "Preserve pending matter", self.user_id,
            ),
        )
        firm_db.commit()
        self._disable_and_revoke_membership()

        report = self._inspect()

        self.assertFalse(report["purge_preflight_clear"])
        self.assertEqual(report["active_legal_hold_count"], 1)
        self.assertIn("active_legal_holds_remain", {item["code"] for item in report["findings"]})
        self.assertEqual(report["mutations_performed"], 0)


    def test_s3_offboarding_preflight_blocks_versioned_bucket_without_retention_policy(self):
        class FakeS3Client:
            def get_bucket_versioning(self, *, Bucket):
                return {"Status": "Enabled"}

        class FakeS3Store:
            bucket = "private-matter-files"
            client = FakeS3Client()

            def list_object_keys(self):
                return set()

        self._disable_and_revoke_membership()
        report = inspect_firm_offboarding(
            self.control, self.tenants, self.corpus, None, self.firm_id,
            s3_store=FakeS3Store(),
        )

        codes = {item["code"] for item in report["findings"]}
        self.assertIn("s3_bucket_versioning_requires_retention_policy", codes)
        self.assertFalse(report["purge_preflight_clear"])
        self.assertEqual(report["s3_bucket_versioning_status"], "Enabled")
        self.assertEqual(report["storage_backend"], "s3")
        self.assertFalse(report["production_purge_authorized"])
        self.assertEqual(report["mutations_performed"], 0)

    def test_s3_offboarding_preflight_is_read_only_when_bucket_versioning_is_disabled(self):
        class FakeS3Client:
            def get_bucket_versioning(self, *, Bucket):
                return {}

        class FakeS3Store:
            bucket = "private-matter-files"
            client = FakeS3Client()

            def list_object_keys(self):
                return set()

        self._disable_and_revoke_membership()
        report = inspect_firm_offboarding(
            self.control, self.tenants, self.corpus, None, self.firm_id,
            s3_store=FakeS3Store(),
        )

        self.assertTrue(report["purge_preflight_clear"], report["findings"])
        self.assertEqual(report["s3_bucket_versioning_status"], "Disabled")
        self.assertFalse(report["production_purge_authorized"])
        self.assertEqual(report["mutations_performed"], 0)

    def test_s3_inventory_provider_failure_becomes_blocking_finding(self):
        class FakeS3Client:
            def get_bucket_versioning(self, *, Bucket):
                return {}

        class FakeS3Store:
            bucket = "private-matter-files"
            client = FakeS3Client()

            def list_object_keys(self):
                raise ObjectStorageError("synthetic inventory outage")

        self._disable_and_revoke_membership()
        report = inspect_firm_offboarding(
            self.control, self.tenants, self.corpus, None, self.firm_id,
            s3_store=FakeS3Store(),
        )

        self.assertFalse(report["purge_preflight_clear"])
        self.assertIn(
            "object_reconciliation_failed",
            {item["code"] for item in report["findings"]},
        )
        self.assertEqual(report["mutations_performed"], 0)
        self.assertFalse(report["production_purge_authorized"])

    def test_s3_reconciliation_type_error_becomes_blocking_finding(self):
        class FakeS3Client:
            def get_bucket_versioning(self, *, Bucket):
                return {}

        class FakeS3Store:
            bucket = "private-matter-files"
            client = FakeS3Client()

            def list_object_keys(self):
                raise TypeError("synthetic malformed inventory response")

        self._disable_and_revoke_membership()
        report = inspect_firm_offboarding(
            self.control, self.tenants, self.corpus, None, self.firm_id,
            s3_store=FakeS3Store(),
        )

        self.assertFalse(report["purge_preflight_clear"])
        self.assertIn(
            "object_reconciliation_failed",
            {item["code"] for item in report["findings"]},
        )
        self.assertEqual(report["mutations_performed"], 0)
        self.assertFalse(report["production_purge_authorized"])

    def test_s3_offboarding_preflight_blocks_unknown_versioning_state(self):
        class FakeS3Client:
            def get_bucket_versioning(self, *, Bucket):
                return {"Status": "Unexpected"}

        class FakeS3Store:
            bucket = "private-matter-files"
            client = FakeS3Client()

            def list_object_keys(self):
                return set()

        self._disable_and_revoke_membership()
        report = inspect_firm_offboarding(
            self.control, self.tenants, self.corpus, None, self.firm_id,
            s3_store=FakeS3Store(),
        )

        self.assertFalse(report["purge_preflight_clear"])
        self.assertEqual(
            report["s3_bucket_versioning_status"],
            "Unexpected",
        )
        self.assertIn(
            "s3_bucket_versioning_status_unavailable",
            {item["code"] for item in report["findings"]},
        )
        self.assertEqual(report["mutations_performed"], 0)
        self.assertFalse(report["production_purge_authorized"])

    def test_s3_offboarding_preflight_fails_closed_when_versioning_status_cannot_be_read(self):
        class FakeS3Client:
            def get_bucket_versioning(self, *, Bucket):
                raise RuntimeError("synthetic provider failure")

        class FakeS3Store:
            bucket = "private-matter-files"
            client = FakeS3Client()

            def list_object_keys(self):
                return set()

        self._disable_and_revoke_membership()
        report = inspect_firm_offboarding(
            self.control, self.tenants, self.corpus, None, self.firm_id,
            s3_store=FakeS3Store(),
        )

        self.assertIn(
            "s3_bucket_versioning_status_unavailable",
            {item["code"] for item in report["findings"]},
        )
        self.assertFalse(report["purge_preflight_clear"])
        self.assertEqual(report["mutations_performed"], 0)



    def test_s3_reconciliation_overflow_error_becomes_blocking_finding(self):
        class FakeS3Client:
            def get_bucket_versioning(self, *, Bucket):
                return {}

        class FakeS3Store:
            bucket = "private-matter-files"
            client = FakeS3Client()

            def list_object_keys(self):
                raise OverflowError("synthetic malformed inventory quantity")

        self._disable_and_revoke_membership()
        report = inspect_firm_offboarding(
            self.control, self.tenants, self.corpus, None, self.firm_id,
            s3_store=FakeS3Store(),
        )

        self.assertFalse(report["purge_preflight_clear"])
        self.assertIn(
            {"code": "object_reconciliation_failed", "detail": "OverflowError"},
            report["findings"],
        )
        self.assertEqual(report["mutations_performed"], 0)
        self.assertFalse(report["production_purge_authorized"])


    def _run_preflight_cli(self, module, argv, env):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with (
            patch.object(sys, "argv", argv),
            patch.dict(os.environ, env, clear=True),
            patch("sys.stdout", stdout),
            patch("sys.stderr", stderr),
        ):
            try:
                exit_code = module.main()
            except SystemExit as exc:
                exit_code = exc.code
        return exit_code, stdout.getvalue(), stderr.getvalue()

    def _assert_incomplete_json(self, stdout, *, storage_backend, error_code):
        payload = json.loads(stdout)
        self.assertEqual(payload["status"], "error")
        self.assertFalse(payload["report_complete"])
        self.assertFalse(payload["findings_complete"])
        self.assertTrue(payload["manual_review_required"])
        self.assertEqual(payload["storage_backend"], storage_backend)
        self.assertEqual(payload["error_code"], error_code)
        self.assertFalse(payload["purge_preflight_clear"])
        self.assertFalse(payload["production_purge_authorized"])
        self.assertEqual(payload["mutations_performed"], 0)
        self.assertIsNone(payload["active_memberships"])
        self.assertIsNone(payload["active_invitations"])
        self.assertIsNone(payload["original_object_count"])
        self.assertIsNone(payload["active_legal_hold_count"])
        self.assertEqual(payload["findings"][0]["code"], "offboarding_preflight_incomplete")
        return payload

    def test_local_and_s3_offboarding_clis_emit_json_for_invalid_arguments(self):
        exit_code, stdout, stderr = self._run_preflight_cli(
            local_preflight_cli,
            ["firm_offboarding_preflight.py", "--firm-id", "not-an-integer", "--json"],
            {},
        )
        self.assertEqual(exit_code, 2)
        local_payload = self._assert_incomplete_json(
            stdout, storage_backend="local", error_code="invalid_arguments"
        )
        self.assertIsNone(local_payload["firm_id"])
        self.assertIn("invalid_arguments", stderr)

        exit_code, stdout, stderr = self._run_preflight_cli(
            s3_preflight_cli,
            ["firm_offboarding_s3_preflight.py", "--firm-id", "not-an-integer", "--json"],
            {},
        )
        self.assertEqual(exit_code, 2)
        s3_payload = self._assert_incomplete_json(
            stdout, storage_backend="s3", error_code="invalid_arguments"
        )
        self.assertIsNone(s3_payload["firm_id"])
        self.assertIn("invalid_arguments", stderr)

    def test_local_offboarding_cli_emits_incomplete_json_for_missing_configuration(self):
        exit_code, stdout, stderr = self._run_preflight_cli(
            local_preflight_cli,
            ["firm_offboarding_preflight.py", "--firm-id", "17", "--json"],
            {},
        )

        self.assertEqual(exit_code, 2)
        payload = self._assert_incomplete_json(
            stdout, storage_backend="local", error_code="configuration_incomplete"
        )
        self.assertEqual(payload["firm_id"], 17)
        self.assertIn("configuration_incomplete", stderr)
        self.assertNotIn("COPILOT_CONTROL_DB", stdout + stderr)

    def test_local_offboarding_cli_hides_runtime_exception_details_in_json_mode(self):
        env = {
            "COPILOT_CONTROL_DB": "/synthetic/control.sqlite3",
            "COPILOT_TENANT_DB_ROOT": "/synthetic/tenants",
            "COPILOT_CORPUS_DB": "/synthetic/corpus.sqlite3",
            "COPILOT_OBJECT_STORAGE_ROOT": "/synthetic/objects",
        }
        with patch.object(
            local_preflight_cli,
            "inspect_firm_offboarding",
            side_effect=OSError("private path /synthetic/secret"),
        ):
            exit_code, stdout, stderr = self._run_preflight_cli(
                local_preflight_cli,
                ["firm_offboarding_preflight.py", "--firm-id", "17", "--json"],
                env,
            )

        payload = self._assert_incomplete_json(
            stdout, storage_backend="local", error_code="preflight_incomplete"
        )
        self.assertEqual(exit_code, 2)
        self.assertEqual(payload["findings"][0]["error_type"], "OSError")
        self.assertNotIn("/synthetic/secret", stdout + stderr)

    def test_s3_offboarding_cli_emits_json_for_backend_and_configuration_refusals(self):
        exit_code, stdout, stderr = self._run_preflight_cli(
            s3_preflight_cli,
            ["firm_offboarding_s3_preflight.py", "--firm-id", "17", "--json"],
            {"COPILOT_OBJECT_STORAGE_BACKEND": "local"},
        )
        self.assertEqual(exit_code, 2)
        self._assert_incomplete_json(
            stdout, storage_backend="s3", error_code="backend_mismatch"
        )
        self.assertIn("backend_mismatch", stderr)

        exit_code, stdout, stderr = self._run_preflight_cli(
            s3_preflight_cli,
            ["firm_offboarding_s3_preflight.py", "--firm-id", "17", "--json"],
            {"COPILOT_OBJECT_STORAGE_BACKEND": "s3"},
        )
        self.assertEqual(exit_code, 2)
        self._assert_incomplete_json(
            stdout, storage_backend="s3", error_code="configuration_incomplete"
        )
        self.assertIn("configuration_incomplete", stderr)

    def test_s3_offboarding_cli_reports_missing_sdk_as_incomplete_json(self):
        env = {
            "COPILOT_OBJECT_STORAGE_BACKEND": "s3",
            "COPILOT_S3_BUCKET": "synthetic-private-bucket",
            "COPILOT_S3_REGION": "us-east-1",
            "COPILOT_S3_KMS_KEY_ID": "synthetic-kms-key",
        }
        with patch.dict(sys.modules, {"boto3": None}):
            exit_code, stdout, stderr = self._run_preflight_cli(
                s3_preflight_cli,
                ["firm_offboarding_s3_preflight.py", "--firm-id", "17", "--json"],
                env,
            )

        payload = self._assert_incomplete_json(
            stdout, storage_backend="s3", error_code="aws_sdk_unavailable"
        )
        self.assertEqual(exit_code, 2)
        self.assertEqual(payload["findings"][0]["error_type"], "ModuleNotFoundError")
        self.assertIn("aws_sdk_unavailable", stderr)

    def test_s3_offboarding_cli_hides_runtime_exception_details_in_json_mode(self):
        env = {
            "COPILOT_OBJECT_STORAGE_BACKEND": "s3",
            "COPILOT_S3_BUCKET": "synthetic-private-bucket",
            "COPILOT_S3_REGION": "us-east-1",
            "COPILOT_S3_KMS_KEY_ID": "synthetic-kms-key",
        }
        fake_boto3 = types.ModuleType("boto3")
        fake_boto3.client = lambda *args, **kwargs: object()
        with (
            patch.dict(sys.modules, {"boto3": fake_boto3}),
            patch.object(
                s3_preflight_cli.DatabaseRuntime,
                "from_env",
                side_effect=RuntimeError("secret endpoint detail"),
            ),
        ):
            exit_code, stdout, stderr = self._run_preflight_cli(
                s3_preflight_cli,
                ["firm_offboarding_s3_preflight.py", "--firm-id", "17", "--json"],
                env,
            )

        payload = self._assert_incomplete_json(
            stdout, storage_backend="s3", error_code="preflight_incomplete"
        )
        self.assertEqual(exit_code, 2)
        self.assertEqual(payload["findings"][0]["error_type"], "RuntimeError")
        self.assertNotIn("secret endpoint detail", stdout + stderr)

    def test_completed_offboarding_report_is_explicitly_for_policy_review(self):
        clear = complete_offboarding_report({
            "firm_id": 17,
            "firm_status": "disabled",
            "catalog_status": "disabled",
            "active_memberships": 0,
            "active_invitations": 0,
            "original_object_count": 2,
            "purged_tombstone_count": 0,
            "storage_backend": "local",
            "s3_bucket_versioning_status": None,
            "active_legal_hold_count": 0,
            "pending_deletion_request_count": 0,
            "inflight_purge_count": 0,
            "findings": [],
            "purge_preflight_clear": True,
            "production_purge_authorized": False,
            "mutations_performed": 0,
        })
        self.assertEqual(clear["status"], "clear_for_policy_review")
        self.assertTrue(clear["report_complete"])
        self.assertTrue(clear["findings_complete"])
        self.assertTrue(clear["manual_review_required"])
        self.assertFalse(clear["production_purge_authorized"])

        blocked = complete_offboarding_report({
            "firm_id": 17,
            "findings": [{"code": "active_legal_holds_remain"}],
            "purge_preflight_clear": False,
            "production_purge_authorized": False,
            "mutations_performed": 0,
        })
        self.assertEqual(blocked["status"], "blocked")
        self.assertTrue(blocked["report_complete"])
        self.assertTrue(blocked["findings_complete"])
        self.assertTrue(blocked["manual_review_required"])

    def test_completed_offboarding_report_fails_closed_when_clear_inventory_is_incomplete(self):
        incomplete = complete_offboarding_report({
            "firm_id": 17,
            "findings": [],
            "purge_preflight_clear": True,
            "production_purge_authorized": False,
            "mutations_performed": 0,
        })
        self.assertEqual(incomplete["status"], "blocked")
        self.assertFalse(incomplete["purge_preflight_clear"])
        self.assertFalse(incomplete["findings_complete"])
        self.assertEqual(
            incomplete["findings"],
            [{"code": "offboarding_preflight_report_incomplete"}],
        )

        malformed_counts = {
            "firm_id": 17, "firm_status": "disabled", "catalog_status": "disabled",
            "active_memberships": True, "active_invitations": 0,
            "original_object_count": 0, "purged_tombstone_count": 0,
            "storage_backend": "local", "s3_bucket_versioning_status": None,
            "active_legal_hold_count": 0, "pending_deletion_request_count": 0,
            "inflight_purge_count": 0, "findings": [],
            "purge_preflight_clear": True, "production_purge_authorized": False,
            "mutations_performed": 0,
        }
        malformed = complete_offboarding_report(malformed_counts)
        self.assertEqual(malformed["status"], "blocked")
        self.assertFalse(malformed["purge_preflight_clear"])

        valid_counts = dict(malformed_counts, active_memberships=0)

        # S3 cannot be considered clear if the bucket-versioning read is absent.
        s3_without_versioning_evidence = dict(
            valid_counts, storage_backend="s3", s3_bucket_versioning_status=None
        )
        s3_incomplete = complete_offboarding_report(s3_without_versioning_evidence)
        self.assertEqual(s3_incomplete["status"], "blocked")
        self.assertFalse(s3_incomplete["purge_preflight_clear"])
        self.assertEqual(
            s3_incomplete["findings"],
            [{"code": "offboarding_preflight_report_incomplete"}],
        )

        # A local-backend report must not carry an unrelated S3 versioning state.
        local_with_s3_state = dict(
            valid_counts, storage_backend="local", s3_bucket_versioning_status="Disabled"
        )
        local_inconsistent = complete_offboarding_report(local_with_s3_state)
        self.assertEqual(local_inconsistent["status"], "blocked")
        self.assertFalse(local_inconsistent["purge_preflight_clear"])
        for field, value in (("storage_backend", {}), ("s3_bucket_versioning_status", {})):
            with self.subTest(field=field):
                invalid_shape = dict(valid_counts, **{field: value})
                report = complete_offboarding_report(invalid_shape)
                self.assertEqual(report["status"], "blocked")
                self.assertFalse(report["purge_preflight_clear"])

    def test_completed_offboarding_report_enforces_read_only_invariants(self):
        contradictory = complete_offboarding_report({
            "firm_id": 17,
            "findings": [{"code": "active_legal_holds_remain"}],
            "purge_preflight_clear": True,
            "production_purge_authorized": True,
            "mutations_performed": 99,
        })
        self.assertEqual(contradictory["status"], "blocked")
        self.assertFalse(contradictory["purge_preflight_clear"])
        self.assertFalse(contradictory["production_purge_authorized"])
        self.assertEqual(contradictory["mutations_performed"], 0)
        self.assertEqual(
            contradictory["findings"],
            [{"code": "active_legal_holds_remain"}],
        )

        empty_blocked = complete_offboarding_report({
            "firm_id": 17,
            "findings": [],
            "purge_preflight_clear": False,
            "production_purge_authorized": True,
            "mutations_performed": 1,
        })
        self.assertEqual(empty_blocked["status"], "blocked")
        self.assertFalse(empty_blocked["purge_preflight_clear"])
        self.assertFalse(empty_blocked["production_purge_authorized"])
        self.assertEqual(empty_blocked["mutations_performed"], 0)
        self.assertEqual(
            empty_blocked["findings"],
            [{"code": "offboarding_preflight_blocked_without_finding"}],
        )

    def test_completed_offboarding_report_bounds_and_sanitizes_findings(self):
        report = complete_offboarding_report({
            "firm_id": 17,
            "findings": [
                {
                    "code": "unexpected_root_entry",
                    "detail": "unexpected entry: /synthetic/private/token=do-not-log",
                },
                {
                    "code": "invalid_object_id",
                    "object_id": "../../synthetic/private\n",
                    "detail": "raw invalid identifier",
                },
                {"code": "active_memberships_remain", "firm_id": 17, "count": 2},
                {"code": "object_reconciliation_failed", "detail": "RuntimeError"},
                {"code": "s3_bucket_versioning_status_unavailable", "versioning_status": {"Status": "Enabled"}},
                {"code": "bad code<script>", "detail": "untrusted"},
            ],
            "purge_preflight_clear": False,
        })
        serialized = json.dumps(report, sort_keys=True)
        self.assertNotIn("/synthetic/private", serialized)
        self.assertNotIn("token=do-not-log", serialized)
        self.assertNotIn("raw invalid identifier", serialized)
        self.assertNotIn("untrusted", serialized)
        self.assertNotIn("../../", serialized)
        self.assertEqual(report["findings"][0], {"code": "unexpected_root_entry"})
        self.assertEqual(report["findings"][1], {"code": "invalid_object_id"})
        self.assertEqual(
            report["findings"][2],
            {"code": "active_memberships_remain", "firm_id": 17, "count": 2},
        )
        self.assertEqual(
            report["findings"][3],
            {"code": "object_reconciliation_failed", "error_type": "RuntimeError"},
        )
        self.assertEqual(report["findings"][4], {"code": "s3_bucket_versioning_status_unavailable"})
        self.assertEqual(report["findings"][5], {"code": "offboarding_finding_invalid"})

    def test_completed_offboarding_report_caps_large_findings_lists(self):
        report = complete_offboarding_report({
            "firm_id": 17,
            "findings": [
                {"code": "active_legal_holds_remain", "count": index}
                for index in range(201)
            ],
            "purge_preflight_clear": False,
        })
        self.assertEqual(report["status"], "blocked")
        self.assertFalse(report["purge_preflight_clear"])
        self.assertEqual(report["findings_total_count"], 201)
        self.assertEqual(report["findings_returned_count"], 200)
        self.assertTrue(report["findings_truncated"])
        self.assertFalse(report["findings_complete"])
        self.assertFalse(report["production_purge_authorized"])
        self.assertEqual(report["mutations_performed"], 0)
        self.assertEqual(len(report["findings"]), 200)

if __name__ == "__main__":
    unittest.main()
