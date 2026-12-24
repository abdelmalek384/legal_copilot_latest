**Additional CI triage — 2026-12-24.** On prior PR head `e63add080ab151b89c46e61e3b249d7637fac9ee`, run `51284979708`: focused job `158421589599` passed the first three modules (48, 35, 13) but candidate retrieval failed only because the synthetic conflicting-source row was blocked by the schema's write-time integrity trigger; this fixture is corrected in commit `d2b80d69200aa69bcbbe752eb6fb6af549b55380`, with exact-head CI pending. Aggregate job `158421588855` failed responsive workspace layout step 14. Dependency audit job `158421587840` found `pypdf==7.1.0`, `CVE-2026-150312`, fixed in `7.2.0` (audit exit 1). Non-database job `158421587581` failed deployment-preflight test because its fixture omitted `COPILOT_IDENTITY_RATE_LIMIT_KEY` (required non-placeholder secret >=32 bytes). Browser job `158421588032` failed: 21 tests, 5 failures, 10 errors. CodeQL run `51284979675` passed. Corrected head's workflows are running under runs `51548973989`, `51548973863`, `51548974042`, `51548973890`, and `51548973880`; no outcome yet. Local `git ls-remote` exit 128 due DNS failure. No local tests.

---

**2026-12-24 follow-up:** The first hosted run for the new regression, run `51548783886`, focused job `159315386794`, passed the first three modules (48 + 35 + 13) but candidate retrieval errored in `test_latest_mismatched_source_revision_supersedes_older_packet`: SQLite's source/version integrity trigger rejected the intentionally conflicting fixture (`IntegrityError: source-match evidence does not match exact source/version`). The regression setup is now corrected to drop only the write-time evidence-table triggers in its isolated in-memory synthetic database, simulating an imported legacy corpus; no production schema or runtime trigger is changed. Test correction commit: `d2b80d69200aa69bcbbe752eb6fb6af549b55380`. Adapter change commit: `0b7d4ebf3a583a17f91933296a7b6bf31a651215`. **Corrected regression has not yet been executed.** Current branch head after this test correction is expected to be verified from GitHub before reporting. The previous run's responsive workspace layout step 14 also failed; CodeQL passed, while dependency audit, non-database and browser workflows failed/cancelled. Do not treat those as resolved.

---

**Live checkpoint — 2026-12-24.** PR #2068 head before this documentation series contains application/test commits `0b7d4ebf3a583a17f91933296a7b6bf31a651215` (adapter) and `c8e8d65a48f2ad5c8495822d4bb6cd4c98ea7f90` (synthetic regression). New regression: latest evidence revision for a version claims a different source ID; the adapter must select that latest version-wide row and fail closed rather than fall back to an older source-matching packet. **No tests executed for these commits yet.** Prior exact-head run `51284979708`, focused job `158421589599`, had all four focused test steps succeed; aggregate job `158421588855` failed at responsive workspace layout step 14. Dependency audit `51284979733` failed; CodeQL `51284979675` passed; non-database `51284979935` and browser `51284979868` failed. Main SHA `d94222bd7e2bb3de8d0d030ba47554926771b628`; PR compare: 130 ahead / 12 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Local `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` failed exit 128: DNS resolution for github.com unavailable. PR remains draft/unmerged; production and `verified_corpus` gates unchanged; pilot NOT READY.

---

# AI Task Board — Legal for Today

