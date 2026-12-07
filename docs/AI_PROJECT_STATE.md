**Live checkpoint:** 2026-12-07. `main` compare target: `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; PR #2068 head: `235a1f1d61eb5c82c951d200c598866209534d44` (44 ahead / 3 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`). Latest exact-head focused CI run `47627787754`, job `146013119446`, passed 113/113 on Python 3.12.16; full UX, non-database UX and browser acceptance failed. PR remains draft/unmerged. Pilot NOT READY.

# AI Project State — Legal for Today

**Repository:** [legal_copilot_latest](https://github.com/abdelmalek384/legal_copilot_latest)  
**Checkpoint:** 2026-12-02. Current `main`: `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`.  
**Working branch:** `issue-1903-exact-version-retrieval-20261202` (latest code head `74747b08cd5f7d6b4126b7e95db67df5d1361853`; documentation-only CI record follows).  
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

- Separate P1 research UI PR #2069 is active at `7a027469ab81ca7e79910acce5c8fd6a8f5ba18d`: focused document-intelligence/research-inspector/answer-tier CI passed 96 tests; full UX contract remains failed (31 failures, 12 errors), non-database UX remains failed, and browser acceptance was still running at the latest check. The branch updates current navigation/matter selectors, focus behavior, accessible rating actions, and evidence-panel width; it does not change backend source-trust policy.

- Prior code-equivalent PR #2051 run: GitHub Actions run `46608482985`, focused job `142507272664`, source head `16dc4ef86ffadd576d890fbb94f36eb56ff19802`, Python 3.12.16. Four focused modules passed: 48 document-intelligence, 35 research-inspector, 13 answer-tier, and 15 candidate-retrieval tests (111 total). This is prior-branch evidence, not verification of new PR #2068 changes.
- On that same prior run, the full Tests job failed at the frontend UX/accessibility contract: 228 tests, 31 failures, 12 errors. Browser acceptance run `46608482966` failed: 21 tests, 2 failures, 6 errors, including missing research controls/Arabic UI text and lost focus while filtering. CodeQL run `46608482965` and dependency audit run `46608482975` passed on that prior code-equivalent head.
- Exact-head focused CI on PR #2068 code head `74747b08cd5f7d6b4126b7e95db67df5d1361853` passed in run `46845323646`, job `143336016929`, Python 3.12.16: 48 document intelligence + 35 research inspector + 13 answer-tier + 17 candidate retrieval = **113/113 passed**, exit 0. The later documentation-only PR head `ef40912a48ff65a668a8ebc37715d89ab6ce2721` independently reran the same focused job `143337906775` in run `46845882514`; it also passed 113/113. CodeQL run `46845882480` and dependency audit run `46845882500` passed on that documentation-only head.
- CI exposed and the branch fixed two integration defects before that pass. At head `44231818af5306dcd1950e2a0cf21c2a95a77c66`, 3/13 answer-tier tests failed because `ask()` dropped the exact hit version and registry identity before trust-tier classification; `app.py` now carries `document_version_id`, provenance version and source identity into the preflight record. At intermediate head `b1481e7d73ca8e2ea8192625b9280080347c1ec0`, candidate retrieval failed because the isolated `legal_corpus` profile has no `chunks.case_id` column; the query now inspects `PRAGMA table_info(chunks)` and applies the NULL matter filter only to combined schemas. The synthetic matter-exclusion test adds that optional column explicitly.
- On code head `74747b08cd5f7d6b4126b7e95db67df5d1361853`, full Tests job `143336017590` failed at frontend UX/accessibility (229 tests, 31 failures, 12 errors); Non-database safety job `143336011745` failed at the frontend Arabic/English UX contract; browser job `143336085059` failed (21 tests, 2 failures, 6 errors). On the documentation-only head, full Tests job `143337907310` and Non-database job `143337906609` failed at the same frontend UX contracts; browser job `143337905864` was still in progress at this checkpoint.
- PR #2050 was reviewed at merged source head `af9a9c3c50caf9435ead45305f43b81c40dc931f`: focused source-trust job `141287346344` passed 96 tests (48+35+13); CodeQL and dependency audit passed. Full Tests and Non-database jobs each failed at the frontend UX contract (226 tests, 29 failures, 12 errors); browser acceptance failed (21 tests, 2 failures, 6 errors). PR #2050 merge commit remains `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- Local checkout attempt `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` failed with exit 128: `Could not resolve host: github.com`. No local repository tests were executed.
- Local checkout attempt:
  `git clone --filter=blob:none --no-checkout https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest`
  failed with exit 128: `Could not resolve host: github.com`. No local repository tests were executed.

## Next actions

1. Resolve the remaining frontend UX/browser acceptance failures tracked separately in PR #2069; do not change source-trust policy to satisfy stale selectors.
2. Complete independent code review of PR #2068 and the owner-operated fictional-data Mac test requested in its thread; local clone/runtime is still DNS-blocked here.
3. Complete API/UI and tenant/corpus isolation acceptance, then independent security/legal review.
4. Keep PR #2068 draft/unmerged until full acceptance and review are complete.

## Progress

- #1903 is **86% draft implementation** (+4 percentage points): exact-head focused CI now passes 113 tests, but full UX/browser acceptance, local fictional-data pilot, and independent review remain outstanding.
- Whole-project readiness remains at the latest repository-recorded **76.8%** estimate (0.0 pp change); it has not been independently recalculated this checkpoint.
- Lawyer verification remains **0%**. Pilot remains **NOT READY**.


## 2026-12-03 continuation checkpoint

Re-read issue #1903, PR #2068, PR #2069, current main, and exact-head workflow associations. Main remains `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. PR #2068 remains open/draft at `b81999dbb65540537c301629ed7fbb01cc81e4b2`; its description records 113/113 focused Python 3.12.16 tests on the application-code head `74747b08cd5f7d6b4126b7e95db67df5d1361853`, with later documentation-only heads. Latest aggregate run `46847029679` concluded failure: full Tests and browser failed, while CodeQL and dependency audit passed. PR #2069 remains open/draft at `f6305e81bd43e82d968d010c907b1b3418be1e22`; latest browser run `46847304196` and Non-database run `46847304256` failed; CodeQL and dependency audit passed.

A fresh local clone again failed with exit 128 (`Could not resolve host: github.com`); no local tests were executed. No code change is safely justified without the checkout/test runtime in this run. Existing #1903 code remains subject to independent review, exact-head application test confirmation, UI/API isolation acceptance, and owner-operated fictional-data pilot. Do not treat prior-head focused CI as current-head evidence. Keep PRs draft/unmerged; no verified-corpus or production gate changed.


## 2026-12-04 exact-head CI checkpoint

- PR #2068 head `0e44c4c0c185c6178d38c1459497f3e5bb0a2bda`; issue #1903 remains open. PR #2068 remains open/draft/unmerged. PR #2051 is closed unmerged; PR #2069 remains open/draft.
- Exact-head workflow run `47066360052`: focused job `144114252015` succeeded on GitHub-hosted Ubuntu/Python 3.12.16. Commands recorded in the job: `PYTHONPATH=. python tests/test_document_intelligence.py` (48 passed), `PYTHONPATH=. python tests/test_research_inspector.py` (35 passed), `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` (13 passed), and `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` (17 passed): **113 passed** total, exit 0.
- Same-head CodeQL run `47066359616` and dependency audit `47066359726` passed. Full Tests run `47066360052` failed at frontend UX/accessibility contract: 229 tests, 31 failures, 12 errors. Non-database run `47066359815` failed at frontend Arabic/English UX contract. Browser run `47066359746` failed: 21 tests, 2 failures, 6 errors; one explicit failure is research-history filtering dropping focus from the search field (browser test line 808).
- No local checkout was acquired and no local tests were run. These are GitHub Actions results only. No application-code change was made in this checkpoint. #1903 remains 86% draft implementation; no percentage increase. Overall estimate remains 76.8% as previously recorded, not independently recalculated. Production and `verified_corpus` gates remain unchanged; pilot NOT READY.


## 2026-12-05 automation checkpoint — latest exact-head CI review

- Re-read issue #1903, PR #2068/#2069 and merged PR #2050. #1903 remains open; PR #2068 remains draft/open/unmerged at head `d32b6f6aa7deaa253db76efd189925a6611f117d`, based on main base SHA `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. PR #2069 remains draft/open/unmerged at `f6305e81bd43e82d968d010c907b1b3418be1e22`. PR #2050 is closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- Latest PR #2068 Actions runs for head `d32b6f6aa7deaa253db76efd189925a6611f117d`: focused source-trust job `144935310252` (run `47301920940`) passed 113/113 on Python 3.12.16; dependency audit job `144935310297` (run `47301920982`) passed; CodeQL Python, Bandit and JavaScript/TypeScript jobs `144935420035`, `144935420388`, `144935420555` (run `47301920973`) passed.
- The same exact-head full Tests job `144935310008` (run `47301920940`) failed in frontend UX/accessibility contract: 229 tests, 31 failures, 12 errors. Non-database job `144935309902` (run `47301920980`) failed with the same UX contract totals. Browser job `144935436668` (run `47301920967`) failed: 21 tests, 2 failures, 6 errors. The two browser assertion failures include research layout/evidence controls and focus retention while filtering history; six browser errors are Playwright 8–10 second locator/click/focus timeouts across accessibility smoke, CSV validation, owner workflow, navigation, visible accessible names and research inspector scope.
- Focused test commands from the job log: `PYTHONPATH=. python tests/test_document_intelligence.py` (48); `PYTHONPATH=. python tests/test_research_inspector.py` (35); `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` (13); `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` (17). Each command ended OK; aggregate job exit 0. Runner Python 3.12.16; `COPILOT_ENV=development`; `LEGAL_QUALIFIED_EGYPTIAN_COUNSEL_USER_IDS=42`.
- This is the latest CI run evidence for the exact PR head, not a new local run. No local checkout/test execution was performed. Candidate retrieval remains isolated to the gated test firm; no production or verified-corpus relaxation. Law 14/2025 remains ineligible pending source-specific rights clearance. #1903 implementation estimate remains 86%; no progress increase is justified by repeat focused CI or documentation changes. Pilot NOT READY.


## 2026-12-06 live repository reconciliation

- Live GitHub PR read-back: #2068 remains open/draft/unmerged; head `9250e793ff19065d1d16d9d6c26d519f30b762b4`, base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. PR #2069 remains open/draft/unmerged. PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- Compare `main...9250e793ff19065d1d16d9d6c26d519f30b762b4` reports current main/base commit `3373b935c126ea11d2b9123f924d11d19cdc41e9`, 40 commits ahead and 2 behind; merge base remains `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Branch requires synchronization before merge; no rebase/merge was attempted through file API.
- Re-read issue #1903 and current PR diff. The dedicated candidate query, exact version/source checks, permission/evidence gates, test-firm double gate, and synthetic retrieval test module are present. The current branch includes `case_id` schema introspection to handle separate legal-corpus profile and explicit exclusion when combined schema exposes matter links.
- PR body's latest detailed CI evidence refers to earlier code-equivalent/documentation heads, not current head `9250e793...`. Therefore no exact-current-head test pass is asserted in this checkpoint. Prior recorded 113/113 focused CI remains historical evidence only; full UX/browser acceptance remains failed as recorded below.
- No application-code changes or tests executed this checkpoint. Overall estimate remains repository-recorded 76.8%; #1903 estimate 86% is a provisional task estimate, not acceptance. Pilot NOT READY. No verified-corpus or production policy change; Law 14/2025 remains excluded pending explicit rights clearance.
