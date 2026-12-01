#!/usr/bin/env python3
"""Create an isolated fictional demo firm using the reviewed manage.py CLI.

This helper is for a local development checkout only. It supplies the same
three-profile defaults as the Mac/Windows launchers, validates fictional
fixtures first, and never accepts a password on the command line.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
import re
from typing import Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FIRM_NAME = "Demo Firm — Fictional Pilot"
DEFAULT_OWNER_NAME = "Demo Owner"
DEFAULT_OWNER_EMAIL = "demo-owner@example.test"
# The script may be invoked by path, in which case sys.path[0] is scripts/.
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.fictional_demo_check import validate_fixtures  # noqa: E402


def build_environment(source: Mapping[str, str], *, root: Path = ROOT) -> dict[str, str]:
    """Return a safe local-development environment without mutating the caller."""
    env = dict(source)
    if env.get("COPILOT_DB"):
        raise ValueError("COPILOT_DB is set; the local demo helper refuses legacy shared-database mode.")
    environment = env.get("COPILOT_ENV", "development").strip().casefold() or "development"
    if environment != "development":
        raise ValueError("The fictional demo helper is restricted to COPILOT_ENV=development.")
    env["COPILOT_ENV"] = "development"

    defaults = {
        "COPILOT_CONTROL_DB": root / "data" / "control_plane.sqlite3",
        "COPILOT_TENANT_DB_ROOT": root / "data" / "tenants",
        "COPILOT_CORPUS_DB": root / "data" / "legal_corpus.sqlite3",
    }
    for key, default in defaults.items():
        if not env.get(key, "").strip():
            env[key] = str(default)
    resolved_paths = validate_database_paths(env, base_dir=root)
    for key, path in zip(("COPILOT_CONTROL_DB", "COPILOT_TENANT_DB_ROOT", "COPILOT_CORPUS_DB"), resolved_paths):
        env[key] = str(path)
    return env


def validate_database_paths(
    env: Mapping[str, str], *, base_dir: Path = ROOT
) -> tuple[Path, Path, Path]:
    """Reject overlapping profile locations before any database is initialized."""
    keys = ("COPILOT_CONTROL_DB", "COPILOT_TENANT_DB_ROOT", "COPILOT_CORPUS_DB")
    paths: list[Path] = []
    for key in keys:
        value = env.get(key, "").strip()
        if not value:
            raise ValueError(f"{key} must be configured.")
        raw = Path(value).expanduser()
        if not raw.is_absolute():
            raw = base_dir / raw
        if raw.is_symlink():
            raise ValueError(f"{key} must not point to a symlink.")
        paths.append(raw.resolve(strict=False))

    control, tenant_root, corpus = paths
    if control == corpus or control == tenant_root or corpus == tenant_root:
        raise ValueError("Control, tenant-root, and corpus paths must be distinct.")
    if (
        control.is_relative_to(tenant_root)
        or tenant_root.is_relative_to(control)
        or corpus.is_relative_to(tenant_root)
        or tenant_root.is_relative_to(corpus)
        or control.is_relative_to(corpus)
        or corpus.is_relative_to(control)
    ):
        raise ValueError("Control, tenant-root, and corpus paths must not overlap or contain one another.")
    return control, tenant_root, corpus


def validate_demo_identity(firm_name: str, owner_name: str, owner_email: str) -> tuple[str, str, str]:
    """Require a labelled firm identity and a reserved .test email domain."""
    firm = firm_name.strip()
    owner = owner_name.strip()
    email = owner_email.strip()
    if not firm or not owner:
        raise ValueError("Firm name and owner name are required.")
    if not re.fullmatch(
        r"[^@\s]+@(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+test",
        email,
        flags=re.IGNORECASE,
    ):
        raise ValueError("Demo owner email must use a valid reserved .test address (for example, demo-owner@example.test).")
    return firm, owner, email


def build_demo_command(
    python_executable: str,
    firm_name: str,
    owner_name: str,
    owner_email: str,
) -> list[str]:
    """Build a shell-free invocation; the existing CLI prompts for the password."""
    firm, owner, email = validate_demo_identity(firm_name, owner_name, owner_email)
    return [
        python_executable,
        "manage.py",
        "demo-firm",
        "create",
        "--firm-name",
        firm,
        "--owner-name",
        owner,
        "--owner-email",
        email,
    ]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--firm-name", default=DEFAULT_FIRM_NAME)
    parser.add_argument("--owner-name", default=DEFAULT_OWNER_NAME)
    parser.add_argument("--owner-email", default=DEFAULT_OWNER_EMAIL)
    args = parser.parse_args(argv)

    try:
        env = build_environment(os.environ)
        identity = validate_demo_identity(args.firm_name, args.owner_name, args.owner_email)
        validate_fixtures()
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Local demo setup refused: {exc}", file=sys.stderr)
        return 2

    print("Fictional fixture guard passed; no database was opened by the guard.")
    print("Using separate local profiles:")
    for key in ("COPILOT_CONTROL_DB", "COPILOT_TENANT_DB_ROOT", "COPILOT_CORPUS_DB"):
        print(f"  {key}={env[key]}")
    print("The demo owner password will be requested by a hidden interactive prompt.")

    command = build_demo_command(sys.executable, *identity)
    try:
        completed = subprocess.run(command, cwd=ROOT, env=env, check=False)
    except OSError as exc:
        print(f"Could not start the existing demo-firm CLI: {type(exc).__name__}", file=sys.stderr)
        return 2
    return int(completed.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