Checkpoint: 2026-12-02. Main `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Estimates are task-oriented, not release-readiness scores.

| Priority | Task | Status | Next acceptance |
|---|---|---|---|
| P0 | #1903 source-matched corpus retrieval | 86% draft implementation on [PR #2068](https://github.com/abdelmalek384/legal_copilot_latest/pull/2068); exact-head focused CI 113/113 pass; full UX/browser acceptance still fails | Python 3.12 focused tests on current head; exact packet/hit/provenance binding; matter-row exclusion; test-firm and separate-runtime isolation; local fictional-data Mac run |
| P0 | #1902 source-status classifier prerequisite | Merged at `aa4081bb36c2455858950274ff718627231c87b4` | Preserve classifier contract; no additional scope relaxation |
| P0 | Tenant/storage security acceptance | Outstanding | Supported runtime, cross-firm regression execution, recovery and restore evidence |
| P0 | Legal rights, authenticity, status and lawyer review | Outstanding; lawyer verification 0% | Explicit source-specific reuse rights and independent lawyer review; no inferred permissions |
| P1 | Frontend/browser/accessibility acceptance | Active draft [PR #2069](https://github.com/abdelmalek384/legal_copilot_latest/pull/2069); focused 96 tests passed, full UX/browser acceptance still pending/failing | Verify current nav/matter selectors, research controls, accessible labels and evidence-panel geometry; rerun full UX/browser suite |
| P1 | MFA/SMTP/staging acceptance | Outstanding | Real staging acceptance and documented operational controls |
| P1 | Corpus coverage/provenance report | Outstanding | Reconcile corpus scope, source coverage and version provenance |

## #1903 branch continuity

- PR #2051 is closed unmerged; its branch was 55 commits ahead and 129 behind current main. It is not the active integration branch.
- PR #2068 is based on current main and is PR #2068 code head `74747b08cd5f7d6b4126b7e95db67df5d1361853`; latest documentation-only head `ef40912a48ff65a668a8ebc37715d89ab6ce2721`. Focused CI passed 113 tests on both; full frontend UX and browser acceptance remain blockers.
- Current `citation_provenance()` already loads the exact source/version evidence packet. PR #2068 adds candidate retrieval plus strict packet-to-hit identity validation; two CI-discovered defects were fixed and the focused suite now passes.
- Candidate chunks remain unverified and not in force; no production or `verified_corpus` relaxation; Law 14/2025 remains inactive.

## Latest verification (2026-12-02)

- PR #2068 head `74747b08cd5f7d6b4126b7e95db67df5d1361853`: focused Python 3.12.16 CI 113/113 pass; CodeQL and dependency audit pass. Full UX contract (229 tests, 31 failures, 12 errors), non-database UX contract and browser acceptance (21 tests, 2 failures, 6 errors) still fail.
- PR #2050 merged; its exact-head focused source-trust tests passed 96/96, but full UX/browser CI remained failing.
- Local checkout remains blocked by DNS; no local repository tests executed. Owner-operated fictional-data Mac test remains outstanding.
- #1903: 86% implementation (+4 pp). Overall project estimate remains 76.8% (0.0 pp). Lawyer verification 0%; pilot NOT READY.

## Operating rules

- Source read-back/static review is not test execution.
- Record exact SHA, runtime, command, exit status, output/count, and whether local or CI.
- Do not count prior-branch CI as exact-head evidence for PR #2068.
- Do not loosen verified-corpus, production, or tenant-isolation policy.
- Do not merge without explicit authorization.


## 2026-12-03 checkpoint

- #1903 implementation remains **86% draft**; no increase this run. PR #2068 latest head `b81999dbb65540537c301629ed7fbb01cc81e4b2`; focused 113/113 evidence belongs to application-code head `74747b08cd5f7d6b4126b7e95db67df5d1361853`, not a newly changed application head. Latest aggregate run `46847029679` failed (full Tests and browser); CodeQL and dependency audit passed.
- PR #2069 latest head `f6305e81bd43e82d968d010c907b1b3418be1e22`; browser run `46847304196` and Non-database run `46847304256` failed; CodeQL and dependency audit passed.
- Local clone failed DNS resolution, exit 128; no local tests executed. Main remains `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`.
- Overall repository estimate remains 76.8% (not independently recalculated); lawyer verification 0%; pilot NOT READY. PRs #2068/#2069 remain draft and unmerged.


## 2026-12-04 checkpoint

- P0 #1903: **86% draft implementation** (unchanged). Exact-head PR #2068 focused CI passed 113/113 on `0e44c4c0c185c6178d38c1459497f3e5bb0a2bda` (GitHub Actions run `47066360052`, job `144114252015`, Python 3.12.16). No local test execution.
- Remaining #1903 acceptance: independent security review; exact-version evidence/schema review; tenant and corpus isolation acceptance; owner-operated fictional-data Mac pilot; resolve unrelated frontend/full UX and browser blockers. Keep PR draft/unmerged.
- Current #2068 aggregate: full Tests 229 tests, 31 failures, 12 errors; Non-database UX failed; browser 21 tests, 2 failures, 6 errors. CodeQL and dependency audit passed.
- PR #2069 browser UX work remains unresolved; explicit current browser failure is loss of focus from research-history filter. Do not change legal retrieval policy to address UI failures.
- Overall estimate remains 76.8% (recorded, not independently recalculated); lawyer verification 0%; pilot NOT READY.


## 2026-12-05 checkpoint

- PR #2068 current head at inspection: `d32b6f6aa7deaa253db76efd189925a6611f117d`; base recorded by PR: `7b7a5b7bdfea1a85d9ded39da4053e8c91310431` (verify actual base separately before rebase). Focused CI passed 113/113, Python 3.12.16; CodeQL (Python, Bandit, JS/TS) and dependency audit passed on the same head.
- Exact-head aggregate acceptance remains failed: Full Tests 229 tests, 31 failures, 12 errors; Non-database UX 229 tests, 31 failures, 12 errors; browser 21 tests, 2 failures, 6 errors. Browser failures specifically include research layout/evidence controls and filter focus retention; other errors are Playwright locator/focus timeouts.
- PR #2069 remains draft/open/unmerged at `f6305e81bd43e82d968d010c907b1b3418be1e22`; its prior focused 96 tests are not new evidence for current #2068. PR #2050 is merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- #1903 remains 86% draft implementation; overall estimate 76.8% is not recalculated; legal review and owner-operated fictional-data pilot remain outstanding. Production and verified-corpus gates unchanged. Pilot NOT READY.


## 2026-12-06 live state correction

- Live #2068 head is `9250e793ff19065d1d16d9d6c26d519f30b762b4`, not the older `d32b6f6...` checkpoint listed above. Live main is `3373b935c126ea11d2b9123f924d11d19cdc41e9`; PR branch is 40 ahead / 2 behind and needs safe synchronization.
- #1903 implementation estimate remains 86% provisional; focused tests have passed on previously recorded code-equivalent heads, but no exact-head run is verified for `9250e793...`. Do not mark accepted or increase overall estimate (76.8% recorded). Outstanding: synchronize branch, exact-head CI, independent security review, test-firm isolation acceptance, legal rights/lawyer review, and pilot.


## 2026-12-07 live checkpoint

- PR #2068 remains open/draft/unmerged at `235a1f1d61eb5c82c951d200c598866209534d44`; compare to main `4cbfab8472bd433e6491b98d6290829dd8a01e5f`: 44 ahead / 3 behind. Main changes since merge base touch backup/recovery acceptance and related tests, not `app.py`; synchronization still required before acceptance.
- Exact-head focused job `146013119446` (run `47627787754`) passed 113/113 on Python 3.12.16. Full Tests job `146013119232`, Non-database job `146013119172`, and browser job `146013131657` failed. CodeQL and dependency audit passed.
- #1903 remains 86% provisional draft implementation; no percentage change. Frontend acceptance remains blocked. Overall recorded 76.8% is not recalculated. PR #2069 remains open/draft; #2050 remains merged.
- Local checkout remains unavailable (prior clone DNS failure); no local tests. No production or `verified_corpus` relaxation. Pilot NOT READY.
\n\n## 2026-12-08 exact-head update\n\n- #1903 PR #2068 head `2937b610f3b9578d595e416d012b70baf69ffce9` is 48 ahead / 3 behind current `main` `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Synchronization required; no unsafe rebase attempted.\n- Exact-head focused CI run `47783200749`, job `146506919052`: 113/113 passed (48 + 35 + 13 + 17), Python 3.12.16. CodeQL and dependency audit passed.\n- Same-head full Tests and Non-database jobs failed (229 tests, 31 failures, 12 errors each); browser failed (21 tests, 2 failures, 6 errors). Fix acceptance blockers before readiness claims.\n- #1903 remains 86% provisional (0 pp); overall 76.8% is historical and unrecalculated (0 pp). Local tests not run; pilot NOT READY.\n

