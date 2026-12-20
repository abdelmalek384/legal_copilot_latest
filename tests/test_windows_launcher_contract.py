from pathlib import Path
import unittest
from unittest.mock import patch

from tools.bootstrap_first_firm import (
    ACTIVE_OWNER_SQL,
    BootstrapStateError,
    build_init_command,
    has_active_owner,
)


ROOT = Path(__file__).resolve().parents[1]


class WindowsLauncherContractTests(unittest.TestCase):
    def test_mac_launcher_normalizes_production_mode_case_and_whitespace(self):
        script = (ROOT / "start_mac.command").read_text(encoding="utf-8")
        self.assertIn("tr '[:upper:]' '[:lower:]'", script)
        self.assertIn("sed 's/^[[:space:]]*//; s/[[:space:]]*$//'", script)
        self.assertIn('case "$COPILOT_ENV_CHECK" in', script)
        self.assertIn("production|prod)", script)

    def test_launcher_requires_supported_python_and_rejects_legacy_database_mode(self):
        script = (ROOT / "start_windows.bat").read_text(encoding="utf-8")
        self.assertIn("py -3.12", script)
        self.assertIn("if defined COPILOT_DB", script)
        self.assertIn("This launcher refuses the legacy shared-database mode", script)

    def test_windows_launcher_refuses_old_existing_venv_without_deleting_it(self):
        script = (ROOT / "start_windows.bat").read_text(encoding="utf-8")
        self.assertIn("sys.version_info[:2] == (3, 12)", script)
        self.assertIn("existing .venv does not use python 3.12 exactly", script.lower())
        self.assertIn("python -m pip install --require-hashes -r requirements-py312.lock", script)
        self.assertIn("this launcher will not delete it", script.lower())
        self.assertNotIn("rmdir /s", script.lower())
        self.assertNotIn("del /s", script.lower())

    def test_launcher_uses_three_separate_profile_paths(self):
        script = (ROOT / "start_windows.bat").read_text(encoding="utf-8")
        for variable in (
            "COPILOT_CONTROL_DB",
            "COPILOT_TENANT_DB_ROOT",
            "COPILOT_CORPUS_DB",
        ):
            self.assertIn(variable, script)
        self.assertIn("DatabaseRuntime.from_env().initialize()", script)

    def test_launchers_leave_tenant_root_creation_to_validating_runtime(self):
        mac = (ROOT / "start_mac.command").read_text(encoding="utf-8")
        windows = (ROOT / "start_windows.bat").read_text(encoding="utf-8")
        self.assertNotIn("mkdir", mac.lower())
        self.assertNotIn("mkdir", windows.lower())
        self.assertIn("DatabaseRuntime.from_env().initialize()", mac)
        self.assertIn("DatabaseRuntime.from_env().initialize()", windows)

    def test_mac_launcher_validates_port_as_decimal_without_bash_octal_arithmetic(self):
        script = (ROOT / "start_mac.command").read_text(encoding="utf-8")
        self.assertIn('export COPILOT_PORT="${COPILOT_PORT:-8000}"', script)
        self.assertIn("int(p,10)", script)
        self.assertNotIn("(( COPILOT_PORT <", script)
        self.assertNotIn("(( COPILOT_PORT >", script)

    def test_server_binds_to_loopback_only(self):
        script = (ROOT / "start_windows.bat").read_text(encoding="utf-8")
        self.assertIn("--host 127.0.0.1", script)
        self.assertNotIn("--host 0.0.0.0", script)
        self.assertNotIn("--reload", script)

    def test_mac_launcher_rejects_legacy_database_mode_before_dependency_install(self):
        script = (ROOT / "start_mac.command").read_text(encoding="utf-8")
        self.assertIn('if [ -n "${COPILOT_DB:-}" ]; then', script)
        self.assertIn("This launcher refuses the legacy shared-database mode", script)
        self.assertLess(
            script.index("COPILOT_DB is set"),
            script.index("python -m pip install --require-hashes -r requirements-py312.lock"),
        )

    def test_mac_launcher_requires_supported_python_without_deleting_existing_venv(self):
        mac = (ROOT / "start_mac.command").read_text(encoding="utf-8")
        self.assertIn("sys.version_info[:2] == (3, 12)", mac)
        self.assertIn("Existing .venv must use Python 3.12 exactly", mac)
        self.assertIn("python -m pip install --require-hashes -r requirements-py312.lock", mac)
        self.assertNotIn("rm -rf", mac)
        self.assertNotIn("rm -r ", mac)

    def test_mac_and_windows_launchers_share_the_same_bootstrap_helper(self):
        mac = (ROOT / "start_mac.command").read_text(encoding="utf-8")
        windows = (ROOT / "start_windows.bat").read_text(encoding="utf-8")
        self.assertIn("python tools/bootstrap_first_firm.py", mac)
        self.assertIn(r"python tools\bootstrap_first_firm.py", windows)

    def test_bootstrap_only_treats_an_active_firm_admin_as_an_existing_owner(self):
        for predicate in (
            "u.status='active'",
            "fm.status='active'",
            "fm.firm_role='admin'",
            "f.status='active'",
            "LEFT JOIN tenant_database_catalog t ON t.firm_id=f.id",
            "t.status AS catalog_status",
            "t.database_file AS database_file",
        ):
            self.assertIn(predicate, ACTIVE_OWNER_SQL)

    def test_bootstrap_initializes_runtime_and_opens_provisioned_admin_tenant(self):
        class Control:
            def execute(self, sql):
                self.sql = sql
                return self

            def fetchall(self):
                return [{
                    "user_id": 17,
                    "firm_id": 8,
                    "catalog_status": "provisioned",
                    "database_file": "tenant-8-0123456789abcdef0123456789abcdef.sqlite3",
                }]

        class Runtime:
            def __init__(self):
                self.initialized = False
                self.closed = False
                self.opened_context = None

            def initialize(self):
                self.initialized = True

            def control_connection(self):
                if not self.initialized:
                    raise AssertionError("runtime was not initialized in this process")
                return Control()

            def resolve_context(self, user_id, firm_id):
                self.asserted_identity = (user_id, firm_id)
                return "verified-context"

            def firm_connection(self, context):
                self.opened_context = context
                return object()

            def close_current_thread(self):
                self.closed = True

        runtime = Runtime()
        with patch("tools.bootstrap_first_firm.DatabaseRuntime.from_env", return_value=runtime):
            self.assertTrue(has_active_owner())
        self.assertTrue(runtime.initialized)
        self.assertEqual(runtime.asserted_identity, (17, 8))
        self.assertEqual(runtime.opened_context, "verified-context")
        self.assertTrue(runtime.closed)

    def test_bootstrap_refuses_to_create_a_second_firm_for_an_unhealthy_existing_admin(self):
        class Control:
            def execute(self, _sql):
                return self

            def fetchall(self):
                return [{
                    "user_id": 17,
                    "firm_id": 8,
                    "catalog_status": "failed",
                    "database_file": None,
                }]

        class Runtime:
            def __init__(self):
                self.closed = False
                self.resolved = False

            def initialize(self):
                pass

            def control_connection(self):
                return Control()

            def resolve_context(self, *_args):
                self.resolved = True
                raise AssertionError("unhealthy catalog must not be resolved")

            def firm_connection(self, _context):
                raise AssertionError("unhealthy catalog must not be opened")

            def close_current_thread(self):
                self.closed = True

        runtime = Runtime()
        with patch("tools.bootstrap_first_firm.DatabaseRuntime.from_env", return_value=runtime):
            with self.assertRaisesRegex(BootstrapStateError, "Do not create another firm"):
                has_active_owner()
        self.assertFalse(runtime.resolved)
        self.assertTrue(runtime.closed)

    def test_bootstrap_refuses_to_skip_when_provisioned_tenant_database_cannot_open(self):
        class Control:
            def execute(self, _sql):
                return self

            def fetchall(self):
                return [{
                    "user_id": 17,
                    "firm_id": 8,
                    "catalog_status": "provisioned",
                    "database_file": "tenant-8-0123456789abcdef0123456789abcdef.sqlite3",
                }]

        class Runtime:
            def __init__(self):
                self.closed = False

            def initialize(self):
                pass

            def control_connection(self):
                return Control()

            def resolve_context(self, user_id, firm_id):
                self.asserted_identity = (user_id, firm_id)
                return "context-for-missing-tenant"

            def firm_connection(self, _context):
                raise OSError("simulated missing or unreadable tenant database")

            def close_current_thread(self):
                self.closed = True

        runtime = Runtime()
        with patch("tools.bootstrap_first_firm.DatabaseRuntime.from_env", return_value=runtime):
            with self.assertRaisesRegex(BootstrapStateError, "could be opened safely"):
                has_active_owner()
        self.assertEqual(runtime.asserted_identity, (17, 8))
        self.assertTrue(runtime.closed)

    def test_bootstrap_reports_no_owner_only_when_no_active_admin_rows_exist(self):
        class Control:
            def execute(self, _sql):
                return self

            def fetchall(self):
                return []

        class Runtime:
            def __init__(self):
                self.closed = False

            def initialize(self):
                pass

            def control_connection(self):
                return Control()

            def close_current_thread(self):
                self.closed = True

        runtime = Runtime()
        with patch("tools.bootstrap_first_firm.DatabaseRuntime.from_env", return_value=runtime):
            self.assertFalse(has_active_owner())
        self.assertTrue(runtime.closed)

    def test_bootstrap_main_does_not_prompt_or_run_cli_when_existing_admin_tenant_is_unhealthy(self):
        with patch("tools.bootstrap_first_firm.has_active_owner", side_effect=BootstrapStateError(
            "An active firm administrator exists, but no provisioned tenant database could be opened safely."
        )):
            with patch("builtins.input") as prompt:
                with patch("tools.bootstrap_first_firm.subprocess.run") as run_cli:
                    with patch("builtins.print") as printer:
                        result = __import__("tools.bootstrap_first_firm", fromlist=["main"]).main()
        self.assertEqual(result, 2)
        prompt.assert_not_called()
        run_cli.assert_not_called()
        printer.assert_called_once()


    def test_bootstrap_command_passes_user_values_without_shell_interpolation(self):
        command = build_init_command(
            "python.exe",
            'Firm & "Partners"',
            "Owner; Admin",
            "owner@example.com",
        )
        self.assertEqual(
            command,
            [
                "python.exe",
                "manage.py",
                "init-tenancy",
                "--firm-name",
                'Firm & "Partners"',
                "--owner-name",
                "Owner; Admin",
                "--owner-email",
                "owner@example.com",
            ],
        )


if __name__ == "__main__":
    unittest.main()
