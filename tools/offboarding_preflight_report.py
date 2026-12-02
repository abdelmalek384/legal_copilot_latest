"""Shared, fail-closed JSON contract for read-only firm offboarding preflights."""
from __future__ import annotations

import json
import sys


def incomplete_offboarding_report(
    *,
    firm_id: int,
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
    """Mark a fully collected report while preserving the policy-review boundary."""
    payload = dict(report)
    is_clear = bool(payload.get("purge_preflight_clear"))
    payload.update(
        {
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
    firm_id: int,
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