## Live repository checkpoint — 2026-12-09

- Current `main`: `4cbfab8472bd433e6491b98d6290829dd8a01e5f`. PR #2068 head: `dcd55c130a0c5ac96bd91cbd7f4e3b3a6d789660`; GitHub compare reports 52 commits ahead / 3 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Do not merge until the branch is safely synchronized and revalidated.
- PR #2068 remains open, draft and unmerged. PR #2069 remains separate, open and unmerged. PR #2050 is closed/merged; its historical CI defects are not treated as current passes. Current open PR list also includes #2097 and #2098 for bounded reconciliation work; both are draft and unmerged.
- Exact-head GitHub Actions for #2068 head `dcd55c130a0c5ac96bd91cbd7f4e3b3a6d789660`: run `48021108420`, focused job `147322131449`, Python 3.12.16. Commands `PYTHONPATH=. python tests/test_document_intelligence.py` (48), `PYTHONPATH=. python tests/test_research_inspector.py` (35), `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` (13), and `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` (17) all exited 0; total 113/113. This is hosted CI, not local execution.
- Same head: CodeQL run `48021108379` passed; dependency audit run `48021108392` passed. Full Tests run `48021108420`, job `147322131038`, failed at frontend UX/accessibility contract: 229 tests, 31 failures, 12 errors (exit 1). Non-database run `48021108374`, job `147322131172`, failed at the same frontend Arabic/English UX contract (exit 1). Browser run `48021108555`, job `147322154174`, failed: 21 tests, 2 failures, 6 errors (exit 1); explicit assertions include outdated research-controls selector/Arabic subtitle contract and history-filter focus loss. These are not accepted or waived.
- Live main source read-back confirms `app.py` imports `load_source_match_evidence` and the answer trust-tier helper. PR #2068 contains the separate source-matched retrieval SQL, exact packet/source/version checks, test-firm/policy gates, and 17 synthetic retrieval tests. The PR implementation remains distinct from ordinary verified-corpus retrieval; do not relax `verified_corpus`, production, or lawyer-review gates.
- Current main's four project documents still show the 2026-11-28 baseline; the newer project-state records exist on the unmerged #2068 branch, not on main. This checkpoint is appended to the existing PR branch only. It does not certify main or resolve the stale base.
- Local checkout attempt `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` failed with exit 128: `Could not resolve host: github.com`. No local repository tests were executed.
- #1903 remains provisionally 86% implementation; no percentage increase this run. Overall estimate remains the last recorded 76.8%, not independently recalculated. Independent review, branch synchronization, full UX/browser acceptance, test-firm isolation acceptance, owner-operated fictional-data pilot and legal rights/lawyer evidence remain outstanding. Pilot NOT READY.


2026-12-10: P0 #1903 narrowly hardened at the provenance adapter boundary. The adapter now requires all six exact permitted-use rows and strict `reuse_rights_allowed == 1` before returning evidence; incomplete/latest superseding packets return None. Added synthetic adapter-level regression. Commits `b73699d540dacbdff8b1b98eb5c5c1e33dc9233a` and `66db7bb6243af7486175b7e69b0527590e0c156f`. CI not yet observed; no test pass claimed. Task estimate remains 86% pending exact-head CI and broader acceptance.


## 2026-12-10 exact-code-head CI result

- Code/test head: `66db7bb6243af7486175b7e69b0527590e0c156f`; hosted run `48503895267`; focused job `149004756565`; GitHub Actions Ubuntu runner, Python 3.12.16; hash-locked requirements installed successfully.
- Commands and outcomes: `PYTHONPATH=. python tests/test_document_intelligence.py` — 48 passed, exit 0; `PYTHONPATH=. python tests/test_research_inspector.py` — 35 passed, exit 0; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` — 13 passed, exit 0; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` — 17 passed, exit 0. Total focused source-trust suite 113/113; focused job conclusion success. This includes the new direct-adapter incomplete-rights regression.
- Same run full `test` job `149004755992` failed at step 9, `Test frontend UX and accessibility contract`; subsequent steps skipped. This is not a source-matched test failure. Browser run `48503895313` was cancelled when a newer commit superseded it; do not count as pass/fail acceptance.
- Non-database run `48503895238` was still in progress at inspection; its frontend Arabic/English UX contract step had already failed. Newer-head runs for commit `fc481bcb56daf1396c3464feee759e14a95f86e4` were in progress at last check: Tests `48503939799`, CodeQL `48503939706`, Browser `48503939721`, Dependency audit `48503939717`, Non-database `48503939725`. Results pending; no status inferred.
- No local tests were run. Local clone remains blocked by DNS (previous `git clone --depth=1 ...` exit 128, `Could not resolve host: github.com`).
- #1903 remains 86% provisional; overall historical estimate 76.8% unchanged. Full frontend/browser acceptance, independent source/tenant review, owner-operated fictional-data pilot, rights confirmation and lawyer review remain open. Pilot NOT READY.


