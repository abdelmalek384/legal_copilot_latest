"""Conservative answer-level trust classification for legal research responses.

Pure policy helper. Call only with server-generated source records and claim
verification results; never pass model-authored evidence flags. This does not
replace research_inspector.source_status or the legal release gate.
"""
from __future__ import annotations

import os
import re
from collections.abc import Mapping, Sequence
from datetime import date
from urllib.parse import urlsplit

TIER_VERIFIED = "verified"
TIER_SOURCE_MATCHED = "source_matched"
TIER_UNREVIEWED = "unreviewed"


def firm_test_source_matched_enabled(firm_id: object, env: object = None) -> bool:
    """Allow source-matched answers only for one explicitly configured non-production test firm.

    The flag is opt-in, the firm ID must match exactly, and production is an
    unconditional deny even if the flag is accidentally set there.
    """
    values = os.environ if env is None else env
    if not isinstance(values, Mapping):
        return False
    environment_value = values.get("COPILOT_ENV", "")
    flag_value = values.get("LEGAL_FIRM_TEST_SOURCE_MATCHED", "")
    configured_value = values.get("LEGAL_FIRM_TEST_SOURCE_MATCHED_FIRM_ID", "")
    if not all(isinstance(value, str) for value in (environment_value, flag_value, configured_value)):
        return False
    environment = environment_value.strip().lower()
    if environment not in {"development", "dev", "test", "testing", "staging"}:
        return False
    if flag_value.strip() != "1":
        return False
    configured_firm = configured_value.strip()
    if not configured_firm.isascii() or not configured_firm.isdigit():
        return False
    if isinstance(firm_id, bool) or not isinstance(firm_id, (int, str)):
        return False
    if isinstance(firm_id, str) and (not firm_id.isascii() or not firm_id.isdigit()):
        return False
    try:
        requested_firm = int(firm_id)
        allowed_firm = int(configured_firm)
    except (TypeError, ValueError, OverflowError):
        return False
    # Compare canonical decimal identifiers, not merely their integer value:
    # accepting "042" as "42" violates the exact-firm allowlist boundary.
    if str(requested_firm) != (firm_id if isinstance(firm_id, str) else str(firm_id)):
        return False
    if str(allowed_firm) != configured_firm:
        return False
    return requested_firm > 0 and allowed_firm > 0 and requested_firm == allowed_firm

_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _valid_sha256(value: object) -> bool:
    return isinstance(value, str) and _SHA256_RE.fullmatch(value) is not None


def source_match_evidence_ready(source: Mapping) -> bool:
    """Require the complete technical evidence package proposed for this tier."""
    evidence = source.get("source_match_evidence")
    if not isinstance(evidence, Mapping):
        return False
    if evidence.get("validator_passed") is not True:
        return False
    if not _valid_sha256(evidence.get("original_capture_sha256")):
        return False
    independent_copy_sha256 = evidence.get("independent_copy_sha256")
    if not _valid_sha256(independent_copy_sha256):
        return False
    # A byte-identical hash cannot establish an independent copy, even when
    # the copy is attributed to a different source identifier.
    if independent_copy_sha256.lower() == evidence.get("original_capture_sha256").lower():
        return False
    source_id = source.get("source_id")
    packet_source_id = evidence.get("source_id")
    version_id = evidence.get("version_id")
    # The immutable packet must bind to the exact hit/provenance version too.
    # Accept the corpus hit field or the provenance adapter field, never an
    # absent, boolean, coerced, or conflicting identifier.
    hit_version_id = source.get("document_version_id")
    provenance_version_id = source.get("version_id")
    for candidate_version_id in (hit_version_id, provenance_version_id):
        if (candidate_version_id is not None
                and (isinstance(candidate_version_id, bool)
                     or not isinstance(candidate_version_id, int)
                     or candidate_version_id <= 0)):
            return False
    if hit_version_id is not None and provenance_version_id is not None:
        if hit_version_id != provenance_version_id:
            return False
    expected_version_id = (
        hit_version_id if hit_version_id is not None else provenance_version_id
    )
    nested_provenance = source.get("provenance")
    if nested_provenance is not None:
        if not isinstance(nested_provenance, Mapping):
            return False
        nested_source_id = nested_provenance.get("source_id")
        nested_version_id = nested_provenance.get("version_id")
        if nested_source_id != source_id:
            return False
        if (isinstance(nested_version_id, bool)
                or not isinstance(nested_version_id, int)
                or nested_version_id != expected_version_id):
            return False
    evidence_id = evidence.get("evidence_id")
    evidence_revision = evidence.get("evidence_revision")
    if (not isinstance(source_id, str) or not source_id.strip() or source_id != source_id.strip()
            or packet_source_id != source_id
            or isinstance(expected_version_id, bool) or not isinstance(expected_version_id, int)
            or expected_version_id <= 0 or isinstance(version_id, bool)
            or not isinstance(version_id, int) or version_id != expected_version_id
            or isinstance(evidence_id, bool) or not isinstance(evidence_id, int) or evidence_id <= 0
            or isinstance(evidence_revision, bool) or not isinstance(evidence_revision, int)
            or evidence_revision <= 0):
        return False
    independent_source_id = evidence.get("independent_copy_source_id")
    if (not isinstance(independent_source_id, str) or not independent_source_id.strip()
            or independent_source_id != independent_source_id.strip()
            or independent_source_id == source_id):
        return False
    parsed_dates = {}
    for field in ("publication_date", "effective_date"):
        value = evidence.get(field)
        try:
            parsed = date.fromisoformat(value) if isinstance(value, str) else None
        except ValueError:
            return False
        if parsed is None or parsed.isoformat() != value:
            return False
        parsed_dates[field] = parsed
    if parsed_dates["effective_date"] < parsed_dates["publication_date"]:
        return False
    rights_description = evidence.get("reuse_rights_evidence")
    if not isinstance(rights_description, str) or not rights_description.strip():
        return False
    rights_url = evidence.get("reuse_rights_evidence_url")
    if (not isinstance(rights_url, str) or not rights_url or rights_url != rights_url.strip()
            or "\\" in rights_url
            or any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in rights_url)):
        return False
    try:
        parsed_url = urlsplit(rights_url) if isinstance(rights_url, str) else None
        port = parsed_url.port if parsed_url else None
    except ValueError:
        return False
    if (parsed_url is None or parsed_url.scheme.lower() != "https"
            or not parsed_url.hostname or parsed_url.username is not None
            or parsed_url.password is not None or parsed_url.query or parsed_url.fragment
            or parsed_url.netloc.endswith(":") or (port is not None and not 1 <= port <= 65535)):
        return False
    approved_uses = evidence.get("approved_uses")
    required_uses = {
        "collection", "storage", "text_extraction", "indexing",
        "commercial_product_use", "excerpt_display",
    }
    if (not isinstance(approved_uses, list)
            or any(not isinstance(item, str) or item not in required_uses for item in approved_uses)
            or len(approved_uses) != len(set(approved_uses))
            or not required_uses.issubset(set(approved_uses))):
        return False
    required = (
        "article_inventory_complete",
        "differences_resolved_against_primary",
        "publication_and_effective_dates_verified",
        "reuse_rights_allowed",
    )
    return all(evidence.get(key) is True for key in required)


