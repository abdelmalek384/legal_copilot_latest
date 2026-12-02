"""Shared, fail-closed JSON contract for read-only firm offboarding preflights."""
from __future__ import annotations

import argparse
import json
import sys


class OffboardingArgumentParser(argparse.ArgumentParser):
    """Emit the same incomplete JSON contract for argument errors when requested."""

    def __init__(self, *args, storage_backend: str, command_name: str, **kwargs):
        self.storage_backend = storage_backend
        self.command_name = command_name
        super().__init__(*args, **kwargs)

    def error(self, message: str) -> None:
        if "--json" in sys.argv[1:]:
            emit_offboarding_error(
                firm_id=None,
                storage_backend=self.storage_backend,
                error_code="invalid_arguments",
                error_type="ArgumentError",
                json_output=True,
                command_name=self.command_name,
            )
            raise SystemExit(2)
        super().error(message)


def incomplete_offboarding_report(
    *,
    firm_id: int | None,
    storage_backend: str,
    error_code: str,
    error_type: str,
) -> dict:
    """Return a bounded error report without implying that inventory completed."""
    return {
        "status": "error",
        "report_complete": False,
        "findings_complete": False,
        "manual_review_required": True,
        "firm_id": firm_id,
        "firm_status": None,
        "catalog_status": None,
        "active_memberships": None,
        "active_invitations": None,
        "original_object_count": None,
        "purged_tombstone_count": None,
        "storage_backend": storage_backend,
        "s3_bucket_versioning_status": None,
        "production_purge_authorized": False,
        "active_legal_hold_count": None,
        "pending_deletion_request_count": None,
        "inflight_purge_count": None,
        "findings": [
            {"code": "offboarding_preflight_incomplete", "error_type": error_type}
        ],
        "purge_preflight_clear": False,
        "mutations_performed": 0,
        "error_code": error_code,
        "warning": (
            "The offboarding preflight did not complete. Stop and require manual review; "
            "do not infer a clean inventory or authorize retention/deletion actions."
        ),
    }


def complete_offboarding_report(report: dict) -> dict:
    """Normalize a completed report without ever authorizing or performing purge."""
    payload = dict(report)
    findings = payload.get("findings")
    if not isinstance(findings, list):
        findings = [{"code": "offboarding_preflight_report_invalid"}]
        payload["findings"] = findings

    # A report is clear only when the producer supplied the exact boolean True
    # and there are no blocking findings. Truthy strings/integers and contradictory
    # findings must never be promoted to a clear result.
    is_clear = payload.get("purge_preflight_clear") is True and not findings
    if not is_clear and not findings:
        findings = [{"code": "offboarding_preflight_blocked_without_finding"}]
        payload["findings"] = findings

    payload.update(
        {
            "purge_preflight_clear": is_clear,
            "production_purge_authorized": False,
            "mutations_performed": 0,
            "status": "clear_for_policy_review" if is_clear else "blocked",
            "report_complete": True,
            "findings_complete": True,
            # Even a clear technical preflight is not legal or operational approval.
            "manual_review_required": True,
        }
    )
    return payload

def emit_offboarding_error(
    *,
    firm_id: int | None,
    storage_backend: str,
    error_code: str,
    error_type: str,
    json_output: bool,
    command_name: str,
) -> int:
    """Emit a generic diagnostic and, when requested, an incomplete JSON report."""
    payload = incomplete_offboarding_report(
        firm_id=firm_id,
        storage_backend=storage_backend,
        error_code=error_code,
        error_type=error_type,
    )
    if json_output:
        print(json.dumps(payload, sort_keys=True))
    print(
        f"{command_name} could not safely complete: {error_code} ({error_type})",
        file=sys.stderr,
    )
    return 2