## 2026-12-11 automation checkpoint — live repository reconciliation

- Repository default branch is `main`; exact current main ref read from GitHub Git Data API: `4cbfab8472bd433e6491b98d6290829dd8a01e5f`. Existing #1903 PR branch `issue-1903-exact-version-retrieval-20261202` is at `7d86a4bebb5d8d25e00d8fa3e766e51d8502e904`; compare main...branch: 66 ahead / 3 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Main-only commits since merge base touch CHANGELOG, reconciliation notes, backup/recovery and storage acceptance tests/helpers. Do not merge until synchronized and all tests rerun.
- PR #2068 metadata confirms open/draft/unmerged, base main at stale SHA `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`, head `7d86a4bebb5d8d25e00d8fa3e766e51d8502e904`. PR #2069 remains open/draft/unmerged at `f6305e81bd43e82d968d010c907b1b3418be1e22`. PR #2050 is closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- P0 code/test commit `66db7bb6243af7486175b7e69b0527590e0c156f` is included in PR #2068 history. Hosted run `48503895267`, focused job `149004756565`, Python 3.12.16: four commands passed (document intelligence 48; research inspector 35; source-matched answer tier 13; candidate retrieval 17), 113/113 total, each exit 0. This includes the direct adapter regression rejecting a latest evidence revision with incomplete six-use permissions. The latest PR head is documentation-only after this code/test commit; do not imply local execution.
- Newer documentation-head run `48504032403` on `7d86a4bebb5d8d25e00d8fa3e766e51d8502e904`: focused job `149005217276` succeeded; aggregate test job `149005217805` failed at frontend UX/accessibility contract. Non-database run `48504032303`, job `149005216727`, failed at frontend Arabic/English UX contract. Browser run `48504032302`, Chromium job `149005260180`, failed at real-browser acceptance. Dependency audit `48504032237` and CodeQL `48504032352` succeeded. Failure counts were not copied from older runs; inspect exact logs before quoting counts.
- PR #2050 review: merged commit `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; its head `af9a9c3c50caf9435ead45305f43b81c40dc931f` workflow runs: focused source-trust job `141287346344` succeeded, aggregate Tests job `141287346231` failed at frontend UX/accessibility contract, Non-database run `46244139990` failed at Arabic/English UX, Browser run `46244140091` failed; CodeQL `46244140007` and dependency audit `46244139995` succeeded. The PR description explicitly says tests not run; CI evidence above is separate hosted workflow evidence. The patch includes bounded chunked encrypted-backup reads, fixture/indentation/mock fixes, and bounded symlink-safe candidate input parsing. No new #2050 change is warranted after merge; retain these failures as historical context, not current P0 test results.
- Source read-back confirms `citation_provenance()` attaches the adapter packet bound to registry `version_id` and `source_id`; candidate search is separate and checks exact row/source/version, latest packet identity, source status, no matter case, and the test-firm gate. The adapter now rejects anything other than the exact six-use set and strict integer reuse-rights approval. Candidate rows remain `verified=0`, `in_force=0`; verified-corpus SQL remains separately strict.
- Local checkout attempt: `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest`; environment command exited 128: `Could not resolve host: github.com`. No local repository tests executed. Hosted CI is the only test execution evidence in this checkpoint.
- #1903 remains 86% provisional implementation (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall 76.8% is the last recorded historical estimate (0 pp, not recalculated). No readiness increase. Branch sync, full frontend/browser acceptance, independent source/tenant review, owner-operated synthetic pilot, source-specific rights clearance and lawyer review remain open. Pilot NOT READY. No production, `verified_corpus`, lawyer-verification, or Law 14/2025 gate relaxation.


## 2026-12-12 P0 #1903 update

- Added direct adapter fail-closed checks for all five evidence booleans (validator, article inventory, primary-source differences, publication/effective dates, rights) and byte-distinct independent-copy hash. Exact six-use rights set remains mandatory.
- Added synthetic direct-adapter regression across each failed evidence gate, with all six use rows present. Code commits: `63bc71315e20f7cdca9f15e0be468a464517910a`, `625a4990c04d23f43ad29587d5f123466d623214`.
- No workflow run was returned for either commit at inspection; no test result claimed. Current main `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; branch is 72 ahead / 3 behind. Synchronization remains required. #1903 stays 86%; overall historical 76.8%; no readiness increase.


## 2026-12-12 CI correction — synthetic fixture constraint

The first hosted run after the new direct-adapter gate regression exposed a fixture error, not an application failure: GitHub Actions run `48954189417`, focused job `150568205822`, Python 3.12.16. The first three commands passed (48 + 35 + 13 = 96); `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` ran 18 tests and failed one subtest with `sqlite3.IntegrityError: approved use requires affirmative reuse-rights evidence` when the test attempted to attach six use rows to a revision with `reuse_rights_allowed=0`.

Corrected regression commit `baa3763c7179950788f4c2c2f47c9e41b6635191`: only add the six use rows where the schema permits them; for the denied-rights case, retain no use rows, matching the schema trigger. Also added a byte-identical independent-copy hash regression. The correction has NOT been executed; `fetch_commit_workflow_runs` returned no run for this commit at inspection. Do not report a pass. Earlier failed run remains part of the ledger.


## 2026-12-13 checkpoint

- Confirmed current main `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; #2068 branch is 85 ahead / 3 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Synchronization remains required; no rebase/merge performed.
- PR adapter has stricter fail-closed enforcement than current main: all five evidence flags must be strict integer 1, exactly six approved uses are required, and independent-copy hash must differ from capture hash. Keep these P0 guards during synchronization.
- Corrected test commit `baa3763c7179950788f4c2c2f47c9e41b6635191` has no associated workflow run returned; fixture correction and identical-hash regression remain unexecuted. Prior 113/113 is historical only and not applicable to these new adapter tests.
- Prioritize exact-head focused CI, safe branch synchronization, then full acceptance. #1903 remains 86%; overall historical 76.8%; no percentage change or readiness increase.


