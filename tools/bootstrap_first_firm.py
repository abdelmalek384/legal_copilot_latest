#!/usr/bin/env python3
"""Prompt for the first firm only when no active firm owner exists.

The helper delegates account creation to the reviewed init-tenancy CLI. It
passes user input as an argument list (never through a shell) and does not
create, migrate, reset, or delete database files itself.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# When invoked as `python tools/bootstrap_first_firm.py`, Python places the
# tools directory (not the repository root) at sys.path[0]. Add the project
# root explicitly so root-level application modules resolve reliably.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database_runtime import DatabaseRuntime


ACTIVE_OWNER_SQL = (
    "SELECT DISTINCT u.id AS user_id,fm.firm_id,"
    "t.status AS catalog_status,t.database_file AS database_file "
    "FROM users u "
    "JOIN firm_memberships fm ON fm.user_id=u.id "
    "JOIN firms f ON f.id=fm.firm_id "
    "LEFT JOIN tenant_database_catalog t ON t.firm_id=f.id "
    "WHERE u.status='active' AND fm.status='active' "
    "AND fm.firm_role='admin' AND f.status='active' "
    "ORDER BY fm.firm_id,u.id"
)


class BootstrapStateError(RuntimeError):
    """An existing owner is present but its tenant database cannot be used."""


def build_init_command(python_executable: str, firm_name: str, owner_name: str, owner_email: str) -> list[str]:
    """Build a shell-free command for the existing tenancy bootstrap CLI."""
    return [
        python_executable,
        "manage.py",
        "init-tenancy",
        "--firm-name",
        firm_name.strip(),
        "--owner-name",
        owner_name.strip(),
        "--owner-email",
        owner_email.strip(),
    ]


def has_active_owner() -> bool:
    runtime = DatabaseRuntime.from_env()
    # This helper runs in a new process after the launcher initialized the
    # databases; initialize this process-local runtime before opening a profile.
    runtime.initialize()
    try:
        control = runtime.control_connection()
        owners = control.execute(ACTIVE_OWNER_SQL).fetchall()
        if not owners:
            return False

        # A membership row alone must not suppress first-run setup when the
        # firm's catalog mapping is incomplete or its database file is missing.
        # Conversely, never create a second first firm when an existing admin
        # is present but its tenant is unhealthy: stop and require repair.
        for owner in owners:
            if owner["catalog_status"] != "provisioned" or not owner["database_file"]:
                continue
            try:
                context = runtime.resolve_context(
                    int(owner["user_id"]), int(owner["firm_id"])
                )
                runtime.firm_connection(context)
                return True
            except Exception:
                # Try another active admin/firm, but do not expose DB paths or
                # underlying exception details in the launcher output.
                continue

        raise BootstrapStateError(
            "An active firm administrator exists, but no provisioned tenant database "
            "could be opened safely. Do not create another firm. Run the read-only "
            "preflight with `python scripts/tenant_database_preflight.py "
            "<control-plane-db> <tenant-root>` and have the existing catalog/database "
            "repaired before retrying."
        )
    finally:
        runtime.close_current_thread()


def main() -> int:
    try:
        if has_active_owner():
            print("يوجد بالفعل مدير نشط لمكتب؛ لا يلزم إجراء تهيئة. / An active firm owner already exists; no bootstrap action is needed.")
            return 0
    except BootstrapStateError as exc:
        print(
            f"تعذر متابعة التهيئة بأمان. / Bootstrap stopped safely: {exc}",
            file=sys.stderr,
        )
        return 2
    except Exception as exc:
        print(f"تعذر فحص قاعدة التحكم بأمان ({type(exc).__name__}). / Could not safely inspect the control plane ({type(exc).__name__}).", file=sys.stderr)
        return 2

    print("لم يتم العثور على مدير نشط؛ أنشئ المكتب ومديره الأول. / No active firm owner was found; create the first firm administrator.")
    firm_name = input("اسم المكتب / Firm name: ").strip()
    owner_name = input("اسم المدير / Owner name: ").strip()
    owner_email = input("البريد الإلكتروني / Owner email: ").strip()
    if not firm_name or not owner_name or not owner_email:
        print("اسم المكتب واسم المدير والبريد الإلكتروني مطلوبة. / Firm name, owner name, and owner email are all required.", file=sys.stderr)
        return 2

    command = build_init_command(sys.executable, firm_name, owner_name, owner_email)
    result = subprocess.run(command, check=False)
    return int(result.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
