"""Regression coverage for the guarded local demo-firm convenience command."""
import tempfile
import unittest
from pathlib import Path

from scripts.create_local_demo_firm import (
    DEFAULT_OWNER_EMAIL,
    build_demo_command,
    build_environment,
    validate_database_paths,
    validate_demo_identity,
)


class LocalDemoFirmHelperTests(unittest.TestCase):
    def test_defaults_match_the_separate_local_launcher_profiles(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            env = build_environment({}, root=root)
            self.assertEqual(env["COPILOT_ENV"], "development")
            self.assertEqual(Path(env["COPILOT_CONTROL_DB"]), root / "data" / "control_plane.sqlite3")
            self.assertEqual(Path(env["COPILOT_TENANT_DB_ROOT"]), root / "data" / "tenants")
            self.assertEqual(Path(env["COPILOT_CORPUS_DB"]), root / "data" / "legal_corpus.sqlite3")
            self.assertEqual(DEFAULT_OWNER_EMAIL, "demo-owner@example.test")

    def test_relative_profile_paths_resolve_from_repository_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            env = build_environment(
                {
                    "COPILOT_CONTROL_DB": "data/control_plane.sqlite3",
                    "COPILOT_TENANT_DB_ROOT": "data/tenants",
                    "COPILOT_CORPUS_DB": "data/legal_corpus.sqlite3",
                },
                root=root,
            )
            self.assertEqual(Path(env["COPILOT_CONTROL_DB"]), root / "data" / "control_plane.sqlite3")
            self.assertEqual(Path(env["COPILOT_TENANT_DB_ROOT"]), root / "data" / "tenants")
            self.assertEqual(Path(env["COPILOT_CORPUS_DB"]), root / "data" / "legal_corpus.sqlite3")

    def test_refuses_legacy_shared_database_mode(self):
        with self.assertRaisesRegex(ValueError, "COPILOT_DB"):
            build_environment({"COPILOT_DB": "/tmp/legacy.sqlite3"})

    def test_refuses_non_development_environment(self):
        with self.assertRaisesRegex(ValueError, "restricted"):
            build_environment({"COPILOT_ENV": "production"})

    def test_refuses_overlapping_database_profiles(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            env = {
                "COPILOT_CONTROL_DB": str(root / "control.sqlite3"),
                "COPILOT_TENANT_DB_ROOT": str(root / "tenants"),
                "COPILOT_CORPUS_DB": str(root / "tenants" / "corpus.sqlite3"),
            }
            with self.assertRaisesRegex(ValueError, "must not overlap"):
                validate_database_paths(env)

    def test_requires_reserved_test_email_domain(self):
        with self.assertRaisesRegex(ValueError, r"reserved .test"):
            validate_demo_identity("Demo Firm", "Demo Owner", "owner@example.com")

    def test_rejects_malformed_reserved_test_addresses(self):
        for email in ("@example.test", "owner@.test", "owner@bad domain.test"):
            with self.subTest(email=email):
                with self.assertRaisesRegex(ValueError, "valid reserved .test"):
                    validate_demo_identity("Demo Firm", "Demo Owner", email)

    def test_builds_shell_free_command_without_password_argument(self):
        command = build_demo_command(
            "python",
            " Demo Firm ",
            " Demo Owner ",
            "demo-owner@example.test",
        )
        self.assertEqual(command[:4], ["python", "manage.py", "demo-firm", "create"])
        self.assertIn("--owner-email", command)
        self.assertIn("demo-owner@example.test", command)
        self.assertNotIn("--password", command)
        self.assertEqual(command[-1], "demo-owner@example.test")


if __name__ == "__main__":
    unittest.main()