## 2026-12-14 execution update

- Exact PR-head focused CI now verifies 115/115 tests on `422ed2509aad613a3a52ee98e34f966e6072b1a2` (run `49089040352`, job `151001119393`, Python 3.12.16 / Ubuntu 26.04): 48 + 35 + 13 + 19; exit 0.
- Full Tests remains blocked: 229 tests, 31 failures, 12 errors; frontend UX/accessibility contract fails. Non-database Arabic/English UX and browser acceptance also fail. CodeQL and dependency audit pass.
- Main divergence is 89 ahead / 3 behind. Safe synchronization and full-suite rerun remain required. Local clone still fails DNS (exit 128); no local execution.
- Keep #1903 at 86% and overall historical estimate 76.8% (0 pp); no readiness increase.


## 2026-12-15 live checkpoint — current PR head and workflow reconciliation

- Live GitHub PR #2068 is open, draft, unmerged; head branch `issue-1903-exact-version-retrieval-20261202`, current head `106d359a52840b092eb0abdcf0fcfa70ec9284df`, base `main`. Issue #1903 remains open. PR #2069 remains separate/open/draft; PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- Current main `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; compare main...#2068 reports 93 ahead / 3 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No unsafe rebase or merge attempted. The branch remains materially divergent and requires a full checkout/conflict-aware synchronization.
- Read back `tools/source_match_evidence.py` at exact PR head `106d359a52840b092eb0abdcf0fcfa70ec9284df` (blob `b4784a32232c4da33e56f9574c7afffcca2c2516`). Adapter rejects invalid source/version identifiers, nonmatching registry source/version, stale/mismatched dates, invalid SHA-256, original-hash mismatch, identical independent-copy hash, same-source copy, invalid evidence URL, malformed/non-affirmative evidence flags, any failed one of five evidence gates, and any incomplete/duplicate/non-exact six-use set. It returns exact evidence row ID/revision and exact source/version identity. Candidate retrieval remains a separate `firm_test_source_matched` path; rows remain unverified/not-in-force and ordinary `verified_corpus` is not relaxed.
- Current PR-head workflow runs for `106d359a52840b092eb0abdcf0fcfa70ec9284df`: Tests run `49241851821` — focused job `151490034255` succeeded; aggregate job `151490033843` failed at step 9, “Test frontend UX and accessibility contract”. Non-database run `49241851928`, job `151490033346`, failed at step 11, “Test frontend Arabic/English UX contract”. Browser run `49241851846`, job `151490062205`, failed at step 8, real-browser acceptance. CodeQL run `49241851804` succeeded; dependency audit `49241851844` succeeded. Do not infer a full-suite pass from the focused job.
- The earlier focused run `49089040352`, job `151001119393`, was on prior code/documentation head `422ed2509aad613a3a52ee98e34f966e6072b1a2`, not current head. Current head's focused job `151490034255` is successful, but its exact command counts were not independently read from logs in this checkpoint; cite the job conclusion only until logs are inspected.
- PR #2050 was re-read: merged; historical diff contains bounded 1 MiB chunk reads for encrypted backups rather than preallocating the 10.7 GB cap, symlink-safe/bounded candidate JSON parsing, plus test fixture fixes. Its historical CI remains mixed; it is not an open remediation target and is not reopened.
- Local checkout/runtime remains unestablished; earlier `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` failed exit 128 (`Could not resolve host: github.com`). No local tests claimed. Current PR-head hosted focused job passed; aggregate frontend/browser gates remain failed.
- #1903 implementation estimate remains 86% (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall 76.8% remains historical/unrecalculated (0 pp). No readiness increase. Pilot NOT READY. No production, `verified_corpus`, lawyer-verification or Law 14/2025 gate relaxation.


## 2026-12-16 live automation checkpoint

