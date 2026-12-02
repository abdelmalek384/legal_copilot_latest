# AI-2 blocker record — 2 December 2026: offboarding preflight

## Addressed in this branch

- The local and S3 read-only offboarding CLIs previously used argparse errors or stderr-only diagnostics for configuration/runtime failures even when `--json` was requested.
- Automation could receive no JSON report and could not distinguish an incomplete preflight from a clean report with no findings.
- Error paths now produce a shared, explicit incomplete-report schema. Inventory counters are unknown (`null`), findings are marked incomplete, manual review is required, and purge authorization remains false.
- Provider exception messages and path details are not copied into JSON or stderr; only bounded error codes and exception class names are emitted.
- A successful technical preflight is marked `clear_for_policy_review`, never as deletion authorization.
- Invalid CLI arguments also produce the incomplete JSON contract when `--json` is present; non-JSON invocation retains standard argparse usage diagnostics.

## Still blocked

- Exact repository execution of `tests/test_firm_offboarding_preflight.py` and the full Python 3.12 regression suite.
- Browser/mobile and Arabic RTL / English LTR acceptance.
- Cross-firm tenant-isolation acceptance and independent security review.
- Live S3 bucket, KMS, IAM, versioning, conditional-delete and no-writer-window verification.
- Approved retention/export/deletion policy and witnessed synthetic-firm offboarding, restore, rollback and deletion-recovery drills.
- Production deployment and backup/restore acceptance.

No production storage was accessed or changed. No purge was performed. GitHub Actions are not used because runner billing is blocked.

## Follow-up invariant correction

- Completed-report normalization now forces production_purge_authorized=false and mutations_performed=0, regardless of producer-supplied values.
- A report is clear only when purge_preflight_clear is exactly boolean True and findings are empty; contradictory or empty-blocked reports remain blocked.
- Added regressions for contradictory producer fields and a blocked report with no finding.
- Copied-helper standard-library harness: 8/8 synthetic report-invariant, redaction, metadata-retention and truncation cases passed; this is not repository-test execution.
- Exact repository test execution remains blocked by the unavailable supported Python 3.12 checkout/runtime. No Actions or purge operations were used.

## Follow-up finding-output hardening

- Completed reports now omit arbitrary detail strings and noncanonical object IDs from JSON, retaining only typed and bounded fields.
- Output is capped at 200 findings with explicit total/returned counts and truncation metadata; truncated findings are not marked complete.
- Synthetic copied-helper harness covers redaction and truncation; exact repository tests remain unexecuted.
