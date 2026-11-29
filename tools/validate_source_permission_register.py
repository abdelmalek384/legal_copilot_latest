#!/usr/bin/env python3
"""Validate source-permission evidence and block unsupported rights claims."""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import stat
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "docs" / "source_permission_register.json"

COLLECTION_STATES = {
    "unknown",
    "not_allowed_without_explicit_exception_or_license",
    "allowed_limited",
    "allowed",
    "prohibited",
}
COMMERCIAL_STATES = {
    "unknown",
    "not_allowed_without_explicit_exception_or_license",
    "prior_written_permission_required_per_published_terms",
    "allowed_limited",
    "allowed",
    "prohibited",
}
REQUIRED = {
    "source_id", "authority", "source_page", "material_types", "access_status",
    "collection_permission", "commercial_reuse_permission", "required_next_action",
}
SOURCE_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}\Z", re.ASCII)

EXPLICIT_PERMISSION_STATES = {"allowed", "allowed_limited", "prohibited",
                              "not_allowed_without_explicit_exception_or_license",
                              "prior_written_permission_required_per_published_terms"}

# Optional locator fields are still security-sensitive URLs and must obey the
# same no-credentials/no-fragments/no-signed-query contract as source_page.
OPTIONAL_URL_FIELDS = (
    "file_url", "item_page_url", "repository_homepage_url", "official_pdf_url",
)


def _https_url(value: object) -> bool:
    if (not isinstance(value, str) or not value or value != value.strip()
            or "\\" in value or "#" in value or any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value)):
        return False
    try:
        parsed = urlparse(value)
        port = parsed.port
        sensitive_query_keys = {
            "token", "access_token", "auth", "authorization", "password", "secret",
            "signature", "sig", "api_key", "apikey", "session", "sessionid",
            "credential", "api-key", "auth_token", "session_token",
            "awsaccesskeyid", "googleaccessid", "key-pair-id",
            "x-amz-signature", "x-amz-credential", "x-amz-security-token",
            "x-amz-algorithm", "x-amz-date", "x-amz-expires", "x-amz-signedheaders",
            "x-goog-signature", "x-goog-credential", "x-goog-algorithm",
            "x-goog-date", "x-goog-expires", "x-goog-signedheaders",
        }
        query_keys = {key.casefold() for key, _ in parse_qsl(parsed.query, keep_blank_values=True)}
        return (
            parsed.scheme.lower() == "https"
            and bool(parsed.hostname)
            and (port is None or 1 <= port <= 65535)
            and parsed.username is None
            and parsed.password is None
            and not parsed.netloc.endswith(":")
            and not parsed.fragment
            and not (query_keys & sensitive_query_keys)
            and not any(ord(char) < 32 for char in value)
        )
    except ValueError:
        return False