- Live PR metadata: #2068 remains open, draft, unmerged, base `main`, head branch `issue-1903-exact-version-retrieval-20261202`, head SHA `048b8d99a1c5ea9216a783b8da27ac53400e710a`; #2069 remains open/draft/unmerged at `f6305e81bd43e82d968d010c907b1b3418be1e22`; #2050 is closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Issue #1903 remains open.
- GitHub compare `main...issue-1903-exact-version-retrieval-20261202` now reports 97 commits ahead / 5 behind; current main tip `a402efba880c7c0a031c5c992a4a8c9931ddf329`, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. The stale PR base SHA remains the merge base. No unsafe rebase/merge attempted; inspect the five main-only commits and overlap before synchronization.
- Adapter source read-back at application-code head `106d359a52840b092eb0abdcf0fcfa70ec9284df` (blob `b4784a32232c4da33e56f9574c7afffcca2c2516`) confirms strict source/version identity, latest evidence revision, five strict integer evidence gates, exact six-use set, original capture hash binding, distinct independently sourced copy hash, date matching, and HTTPS credential-free evidence URL. Candidate retrieval remains a separate test-firm-only scope; candidates remain unverified/not-in-force. No production or `verified_corpus` policy changed.
- Latest PR-head documentation commit `048b8d99a1c5ea9216a783b8da27ac53400e710a` run `49495435375`: focused job `152372148301` succeeded. Actual job log records commands `PYTHONPATH=. python tests/test_document_intelligence.py` (48), `PYTHONPATH=. python tests/test_research_inspector.py` (35), `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` (13), `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` (19); all printed `OK`, total 115/115, Python 3.12.16, hosted runner. This is hosted CI, not local execution.
- Same documentation-head run: aggregate Tests job `152372147453` failed at frontend UX/accessibility contract; Non-database job `152372147851` failed at frontend Arabic/English UX contract; Browser run `49495435240`, job `152372147574`, failed with 21 tests, 2 failures, 6 errors. Browser logs reproduce obsolete `.research-controls select` visibility assertion and Arabic subtitle mismatch; history filter focus-retention assertion also fails. CodeQL run `49495435419` and dependency audit `49495435397` succeeded. These are not #1903 focused-test failures, but block repository acceptance.
- PR #2050 rechecked: merged; description states tests not run at PR authoring. Historical hosted CI was separately recorded in earlier ledger entries; do not describe the PR description as test evidence. No reopening warranted.
- Local checkout still unavailable: prior `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` failed exit 128, DNS `Could not resolve host: github.com`. No local tests executed. No application-code change made this run; no test or completion claim beyond the hosted CI above.
- Estimates unchanged: #1903 86% provisional (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall 76.8% historical/unrecalculated (0 pp). Pilot NOT READY. Independent review, safe branch synchronization, full UX/browser acceptance, owner-operated fictional-data pilot, explicit source rights and lawyer review remain outstanding. No production, `verified_corpus`, lawyer-verification, or Law 14/2025 gate relaxation.


## 2026-12-17 direct adapter regression update

Live inspection distinguished the actual PR #2068 head branch (`issue-1903-exact-version-retrieval-20261202`) from a similarly named stale branch. The actual PR adapter already enforces strict affirmative evidence flags and exact six-use equality; the earlier apparent gap was a stale-branch/main comparison, not the current PR implementation.

Added a direct-adapter synthetic regression on the actual PR branch: `test_adapter_rejects_each_nonaffirmative_evidence_gate_directly`, covering each of the five flags and asserting `load_source_match_evidence()` returns no packet when any gate is denied. Commit: `7bce4ac359129b6cc9d338474d811f4865cfa732`.

Verification is pending: Actions lookup for this exact SHA returned no `pull_request` runs as of 2026-12-17 10:18 +0200. No local tests were run. Previous 115/115 evidence is from an earlier SHA. Main is `a402efba880c7c0a031c5c992a4a8c9931ddf329`; PR comparison remains 101 ahead / 5 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No rebase/merge. #1903 remains 86% (0 pp), overall historical 76.8% (0 pp); pilot NOT READY. No production or `verified_corpus` relaxation.


## 2026-12-18 exact-head verification — direct adapter gate regression

- Live PR #2068 remains open, draft, unmerged; branch `issue-1903-exact-version-retrieval-20261202`; current head `841f08b463be3cc622b23bdf9929aac1ea806231`. Issue #1903 remains open. PR #2069 remains draft/open; PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- Current main is `a402efba880c7c0a031c5c992a4a8c9931ddf329`. GitHub compare main...PR branch: 106 ahead / 5 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Five main-only commits remain to reconcile; no rebase or merge performed.
- The actual PR branch already contains exact source/version adapter binding, latest-revision selection, strict integer evidence flags, all five affirmative evidence gates, exact six-use permission equality, registry/original SHA binding, distinct independently sourced copy identity/hash, and credential-free HTTPS evidence URL validation. Candidate retrieval is a distinct `firm_test_source_matched` path with test-firm allowlist and policy-approval double gate; matter-linked rows are excluded; candidate records remain `verified=0`, `in_force=0`, under review and not applicable as law. No production or `verified_corpus` relaxation.
- The 2026-12-17 direct-adapter synthetic regression commit `7bce4ac359129b6cc9d338474d811f4865cfa732` is included in the current PR head. It tests each of five individually denied evidence gates and asserts direct adapter rejection.
- Exact PR-head CI: Tests run `50008695618`, focused job `154152510915`, checkout head `841f08b463be3cc622b23bdf9929aac1ea806231`, GitHub-hosted Ubuntu runner, Python 3.12.16. Commands and outcomes: `PYTHONPATH=. python tests/test_document_intelligence.py` — 48 passed, exit 0; `PYTHONPATH=. python tests/test_research_inspector.py` — 35 passed, exit 0; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` — 13 passed, exit 0; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` — 20 passed, exit 0. Total 116/116; includes the new direct-adapter denied-gate regression. This is hosted CI, not local execution.
- Same-head aggregate Tests job `154152511613` failed at step 9, `Test frontend UX and accessibility contract`; 229 tests, 31 failures, 12 errors, exit 1; subsequent steps skipped. Non-database run `50008696483`, job `154152513239`, failed at step 11, `Test frontend Arabic/English UX contract`, exit 1. Browser run `50008695579`, Chromium job `154152551581`, ran 21 tests: 2 failures, 6 errors, exit 1. Specific browser failures: obsolete `.research-controls select` visibility selector; expected Arabic subtitle text absent; history filtering loses focus from search input. CodeQL run `50008695548` succeeded (JavaScript/TypeScript, Python, Bandit jobs); dependency audit run `50008695633` succeeded. No aggregate acceptance pass.
- PR #2050 historical review remains unchanged: merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; historical CodeQL/Bandit, dependency audit and focused source-trust checks passed, while aggregate frontend UX, non-database UX and browser acceptance failed. No reopening warranted.
- Local checkout still unavailable: prior `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` exited 128 (`Could not resolve host: github.com`). No local tests executed. CI checkout and hosted Python 3.12.16 are the only runtime/test evidence in this checkpoint.
- Estimates unchanged: #1903 86% provisional (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall 76.8% is historical and unrecalculated (0 pp). Full UX/browser acceptance, safe main synchronization, independent source/tenant review, owner-operated fictional-data pilot, source-specific rights clearance and lawyer review remain open. Pilot NOT READY. No production, `verified_corpus`, lawyer-verification, or Law 14/2025 gate relaxation.


