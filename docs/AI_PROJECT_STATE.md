# AI Project State — Legal for Today

**Repository:** [legal_copilot_latest](https://github.com/abdelmalek384/legal_copilot_latest)  
**Checkpoint:** 2026-11-28; continuity docs merged as commit `2a16454c52e660156d9fe7c6634678c442706db6`.

## Direction
Controlled law-firm pilot. Fail-closed source trust, tenant isolation, security, and lawyer review are release-critical. Pilot is NOT READY.

## Current P0
- **Issue #1903:** implement exact-version source-match evidence retrieval only for the explicitly gated non-production test firm.
- Existing `migrations/legal_corpus/0005_source_match_evidence.sql` and `0006_source_match_evidence_use_rights_guard.sql`, plus `tools/source_match_evidence.py`, already store and read validated evidence. Missing integration is the corpus provenance adapter and candidate-search scope.
- Draft PR #1902 classifier is a prerequisite, not an end-to-end integration. Review its exact-head CI and prior blockers before dependency use.
- Preserve `verified=0`, pending review, false authenticity/status/amendment verification flags, no lawyer-approval event, and complete rights evidence. Do not activate Law 14/2025 without explicitly cleared reuse rights.

## Session accomplishments
- Restored `docs/AI_PROJECT_STATE.md`, `docs/AI_TASK_BOARD.md`, and `docs/verification/TEST_LEDGER.md`; PR #2048 merged, commit `2a16454`.
- Read back issue #1903, adapter, schema migrations, trust-tier helper, storage test, and status/trace references.
- Identified integration boundary: `citation_provenance()` returns registry-linked provenance but currently omits the full machine evidence package; test-mode search scope yields no candidates.
- No repository tests executed. No legal permissions, status, or real-source data altered.

## Next implementation action
Implement adapter exposure and candidate retrieval with synthetic evidence only, exact version/source binding and firm/environment/policy gate; test isolation and malformed/missing evidence. Current workspace cannot clone GitHub (DNS resolution failed), so source changes/test execution are blocked until a checkout/runtime is available. Do not claim implementation or tests passed.


## Session update — 2026-11-29 (draft PR #2051)
- Implemented the separate source-matched candidate query and retrieval helper on branch `issue-1903-source-matched-candidate-retrieval`, PR #2051.
- Retrieval is gated by the explicit non-production firm feature switch and policy-approval switch. Candidate rows require `verified=0`, `in_force=0`, pending source/lawyer review, unknown/under-review legal status, exact source/version evidence identity, all six rights-use records, date/hash checks, and no lawyer-approval/failure event. Retrieved hits must pass the existing `source_matched_unreviewed` classifier.
- Added synthetic candidate retrieval regressions and CI/security-matrix registration. No Law 14/2025 content is enabled.
- Local execution remains blocked: shallow Git clone failed with DNS/network resolution error. CI on exact head remains unconfirmed. A local standalone SQLite SQL sanity check returned one synthetic row (Python 3.13.5 / SQLite 3.46.1); this is query syntax/shape only, not the repository test suite or full application integration. No test pass or pilot acceptance is claimed.
- Main remains unchanged; PR #2051 is draft and unmerged.
