"""Shared, fail-closed JSON contract for read-only firm offboarding preflights."""
from __future__ import annotations

import argparse
import json
import re
import sys


_MAX_OFFBOARDING_FINDINGS = 200
_SAFE_FINDING_CODE = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
_SAFE_OBJECT_ID = re.compile(r"^[0-9a-f]{32}$")
_SAFE_EXCEPTION_TYPE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,63}$")
_ALLOWED_VERSIONING_STATUS = {"Enabled", "Suspended", "Disabled"}


def _safe_offboarding_finding(item: object) -> dict:
    """Keep only bounded, typed identifiers; never echo paths or arbitrary detail text."""
    if not isinstance(item, dict):
        return {"code": "offboarding_finding_invalid"}

    raw_code = item.get("code")
    code = raw_code if isinstance(raw_code, str) and _SAFE_FINDING_CODE.fullmatch(raw_code) else "offboarding_finding_invalid"
    finding = {"code": code}

    firm_id = item.get("firm_id")
    if isinstance(firm_id, int) and not isinstance(firm_id, bool) and firm_id > 0:
        finding["firm_id"] = firm_id

    object_id = item.get("object_id")
    if isinstance(object_id, str) and _SAFE_OBJECT_ID.fullmatch(object_id):
        finding["object_id"] = object_id

    count = item.get("count")
    if isinstance(count, int) and not isinstance(count, bool) and count >= 0:
        finding["count"] = count

    versioning_status = item.get("versioning_status")
    if isinstance(versioning_status, str) and versioning_status in _ALLOWED_VERSIONING_STATUS:
        finding["versioning_status"] = versioning_status

    error_type = item.get("error_type")
    if isinstance(error_type, str) and _SAFE_EXCEPTION_TYPE.fullmatch(error_type):
        finding["error_type"] = error_type
    elif code == "object_reconciliation_failed":
        detail = item.get("detail")
        if isinstance(detail, str) and _SAFE_EXCEPTION_TYPE.fullmatch(detail):
            finding["error_type"] = detail

    return finding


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
    """Normalize a bounded report without ever authorizing or performing purge."""
    payload = dict(report)
    raw_findings = payload.get("findings")
    findings_valid = isinstance(raw_findings, list)
    findings_synthesized = False
    if findings_valid:
        total_findings = len(raw_findings)
        findings = [
            _safe_offboarding_finding(item)
            for item in raw_findings[:_MAX_OFFBOARDING_FINDINGS]
        ]
    else:
        findings_synthesized = True
        total_findings = 1
        findings = [{"code": "offboarding_preflight_report_invalid"}]

    truncated = findings_valid and total_findings > _MAX_OFFBOARDING_FINDINGS
    required_counts = (
        "active_memberships", "active_invitations", "original_object_count",
        "purged_tombstone_count", "active_legal_hold_count",
        "pending_deletion_request_count", "inflight_purge_count",
    )
    counts_are_complete = all(
        isinstance(payload.get(key), int)
        and not isinstance(payload.get(key), bool)
        and payload[key] >= 0
        for key in required_counts
    )
    identity_and_status_are_complete = (
        isinstance(payload.get("firm_id"), int)
        and not isinstance(payload.get("firm_id"), bool)
        and payload["firm_id"] > 0
        and payload.get("firm_status") == "disabled"
        and payload.get("catalog_status") == "disabled"
        and isinstance(payload.get("storage_backend"), str)
        and payload["storage_backend"] in {"local", "s3"}
    )
    versioning_status = payload.get("s3_bucket_versioning_status")
    storage_backend = payload.get("storage_backend")
    versioning_is_safe = (
        isinstance(versioning_status, str) and versioning_status == "Disabled"
        if storage_backend == "s3"
        else storage_backend == "local" and versioning_status is None
    )
    read_only_invariants_hold = (
        payload.get("production_purge_authorized") is False
        and payload.get("mutations_performed") == 0
        and type(payload.get("mutations_performed")) is int
    )
    report_schema_complete = (
        counts_are_complete and identity_and_status_are_complete
        and versioning_is_safe and read_only_invariants_hold
    )
    is_clear = (
        findings_valid
        and payload.get("purge_preflight_clear") is True
        and total_findings == 0
        and report_schema_complete
    )
    if not is_clear and not findings:
        findings_synthesized = True
        code = (
            "offboarding_preflight_report_incomplete"
            if payload.get("purge_preflight_clear") is True
            else "offboarding_preflight_blocked_without_finding"
        )
        findings = [{"code": code}]
        total_findings = 1

    payload.update(
        {
            "findings": findings,
            "findings_total_count": total_findings,
            "findings_returned_count": len(findings),
            "findings_truncated": truncated,
            "purge_preflight_clear": is_clear,
            "production_purge_authorized": False,
            "mutations_performed": 0,
            "status": "clear_for_policy_review" if is_clear else "blocked",
            "report_complete": True,
            "findings_complete": findings_valid and not truncated and not findings_synthesized,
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