def firm_test_source_matched_policy_approved(env: object = None) -> bool:
    """Require a distinct explicit policy approval switch; fail closed on malformed env."""
    values = os.environ if env is None else env
    if not isinstance(values, Mapping):
        return False
    value = values.get("LEGAL_FIRM_TEST_SOURCE_MATCHED_POLICY_APPROVED", "")
    return isinstance(value, str) and value.strip() == "1"


# Backward-compatible private alias for earlier internal callers.
_source_matched_evidence_ready = source_match_evidence_ready


def classify_answer_trust_tier(
    sources: object,
    *,
    claims_supported: object,
    citations_complete: object,
    contradictory_sources: object = None,
    source_matched_policy_approved: object = False,
    source_matched_feature_enabled: object = False,
) -> dict:
    """Return a fail-closed answer tier and machine-readable reasons.

    Claim support and citation completeness must be backend verification
    results, not values copied from an LLM response. Source status must come
    from the backend's existing source-status inspector.

    The source-matched tier is unavailable unless both policy approval and an
    explicit feature enablement are supplied by trusted server configuration.
    This does not authorize enabling it in production.
    """
    if not isinstance(sources, Sequence) or isinstance(sources, (str, bytes)):
        return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["sources_invalid"]}
    if not sources:
        return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["sources_missing"]}

    normalized = []
    seen_source_ids = set()
    for source in sources:
        if not isinstance(source, Mapping):
            return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["source_record_invalid"]}
        source_id = source.get("source_id")
        if not isinstance(source_id, str) or not source_id.strip() or source_id != source_id.strip():
            return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["source_id_missing_or_malformed"]}
        if source_id in seen_source_ids:
            return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["duplicate_source_id"]}
        seen_source_ids.add(source_id)
        normalized.append(source)

    if claims_supported is not True:
        return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["claims_not_verified_supported"]}
    if citations_complete is not True:
        return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["citations_incomplete"]}
    if contradictory_sources is not False:
        return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["contradictory_sources_unresolved"]}

    statuses = [source.get("source_status") for source in normalized]
    if all(status == "verified_operative_text" for status in statuses):
        return {"trust_tier": TIER_VERIFIED, "reason_codes": []}

    if any(status == "verified_operative_text" for status in statuses):
        return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["mixed_source_statuses"]}

    if source_matched_policy_approved is not True:
        return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["source_matched_policy_not_approved"]}
    if source_matched_feature_enabled is not True:
        return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["source_matched_feature_disabled"]}

    if all(
        source.get("source_status") == "source_matched_unreviewed"
        and source_match_evidence_ready(source)
        for source in normalized
    ):
        return {"trust_tier": TIER_SOURCE_MATCHED, "reason_codes": ["not_lawyer_reviewed"]}

    return {"trust_tier": TIER_UNREVIEWED, "reason_codes": ["source_evidence_incomplete"]}
