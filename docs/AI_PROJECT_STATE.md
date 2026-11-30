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
Verify exact-head CI for PR #2051 and fix any test failures; then review the integration boundary, isolation regressions, and source-status/answer hand-off. Current workspace cannot clone GitHub (DNS resolution failed), so full repository test execution is blocked. Do not claim unexecuted tests passed.


## Session update — 2026-11-29 (draft PR #2051)
- Implemented the separate source-matched candidate query and retrieval helper on branch `issue-1903-source-matched-candidate-retrieval`, PR #2051.
- Retrieval is gated by the explicit non-production firm feature switch and policy-approval switch. Candidate rows require `verified=0`, `in_force=0`, pending source/lawyer review, unknown/under-review legal status, exact source/version evidence identity, all six rights-use records, date/hash checks, and no lawyer-approval/failure event. Retrieved hits must pass the existing `source_matched_unreviewed` classifier.
- Added synthetic candidate retrieval regressions and CI/security-matrix registration. No Law 14/2025 content is enabled.
- Local execution remains blocked: shallow Git clone failed with DNS/network resolution error. CI on exact head remains unconfirmed. A local standalone SQLite SQL sanity check returned one synthetic row (Python 3.13.5 / SQLite 3.46.1); this is query syntax/shape only, not the repository test suite or full application integration. No test pass or pilot acceptance is claimed.
- Main remains unchanged; PR #2051 is draft and unmerged.


## Session update — 2026-11-30
- Main read-back after PR #2050 merge: merge commit `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; current main HEAD commit `41f0306b7f344148a608570fdddd3144dc910c6b`; the app-file content SHA is `511d5a7b86c240cca2fd455a300e96c725567800`. No main write was made in this session.
- PR #2051 code head is `ccf6ff4534ba6f7a58e744a70fdb3cecff724fbf`; its documentation-update head was `1fc260ec56e0f27f972ddc02107ca01a3abd7794`. Added public `search()` routing coverage for shared/separate runtime dispatch, matter-scope refusal, exact registry-date binding, a latest rights-denied evidence revision, and source-ID mismatch. Repaired an earlier regression test to respect append-only approved-use records by inserting a new revision rather than deleting rows.
- Latest completed CI evidence is on superseded head `b597323b184757075c8b4154402b420c563112a1`: the focused retrieval module ran 11 tests with 1 error caused by that test's attempted delete of an append-only approved-use row; the test was repaired in later commits. Frontend UX contract remained failing (227 tests, 31 failures, 12 errors). Dependency audit passed; browser and CodeQL jobs were cancelled after the branch advanced.
- Exact-head workflow evidence for `ccf6ff4534ba6f7a58e744a70fdb3cecff724fbf` is not visible yet. Local checkout remains blocked by DNS resolution. No test pass, legal activation, or pilot acceptance is claimed.
- The repository's latest recorded whole-project estimate remains 76.8% in `docs/STATUS.md`; the earlier conversational 66% estimate was provisional and not a repository-calculated metric. No readiness increase is awarded.


## 2026-11-30 focused CI acceptance update
- Exact PR head read-back `4485adc60696d0e226eb6cee36a1b81ad198bc78` (code/test commit `ccf6ff4534ba6f7a58e744a70fdb3cecff724fbf`) passed the focused source-trust job: `tests/test_research_inspector.py` 35 tests, `tests/test_firm_test_source_matched_mode.py` 13 tests, and `tests/test_source_matched_candidate_retrieval.py` 13 tests, all OK (Python 3.12.16; GitHub Actions).
- CodeQL/Bandit jobs and dependency audit passed. Browser acceptance remains failing: 21 tests, 2 failures and 6 errors. The frontend UX contract fails in both test and non-database jobs: 227 tests, 31 failures and 12 errors.
- #1903 draft implementation estimate is revised to **80%** following focused exact-head test evidence; full UX/browser acceptance, independent review and staging/legal acceptance remain outstanding. Whole-project readiness remains **76.8%** (latest repository-recorded estimate; not independently revalidated), with no overall increase.
- PR #2051 remains draft and unmerged; no main code changes or Law 14/2025 activation.
