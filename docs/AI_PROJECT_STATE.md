# AI Project State — Legal for Today

**Repository:** [legal_copilot_latest](https://github.com/abdelmalek384/legal_copilot_latest)  
**Checkpoint:** 2026-12-02. Current `main`: `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`.  
**Working branch:** `issue-1903-exact-version-retrieval-20261202` at `3ccef136a2fb6be15dbaac18169b74e86b04f4b9`.  
**PR:** [#2068](https://github.com/abdelmalek384/legal_copilot_latest/pull/2068), draft and unmerged.  
**Release status:** Pilot NOT READY.

## P0 — issue #1903: source-matched candidate retrieval

- PR #1902 (source-status classifier prerequisite) is merged at `aa4081bb36c2455858950274ff718627231c87b4`.
- Correction to older blocker notes: current `app.py` already has `citation_provenance(c, version_id)` loading `load_source_match_evidence(c, version_id, source_id)` from the exact registry row. The remaining main-branch gap was that `search(..., scope="firm_test_source_matched")` still returned no candidates.
- PR #2051 was closed unmerged on 2026-12-01. Its branch had diverged from current main (55 commits ahead, 129 behind); it was not reused or force-reset.
- New PR #2068 is based directly on current main (13 commits ahead, 0 behind at checkpoint). It adds a separate candidate query and dispatch for the test-only scope, explicitly excludes `chunks.case_id IS NOT NULL`, and validates exact registry/source/version identity before returning a candidate.
- Retrieval requires the latest version-bound evidence revision, all six permitted-use records, source/version permission evidence, matching publication/effective dates and original hash, independent-copy source/hash, complete article inventory, resolved differences against primary, and no lawyer-approval or failed-review event. The central permission-register and existing source-status checks remain mandatory.
- The answer trust-tier helper now requires the evidence packet's version ID to equal the hit/provenance version ID; when nested provenance is present, its source/version identity must also be complete and exact.
- Candidate hits remain `verified=false`, `in_force=false`, `applies_as_of=false`, with review pending. The `verified_corpus` query and production gates are unchanged. No Law 14/2025 text is activated and no reuse permission is inferred.

## Verification and blockers

- Prior code-equivalent PR #2051 run: GitHub Actions run `46608482985`, focused job `142507272664`, source head `16dc4ef86ffadd576d890fbb94f36eb56ff19802`, Python 3.12.16. Four focused modules passed: 48 document-intelligence, 35 research-inspector, 13 answer-tier, and 15 candidate-retrieval tests (111 total). This is prior-branch evidence, not verification of new PR #2068 changes.
- On that same prior run, the full Tests job failed at the frontend UX/accessibility contract: 228 tests, 31 failures, 12 errors. Browser acceptance run `46608482966` failed: 21 tests, 2 failures, 6 errors, including missing research controls/Arabic UI text and lost focus while filtering. CodeQL run `46608482965` and dependency audit run `46608482975` passed on that prior code-equivalent head.
- New PR #2068 head `3ccef136a2fb6be15dbaac18169b74e86b04f4b9` has not yet been tested. Exact-head CI is pending; do not count prior branch results as current-head acceptance.
- Local checkout attempt:
  `git clone --filter=blob:none --no-checkout https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest`
  failed with exit 128: `Could not resolve host: github.com`. No local repository tests were executed.

## Next actions

1. Obtain exact-head PR #2068 focused CI and review every failure before changing the code.
2. Execute the owner-operated fictional-data Mac test requested in the PR thread; do not substitute a synthetic SQL-only check for repository tests.
3. Complete API/UI and tenant-isolation acceptance, then independent security/legal review.
4. Keep PR #2068 draft/unmerged until exact-head tests, local pilot evidence, and review are complete.

## Progress

- #1903 remains **82% draft implementation**; no task-level increase is awarded until the new code is tested and reviewed.
- Whole-project readiness remains at the latest repository-recorded **76.8%** estimate; it has not been independently recalculated this checkpoint.
- Lawyer verification remains **0%**. Pilot remains **NOT READY**.