## 2026-12-19 live reconciliation — exact current PR head

- Live GitHub PR metadata: #2068 is open, draft, unmerged; branch `issue-1903-exact-version-retrieval-20261202`; exact head `d72834a782c76e051fa0cc02bb9f156ba6769297`; base `main` at `a402efba880c7c0a031c5c992a4a8c9931ddf329`. Live compare main...issue-1903-exact-version-retrieval-20261202: **110 ahead / 5 behind**, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. This supersedes earlier 106-ahead comparisons. No rebase, force update, or merge performed.
- Exact-head Actions lookup for `d72834a782c76e051fa0cc02bb9f156ba6769297`: Tests run `50259084896`; focused job `155012943658` succeeded (all four registered source-trust commands: document intelligence, research inspector, firm-test answer tier, candidate retrieval). Full Tests job `155012944399` failed at step 9, “Test frontend UX and accessibility contract”; all later steps skipped. Non-database run `50259084976` failed; Browser run `50259084975` failed; CodeQL run `50259084973` and dependency audit `50259084913` succeeded. The focused job step summaries show success; detailed per-module counts remain the prior recorded 48 + 35 + 13 + 20 = **116/116** only where the associated log/summary is retained. This is hosted CI, not local execution.
- Current main adapter source read-back (blob `6103ea7c11bbac6ebf3a02c8437c56cd91a8028b`) does not contain the PR’s strict all-five-pass and exact-six-use enforcement; PR branch adapter (blob `b4784a32232c4da33e56f9574c7afffcca2c2516`) does. Preserve that delta during synchronization. PR branch also rejects byte-identical independent-copy hashes. The PR test module is `tests/test_source_matched_candidate_retrieval.py`; current PR workflow registers it in the focused and full test matrices.
- Issue #1903 remains open. Acceptance still requires exact test-firm-only access, production denial, no mixing into ordinary/verified corpus search, full evidence/rights completeness, and independent review. PR #2069 remains open/draft/unmerged. PR #2050 remains closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; its description says tests were not run by the author, so historical CI is separate evidence, not author execution.
- No local checkout or tests were executed in this run. The previously recorded clone attempt failed exit 128 due DNS resolution of `github.com`. No local runtime result is claimed. No production or `verified_corpus` relaxation; no lawyer verification or Law 14/2025 activation. #1903 remains **86%** (0 pp); overall historical estimate **76.8%** (0 pp); pilot **NOT READY**.


## 2026-12-20 live repository checkpoint

- Live issue #1903 remains open. Live PR #2068 remains open/draft/unmerged; PR #2050 is closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. No merge or readiness transition was performed.
- Fresh GitHub compare `main...issue-1903-exact-version-retrieval-20261202`: main `a402efba880c7c0a031c5c992a4a8c9931ddf329`, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`, **114 commits ahead / 5 behind**. This supersedes the prior 110-ahead / 5-behind record. No rebase, force update, or merge was attempted.
- Read-back of PR-branch adapter `tools/source_match_evidence.py` (blob `b4784a32232c4da33e56f9574c7afffcca2c2516`) confirms the adapter itself requires all five evidence flags to be integer 1, exact equality with the six permitted-use values, distinct independent-copy source identity and byte hash, registry-matched source/version dates and original capture hash, and a credential-free HTTPS rights-evidence URL. Current main adapter blob `6103ea7c11bbac6ebf3a02c8437c56cd91a8028b` lacks the strict all-five-pass and exact-six-use checks. Preserve the PR-side stronger trust boundary during synchronization.
- Synthetic test read-back confirms direct adapter regressions for each denied evidence flag and identical-copy hash, plus retrieval-level tests for exact version/source identity, incomplete permissions, latest denied revision, matter isolation, production denial, allowlisted-firm enforcement, and unchanged strict `verified_corpus` query. Test file blob: `ea6ab68f03ee4292226594e4dfa28f3f539235aa`.
- Latest previously verified application/test head remains `841f08b463be3cc622b23bdf9929aac1ea806231`: focused job `154152510915` in run `50008695618`, Python 3.12.16 hosted runner, 48 + 35 + 13 + 20 = **116/116**, all four commands exit 0. On that same head, aggregate Tests job `154152511613` failed (229 tests, 31 failures, 12 errors), Non-database job `154152513239` failed, and Browser job `154152551581` failed (21 tests, 2 failures, 6 errors); CodeQL `50008695548` and dependency audit `50008695633` passed. Exact newer documentation-head workflows for `f619364c6c55958719e82faa0e0d2e788421eb01` (Tests `50467776162`, Non-database `50467776167`, Browser `50467776139`) completed with failures; CodeQL `50467776172` and dependency audit `50467776218` passed. No focused pass is claimed for a newer code head.
- Local checkout/runtime remains blocked: prior clone exited 128, `Could not resolve host: github.com`; no local tests executed. No new application-code completion or test result is claimed in this checkpoint.
- PR #2050 was rechecked: its description records tests not run by the author; its merged patch remains in history. Historical CI is separate from author execution. No reopening warranted.
- Estimates unchanged: #1903 **86%** (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall historical estimate 76.8% (0 pp, not recalculated). Full acceptance, safe main synchronization, independent review and fictional-data/legal pilot remain outstanding. Pilot **NOT READY**. No production access, `verified_corpus` relaxation, lawyer-verification promotion, or Law 14/2025 activation.


## 2026-12-21 execution checkpoint

- **P0 #1903 / PR #2068 — keep open and draft.** Current live compare: main `e1fcdffa11aae21293820ebd892dbbd5e1b84a25`; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`; branch 118 ahead / 9 behind. Review nine main-only commits before any synchronization. Do not merge or force-update.
- Preserve PR adapter blob `b4784a32232c4da33e56f9574c7afffcca2c2516` and synthetic regression blob `ea6ab68f03ee4292226594e4dfa28f3f539235aa`: exact source/version identity, five strict affirmative evidence gates, complete six-use rights packet, registry/date/hash binding, independent source and distinct copy hash, credential-free HTTPS evidence, test-firm allowlist/policy, matter exclusion, unverified/not-in-force candidate state, and unchanged strict `verified_corpus` path.
- Latest exact-head hosted focused CI for `e33e63017df68b3b2efb0c83ebc12eb6962f509a`: run `50601256882`, job `156136480191`, Python 3.12.16; commands `PYTHONPATH=. python tests/test_document_intelligence.py` (48), `... tests/test_research_inspector.py` (35), `... tests/test_firm_test_source_matched_mode.py` (13), `... tests/test_source_matched_candidate_retrieval.py` (20); **116/116, exit 0**. Full Tests job `156136480502` failed frontend UX contract (229 tests, 31 failures, 12 errors, exit 1); Non-database run `50601256947` and Browser run `50601256878` failed; CodeQL `50601256866` and dependency audit `50601256879` passed.
- Local `git ls-remote ... HEAD` retried in container and failed exit 128 due DNS resolution of `github.com`; no local test execution. #1903 remains 86%, overall historical 76.8%; no percentage change. Pilot NOT READY.


