# AI-2 manual progress — 2 December 2026: offboarding preflight JSON failure contract

## Scope and implementation

Hardened both existing read-only firm-offboarding preflight CLIs without changing the offboarding policy, authorization model, legal content, retrieval architecture, or physical purge behavior.

- Added a shared report contract in `tools/offboarding_preflight_report.py`.
- Local preflight now emits a structured error report for missing configuration and any handled runtime/preflight exception when `--json` is requested.
- S3 preflight now emits the same contract for backend mismatch, incomplete bucket/region/KMS configuration, missing AWS SDK, and handled runtime/preflight exceptions.
- Incomplete reports explicitly set `status=error`, `report_complete=false`, `findings_complete=false`, `manual_review_required=true`, and `purge_preflight_clear=false`.
- All inventory/status counters remain `null` when the preflight cannot prove them. An empty partial findings list is not presented as a clean inventory.
- Error JSON contains only a bounded error code and exception class, not provider exception text, local paths, credentials, or request details. JSON goes to stdout; a bounded diagnostic goes to stderr.
- Completed reports are explicitly marked `clear_for_policy_review` or `blocked`, with complete findings. Manual policy review remains required even for a technically clear report; `production_purge_authorized` remains false and no mutation is performed.
- Added ten regression tests to the already registered `tests/test_firm_offboarding_preflight.py` module for local configuration/runtime failures, S3 backend/configuration/SDK/runtime failures, and completed-report semantics.

## Files changed

- `tools/offboarding_preflight_report.py` (new)
- `tools/firm_offboarding_preflight.py`
- `tools/firm_offboarding_s3_preflight.py`
- `tests/test_firm_offboarding_preflight.py`
- `docs/AI2_manual_progress_2026-12-02_offboarding_preflight_json.md` (this file)
- `docs/AI2_blockers_2026-12-02_offboarding_preflight_json.md`

## Validation boundary

- Read-back of all six changed files from the dedicated branch confirmed the expected helper, both CLI integrations, seven regression methods, and both dated documents.
- A focused standard-library Python harness exercised seven error-report scenarios (local invalid arguments, configuration and runtime; S3 invalid arguments, backend mismatch, configuration, missing SDK and runtime) plus the completed clear/blocked report contract: **all passed**. The harness used synthetic identifiers and stdout/stderr capture; it exercised the shared report-helper logic, not the repository CLI modules.
- The exact repository test module, complete suite, security matrix, browser/mobile tests, live AWS/KMS/IAM checks, physical deletion, backup/restore, and witnessed offboarding drills were not executed.
- GitHub Actions were not used. The supported Python 3.12 repository checkout/runtime remains unavailable; no clone or dependency-install retry was attempted.

## Eight-workstream estimates

These are carried forward from the previous AI-2 execution report, not test-pass rates. This narrow operator-reporting change does not justify increasing a broader workstream before repository acceptance. The repository's main `docs/STATUS.md` also contains a separate seven-workstream AI-2 estimate (72.7%); its categories and denominator differ, so it is not blended into this eight-workstream continuity table.

| Workstream | Previous | Current | Delta |
|---|---:|---:|---:|
| Backend / existing workflows | 90.0% | 90.0% | 0.0 pp |
| Frontend / usability | 95.0% | 95.0% | 0.0 pp |
| Mobile / Arabic-English UI | 83.0% | 83.0% | 0.0 pp |
| Security / tenant isolation | 85.1% | 85.1% | 0.0 pp |
| Documents / file handling | 99.1% | 99.1% | 0.0 pp |
| Deployment / backup / recovery | 47.1% | 47.1% | 0.0 pp |
| Local testing / regression readiness | 12.0% | 12.0% | 0.0 pp |
| Overall AI-2 | 76.4% | 76.4% | 0.0 pp |

## Readiness

Pilot remains **NOT READY**. This change improves the operator evidence contract only. It does not authorize offboarding or purge and does not satisfy tenant-isolation, bilingual/browser, local regression, live storage, deployment, backup/restore, or independent-review acceptance.

## Follow-up source-review correction — read-only report invariants

A focused review found that the completed-report normalizer trusted the producer's production_purge_authorized and mutations_performed fields, and could label a contradictory report clear. The helper now unconditionally forces purge authorization false and mutation count zero, accepts a clear result only for exact boolean True with an empty findings list, and adds a blocking finding when a report says blocked but supplies no findings. Two regressions cover contradictory producer fields and the empty-blocked case.

This is a contract-hardening correction to the same read-only preflight change; it does not change offboarding policy or execute purge. A standard-library harness against copied helper logic passed 5/5 synthetic cases: valid clear report; contradictory clear plus findings; blocked report with empty findings; truthy non-boolean clear value; and malformed findings shape. The repository test module remains unexecuted.

## Follow-up report privacy and size bound

Completed offboarding reports now retain only typed, bounded finding fields: safe finding codes, positive firm IDs, canonical opaque object IDs, nonnegative counts, enumerated S3 versioning status, and bounded exception class names. Arbitrary detail strings and noncanonical object IDs are omitted so unexpected filesystem names or path-like metadata are not echoed into operator JSON. The report returns at most 200 findings and exposes total/returned counts plus an explicit truncation flag; truncated findings are not marked complete and the report remains blocked.

Added two regression methods covering synthetic path/identifier redaction and a 201-finding truncation case. The copied-helper harness passed 8/8 synthetic cases covering report invariants, redaction, typed metadata retention, and the 200-finding cap. Exact repository tests remain unexecuted.
A follow-up review also made the finding sanitizer type-check S3 versioning status before set membership and marks synthesized fallback findings as incomplete. The synthetic harness includes a malformed mapping value to guard against TypeError in the reporting path.
