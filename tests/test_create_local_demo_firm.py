"""Regression coverage for the guarded local demo-firm convenience command."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import scripts.create_local_demo_firm as demo_helper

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


    def test_main_checks_fixtures_before_invoking_management_cli(self):
        events = []

        def run_cli(command, *, cwd, env, check):
            events.append("cli")
            self.assertEqual(cwd, demo_helper.ROOT)
            self.assertEqual(env["COPILOT_CONTROL_DB"], str(demo_helper.ROOT / "data" / "control_plane.sqlite3"))
            self.assertEqual(command[-1], "demo-owner@example.test")
            self.assertFalse(check)
            return SimpleNamespace(returncode=0)

        output = io.StringIO()
        with patch.dict(demo_helper.os.environ, {"COPILOT_ENV": "development"}, clear=True):
            with patch.object(demo_helper, "validate_fixtures", side_effect=lambda: events.append("guard")):
                with patch.object(demo_helper.subprocess, "run", side_effect=run_cli):
                    with contextlib.redirect_stdout(output):
                        result = demo_helper.main([])
        self.assertEqual(result, 0)
        self.assertEqual(events, ["guard", "cli"])

    def test_invalid_identity_never_reaches_fixture_guard_or_management_cli(self):
        output = io.StringIO()
        errors = io.StringIO()
        with patch.dict(demo_helper.os.environ, {"COPILOT_ENV": "development"}, clear=True):
            with patch.object(demo_helper, "validate_fixtures") as guard:
                with patch.object(demo_helper.subprocess, "run") as run_cli:
                    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                        result = demo_helper.main(["--owner-email", "owner@example.com"])
        self.assertEqual(result, 2)
        guard.assert_not_called()
        run_cli.assert_not_called()
        self.assertIn("reserved .test", errors.getvalue())

    def test_fixture_guard_failure_never_initializes_demo_via_cli(self):
        errors = io.StringIO()
        with patch.dict(demo_helper.os.environ, {"COPILOT_ENV": "development"}, clear=True):
            with patch.object(demo_helper, "validate_fixtures", side_effect=ValueError("fixture integrity error")):
                with patch.object(demo_helper.subprocess, "run") as run_cli:
                    with contextlib.redirect_stderr(errors):
                        result = demo_helper.main([])
        self.assertEqual(result, 2)
        run_cli.assert_not_called()
        self.assertIn("fixture integrity error", errors.getvalue())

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