## 2026-12-22 verified checkpoint

2026-12-22 execution checkpoint: P0 #1903 remains implementation 86% (0 pp), draft PR #2068. Latest live comparison: main d94222bd7e2bb3de8d0d030ba47554926771b628, merge base 7b7a5b7bdfea1a85d9ded39da4053e8c91310431, 122 ahead / 12 behind. Review 12 main-only commits before any synchronization; preserve adapter blob b4784a32232c4da33e56f9574c7afffcca2c2516. Exact-head hosted focused CI 50763595609/job 156648743647 passed 116/116 on Python 3.12.16 (commands: test_document_intelligence 48; test_research_inspector 35; test_firm_test_source_matched_mode 13; test_source_matched_candidate_retrieval 20; all exit 0). Aggregate job 156648744368 failed frontend UX at step 9 (229 tests, 31 failures, 12 errors, exit 1); Non-database 50763595586 and Browser 50763595608 failed; CodeQL and dependency audit passed. Local checkout remains unavailable; no local tests. Do not merge, relax production/verified_corpus, or raise readiness.


## 2026-12-23 live GitHub checkpoint

- Live repository metadata: public repository, default branch `main`. Issue #1903 remains open; PR #2068 remains open, draft, and unmerged. Current PR head: `dd448eb1cfe8285a231707e0f8de7a7e3c7b2bb6`; base SHA: `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`.
- Current main SHA: `d94222bd7e2bb3de8d0d030ba47554926771b628`. Live compare main...PR: 126 ahead / 12 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No rebase, merge, or force update performed.
- Adapter read-back: PR blob `b4784a32232c4da33e56f9574c7afffcca2c2516`; main blob `6103ea7c11bbac6ebf3a02c8437c56cd91a8028b`. Main validates flag types but does not require all five flags to equal 1 and permits an incomplete/empty approved-use set. PR additionally requires all five affirmative flags, exact equality to the six-use allowlist, and byte-distinct independent-copy hash. Preserve the PR's stricter trust boundary when synchronizing.
- Synthetic candidate retrieval test blob: `ea6ab68f03ee4292226594e4dfa28f3f539235aa`. It contains adapter, exact identity, evidence/rights, matter isolation, and test-firm/production boundary regressions. No production or `verified_corpus` relaxation.
- Exact current PR-head CI: run `51008754093`; focused job `157479418760` succeeded, and focused steps for document intelligence, research inspector, answer tier, and candidate retrieval all concluded success. Aggregate job `157479418123` failed at step 14, responsive workspace layout regression; earlier frontend UX contract step 9 succeeded on this run. Non-database run `51008754150` and Browser run `51008754122` failed; CodeQL `51008754166` and dependency audit `51008754077` passed. Focused job step summaries are green; exact per-module counts were not returned in the step-summary payload for this run, so do not restate 116/116 as a newly confirmed count for this head.
- PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Historical workflows: dependency audit `46244139995` and CodeQL `46244140007` passed; Non-database `46244139990`, Tests `46244140013`, and Browser `46244140091` failed. The PR description says tests were not run during authoring; historical CI is separate evidence.
- Local checkout/test blocker remains unresolved. No local tests were run in this session. Prior direct Git connection failed with exit 128 because DNS could not resolve github.com. GitHub-hosted CI is the only test execution evidence available.
- Estimates unchanged: #1903 86% (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall historical estimate 76.8% (0 pp; not recalculated). Pilot NOT READY. No production enablement, lawyer-verification promotion, or Law 14/2025 activation.