def _valid_review_date(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = dt.date.fromisoformat(value)
    except ValueError:
        return False
    # Reviewers may record the local Cairo date while GitHub-hosted CI still
    # runs on the previous UTC date. Allow only that one-day timezone skew;
    # genuinely future-dated evidence remains invalid.
    return parsed.isoformat() == value and parsed <= dt.date.today() + dt.timedelta(days=1)


def _is_one_of(value: object, choices: set[str]) -> bool:
    """Validate JSON enum values without hashing malformed lists or objects."""
    return isinstance(value, str) and value in choices


def _reject_duplicate_json_keys(pairs):
    """Reject ambiguous permission claims at every nesting depth."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key in source permission register: {key}")
        result[key] = value
    return result


def read_regular_file(path: Path, *, max_bytes: int = 16 * 1024 * 1024) -> bytes:
    """Read the source-rights register from one bounded stable file descriptor."""
    path = Path(path)
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise OSError("source permission register must be a regular file")
    if before.st_size > max_bytes:
        raise OSError("source permission register exceeds the size limit")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    with os.fdopen(descriptor, "rb") as stream:
        opened = os.fstat(stream.fileno())
        if not stat.S_ISREG(opened.st_mode) or (before.st_dev, before.st_ino) != (opened.st_dev, opened.st_ino):
            raise OSError("source permission register changed while opening")
        data = stream.read(max_bytes + 1)
        after = os.fstat(stream.fileno())
        current = path.lstat()
        if len(data) > max_bytes or len(data) != after.st_size:
            raise OSError("source permission register changed size or exceeds the size limit")
        if (opened.st_dev, opened.st_ino) != (after.st_dev, after.st_ino) or (opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns) or (current.st_dev, current.st_ino) != (opened.st_dev, opened.st_ino):
            raise OSError("source permission register changed while being read")
    return data

def load_register(path: Path = REGISTER) -> object:
    """Load the canonical register without accepting ambiguous duplicate keys."""
    return json.loads(
        read_regular_file(path),
        object_pairs_hook=_reject_duplicate_json_keys,
    )


def validate(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict) or not isinstance(data.get("sources"), list):
        return ["root must contain a sources list"]
    if data.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'")
    if not _valid_review_date(data.get("assessment_date")):
        errors.append("assessment_date must be a valid ISO date no later than today")

    seen: set[str] = set()
    for i, source in enumerate(data["sources"]):
        label = f"sources[{i}]"
        if not isinstance(source, dict):
            errors.append(f"{label} must be an object")
            continue
        missing = REQUIRED - source.keys()
        if missing:
            errors.append(f"{label} missing fields: {', '.join(sorted(missing))}")

        sid = source.get("source_id")
        if not isinstance(sid, str) or not sid:
            errors.append(f"{label}.source_id must be a 1-128 character ASCII identifier using letters, digits, dot, underscore, or hyphen")
        elif not SOURCE_ID_PATTERN.fullmatch(sid):
            errors.append(f"{label}.source_id must be a 1-128 character ASCII identifier using letters, digits, dot, underscore, or hyphen")
        elif sid in seen:
            errors.append(f"duplicate source_id: {sid}")
        else:
            seen.add(sid)

        if not isinstance(source.get("authority"), str) or not source.get("authority", "").strip():
            errors.append(f"{label}.authority must be a non-empty string")
        if not _https_url(source.get("source_page")):
            errors.append(f"{label}.source_page must be an HTTPS URL without credentials")
        if "related_source_pages" in source:
            related_pages = source.get("related_source_pages")
            if not isinstance(related_pages, list) or any(not _https_url(item) for item in related_pages):
                errors.append(f"{label}.related_source_pages must be a list of clean HTTPS URLs")
        for field in OPTIONAL_URL_FIELDS:
            if field in source and source[field] is not None and not _https_url(source[field]):
                errors.append(f"{label}.{field} must be a clean HTTPS URL or null")
        if "secondary_metadata_lead" in source:
            lead = source["secondary_metadata_lead"]
            if (not isinstance(lead, dict) or not isinstance(lead.get("url"), str)
                    or not _https_url(lead.get("url"))
                    or not isinstance(lead.get("summary"), str) or not lead.get("summary", "").strip()):
                errors.append(f"{label}.secondary_metadata_lead must contain a clean HTTPS url and non-empty summary")
        if "terms_url" in source and source["terms_url"] is not None and not _https_url(source["terms_url"]):
            errors.append(f"{label}.terms_url must be an HTTPS URL or null")
        for field in ("permission_evidence_url", "commercial_reuse_evidence_url"):
            if source.get(field) is not None and not _https_url(source.get(field)):
                errors.append(f"{label}.{field} must be an HTTPS URL without credentials or null")
        if _is_one_of(source.get("collection_permission"), {"allowed", "allowed_limited"}):
            if not _https_url(source.get("permission_evidence_url")):
                errors.append(f"{label} allowed collection requires permission_evidence_url linking to inspectable rights evidence")

        material_types = source.get("material_types")
        if not isinstance(material_types, list) or not material_types or any(
            not isinstance(item, str) or not item.strip() for item in material_types
        ):
            errors.append(f"{label}.material_types must be a non-empty list of strings")

        collection = source.get("collection_permission")
        commercial = source.get("commercial_reuse_permission")
        if not _is_one_of(collection, COLLECTION_STATES):
            errors.append(f"{label}.collection_permission has unsupported value")
        if not _is_one_of(commercial, COMMERCIAL_STATES):
            errors.append(f"{label}.commercial_reuse_permission has unsupported value")
        if _is_one_of(commercial, {"allowed", "allowed_limited"}):
            commercial_evidence = source.get("commercial_reuse_evidence")
            if not isinstance(commercial_evidence, str) or not commercial_evidence.strip():
                errors.append(f"{label} commercial reuse permission requires separate commercial_reuse_evidence")
            if not _valid_review_date(source.get("commercial_terms_checked_on")):
                errors.append(f"{label} commercial reuse permission requires a valid commercial_terms_checked_on date")
            if not _https_url(source.get("commercial_reuse_evidence_url")):
                errors.append(f"{label} allowed commercial reuse requires commercial_reuse_evidence_url linking to separate inspectable rights evidence")

        checked_on = source.get("terms_checked_on")
        evidence = source.get("permission_evidence")
        explicit_claim = _is_one_of(collection, EXPLICIT_PERMISSION_STATES) or _is_one_of(commercial, EXPLICIT_PERMISSION_STATES)
        if explicit_claim:
            if not isinstance(evidence, str) or not evidence.strip():
                errors.append(f"{label} records an explicit permission/restriction state without permission_evidence")
            if not _valid_review_date(checked_on):
                errors.append(f"{label} records an explicit permission/restriction state without a valid terms_checked_on date")
        elif checked_on is not None and not _valid_review_date(checked_on):
            errors.append(f"{label}.terms_checked_on must be a valid ISO date or null")

        if source.get("access_status") is not None and (
            not isinstance(source.get("access_status"), str) or not source.get("access_status", "").strip()
        ):
            errors.append(f"{label}.access_status must be a non-empty string")
        if not isinstance(source.get("required_next_action"), str) or not source.get("required_next_action", "").strip():
            errors.append(f"{label}.required_next_action must be a non-empty string")

    if not data["sources"]:
        errors.append("sources must not be empty")
    return errors


if __name__ == "__main__":
    try:
        data = load_register()
    except (OSError, UnicodeError, ValueError) as exc:
        raise SystemExit(f"Source permission register could not be read: {exc}") from exc
    errors = validate(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)
    print(f"Source permission register valid: {len(data['sources'])} source records; no permission is inferred.")
