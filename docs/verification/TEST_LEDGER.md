**Additional CI triage — 2026-12-24.** On prior PR head `e63add080ab151b89c46e61e3b249d7637fac9ee`, run `51284979708`: focused job `158421589599` passed the first three modules (48, 35, 13) but candidate retrieval failed only because the synthetic conflicting-source row was blocked by the schema's write-time integrity trigger; this fixture is corrected in commit `d2b80d69200aa69bcbbe752eb6fb6af549b55380`, with exact-head CI pending. Aggregate job `158421588855` failed responsive workspace layout step 14. Dependency audit job `158421587840` found `pypdf==7.1.0`, `CVE-2026-150312`, fixed in `7.2.0` (audit exit 1). Non-database job `158421587581` failed deployment-preflight test because its fixture omitted `COPILOT_IDENTITY_RATE_LIMIT_KEY` (required non-placeholder secret >=32 bytes). Browser job `158421588032` failed: 21 tests, 5 failures, 10 errors. CodeQL run `51284979675` passed. Corrected head's workflows are running under runs `51548973989`, `51548973863`, `51548974042`, `51548973890`, and `51548973880`; no outcome yet. Local `git ls-remote` exit 128 due DNS failure. No local tests.

---

**2026-12-24 follow-up:** The first hosted run for the new regression, run `51548783886`, focused job `159315386794`, passed the first three modules (48 + 35 + 13) but candidate retrieval errored in `test_latest_mismatched_source_revision_supersedes_older_packet`: SQLite's source/version integrity trigger rejected the intentionally conflicting fixture (`IntegrityError: source-match evidence does not match exact source/version`). The regression setup is now corrected to drop only the write-time evidence-table triggers in its isolated in-memory synthetic database, simulating an imported legacy corpus; no production schema or runtime trigger is changed. Test correction commit: `d2b80d69200aa69bcbbe752eb6fb6af549b55380`. Adapter change commit: `0b7d4ebf3a583a17f91933296a7b6bf31a651215`. **Corrected regression has not yet been executed.** Current branch head after this test correction is expected to be verified from GitHub before reporting. The previous run's responsive workspace layout step 14 also failed; CodeQL passed, while dependency audit, non-database and browser workflows failed/cancelled. Do not treat those as resolved.

---

**Live checkpoint — 2026-12-24.** PR #2068 head before this documentation series contains application/test commits `0b7d4ebf3a583a17f91933296a7b6bf31a651215` (adapter) and `c8e8d65a48f2ad5c8495822d4bb6cd4c98ea7f90` (synthetic regression). New regression: latest evidence revision for a version claims a different source ID; the adapter must select that latest version-wide row and fail closed rather than fall back to an older source-matching packet. **No tests executed for these commits yet.** Prior exact-head run `51284979708`, focused job `158421589599`, had all four focused test steps succeed; aggregate job `158421588855` failed at responsive workspace layout step 14. Dependency audit `51284979733` failed; CodeQL `51284979675` passed; non-database `51284979935` and browser `51284979868` failed. Main SHA `d94222bd7e2bb3de8d0d030ba47554926771b628`; PR compare: 130 ahead / 12 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Local `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` failed exit 128: DNS resolution for github.com unavailable. PR remains draft/unmerged; production and `verified_corpus` gates unchanged; pilot NOT READY.

---

# Test Ledger — Legal for Today

Evidence log; no retroactive certification.

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-11-28 | Baseline `60b2ebd0d2a0940c904a6ac6afb54a4ac221fcec` | Source read-back of adapter, docs, issue #1903, PR #1902 | No tests executed | Inspection only |
| 2026-11-28 | Continuity docs #2048 merged `2a16454c52e660156d9fe7c6634678c442706db6` | GitHub merge response | Merge confirmed; documentation-only | Integration evidence |
| 2026-11-28 | #1903 code investigation | GitHub read-back: schema migrations 0005/0006, adapter, storage test, trust helper, provenance trace | Integration gap located; clone attempt failed DNS; tests not executed | Inspection/blocker |

## Evidence requirements
Record exact commit SHA, supported runtime, command, exit status, test output/count, and whether local or CI. Separate source inspection, synthetic harnesses, CI, staging, and live acceptance. Never claim unexecuted tests passed.


## 2026-12-02 — #1903 rebased implementation checkpoint

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-02 | Current main `7b7a5b7bdfea1a85d9ded39da4053e8c91310431` | GitHub source read-back of issue #1903, PRs #1902/#2051/#2050, provenance adapter, search dispatch, trust helper and project docs | Confirmed `citation_provenance()` already loads exact version/source evidence; main search scope still returned no candidates. PR #2051 is closed unmerged and 55 ahead / 129 behind. | Inspection only |
| 2026-12-02 | PR #2068 head `3ccef136a2fb6be15dbaac18169b74e86b04f4b9` | GitHub contents-API code changes on branch based on main; compare reports 13 ahead / 0 behind | Added isolated candidate query/dispatch, case-linked-row exclusion, strict packet-to-hit/provenance version binding, synthetic regressions and CI/security-matrix registration. Exact-head tests not yet executed. | Authored implementation; pending CI |
| 2026-12-02 | Local checkout attempt | `git clone --filter=blob:none --no-checkout https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` | Exit 128; `Could not resolve host: github.com`. No local tests executed. | Environment blocker |
| 2026-12-01 | Prior code-equivalent PR #2051 source head `16dc4ef86ffadd576d890fbb94f36eb56ff19802`; Actions run `46608482985`, job `142507272664` | `PYTHONPATH=. python tests/test_document_intelligence.py`; `PYTHONPATH=. python tests/test_research_inspector.py`; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py`; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` | Python 3.12.16; 48 + 35 + 13 + 15 = 111 tests passed; job exit 0. This does not verify PR #2068. | Prior-branch focused CI |
| 2026-12-01 | Same prior Actions run `46608482985`, job `142507272145` | Full Tests workflow; frontend UX/accessibility step | 228 tests, 31 failures, 12 errors; job failed and later sequential steps skipped. | Prior-branch CI failure |
| 2026-12-01 | Browser Actions run `46608482966`, job `142508524150` | Browser acceptance workflow | 21 tests, 2 failures, 6 errors; research controls/Arabic text and focus-retention assertions failed. | Prior-branch browser failure |
| 2026-12-01 | Prior code-equivalent source head `16dc4ef86ffadd576d890fbb94f36eb56ff19802` | CodeQL run `46608482965`; dependency audit run `46608482975` | Both completed successfully on prior code-equivalent head only. | Prior-branch security CI |

## Evidence requirements

Record exact commit SHA, supported runtime, command, exit status, test output/count, and whether local or CI. Separate source inspection, synthetic harnesses, CI, staging, and live acceptance. Never claim unexecuted tests passed.


## 2026-12-02 — PR #2050 historical CI review

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-02 review of 2026-11-29 run | PR #2050 source head `af9a9c3c50caf9435ead45305f43b81c40dc931f`; run `46244140013`, focused job `141287346344` | Four workflow commands: document intelligence, research inspector, source-matched answer tier (Python 3.12.16) | 48 + 35 + 13 = **96 passed**, exit 0. | Exact-head focused CI |
| Same PR #2050 head | Run `46244140013`, full test job `141287346231`; run `46244139990`, non-database job `141287345936` | Full and non-database workflows | Each failed at frontend UX contract: 226 tests, 29 failures, 12 errors. | CI failure |
| Same PR #2050 head | Browser run `46244140091`, job `141287346253` | Browser acceptance | 21 tests, 2 failures, 6 errors. | Browser CI failure |
| Same PR #2050 head | CodeQL run `46244140007`; dependency audit `46244139995` | GitHub Actions security workflows | Both passed. | Security CI |
| Merge | PR #2050 merge commit `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96` | GitHub PR read-back | Merged; no further merge action taken. | Integration evidence |

## 2026-12-02 — PR #2068 exact-head integration and CI remediation

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-02 | PR #2068 head `44231818af5306dcd1950e2a0cf21c2a95a77c66`; run `46842666100`, focused job `143326935634` | Python 3.12.16 focused workflow | Document intelligence 48 and research inspector 35 passed; answer-tier 3/13 failed because `ask()` omitted exact hit/provenance version identity; retrieval step skipped. | Exact-head CI failure |
| 2026-12-02 | PR #2068 head `b1481e7d73ca8e2ea8192625b9280080347c1ec0`; run `46845024397`, focused job `143334998396` | Python 3.12.16 candidate retrieval module | Answer-tier 13 passed; retrieval 17 tests failed (5 failures, 1 error). Root cause: query assumed `chunks.case_id` existed in isolated legal_corpus profile. | Exact-head CI failure |
| 2026-12-02 | PR #2068 head `74747b08cd5f7d6b4126b7e95db67df5d1361853`; run `46845323646`, focused job `143336016929` | `PYTHONPATH=. python tests/test_document_intelligence.py`; `PYTHONPATH=. python tests/test_research_inspector.py`; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py`; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` | Python 3.12.16: 48 + 35 + 13 + 17 = **113 passed**, exit 0. | Exact-head focused CI pass |
| Same PR #2068 head | Run `46845323646`, full test job `143336017590` | Full Tests workflow | Failed frontend UX/accessibility contract: 229 tests, 31 failures, 12 errors. | Exact-head CI failure |
| Same PR #2068 head | Non-database run `46845323558`, job `143336011745` | Non-database safety regression | Failed frontend Arabic/English UX contract. | Exact-head CI failure |
| Same PR #2068 head | Browser run `46845323651`, job `143336085059` | Browser acceptance | 21 tests, 2 failures, 6 errors; stale navigation/research-control selectors, subtitle/layout assertions and focus-retention contract remain. | Exact-head browser failure |
| Same PR #2068 head | CodeQL run `46845323624`; dependency audit run `46845323781` | GitHub Actions security workflows | Both passed. | Security CI |
| 2026-12-02 | Local checkout | `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` | Exit 128: DNS could not resolve `github.com`; no local repository tests executed. | Environment blocker |

The 113-test focused CI pass verifies only the source-trust/candidate-retrieval focused job. It does not satisfy full application UX, browser, owner-operated Mac pilot, production, external rights, lawyer-review, or release acceptance.


| 2026-12-02 | PR #2068 documentation-only head `ef40912a48ff65a668a8ebc37715d89ab6ce2721` | Run `46845882514`, focused job `143337906775`; CodeQL `46845882480`; dependency audit `46845882500` | Focused job reran 113/113 tests successfully; CodeQL and dependency audit passed. Full Tests and Non-database UX jobs failed; browser job `143337905864` was still in progress at this ledger update. No application code changed after code head `74747b08cd5f7d6b4126b7e95db67df5d1361853`. | Documentation-only exact-PR-head CI |


## 2026-12-02 — P1 research UI acceptance continuation

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-02 | PR #2069 head `7a027469ab81ca7e79910acce5c8fd6a8f5ba18d`; run `46846732986`, focused job `143340821278` | Python 3.12.16 focused workflow | Document intelligence 48 + research inspector 35 + answer-tier 13 = **96 passed**. | Exact-head focused CI |
| 2026-12-02 | Same PR #2069 head | Full Tests job `143340820852`; Non-database job `143340825953` | Full UX/accessibility and Arabic/English UX contracts failed; full test output: 229 tests, 31 failures, 12 errors. | CI failure |
| 2026-12-02 | Same PR #2069 head | Browser run `46846733048`; dependency audit `46846732947`; CodeQL `46846733106` | Browser and CodeQL still running at checkpoint; dependency audit passed. | Pending / security CI |

No frontend completion percentage increase is awarded until browser and full UX acceptance pass.


## 2026-12-03 — scheduled continuation verification

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-03 | PR #2068 head `b81999dbb65540537c301629ed7fbb01cc81e4b2`; run `46847029679` | `fetch_commit_workflow_runs` for exact head | Workflow completed with conclusion `failure`; focused source-trust job is not represented by this failing aggregate. Dependency audit `46847029647` and CodeQL `46847029642` passed; full Tests `46847029636` failed; browser run `46847029678` failed. | Exact-head workflow status |
| 2026-12-03 | PR #2069 head `f6305e81bd43e82d968d010c907b1b3418be1e22`; run `46847304196` | `fetch_commit_workflow_runs` and job lookup | Browser run completed `failure` (Chromium job); Non-database run `46847304256` completed `failure`; dependency audit `46847304115` and CodeQL `46847304094` passed. | Exact-head workflow status |
| 2026-12-03 | Local runtime | `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` | Exit 128: `Could not resolve host: github.com`; no local tests executed. | Environment blocker |

The current PR #2068 base remains `main` at `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`, also the latest main commit observed. No new application-code change or percentage increase was made in this checkpoint. Keep PR #2068 and #2069 draft/unmerged. Pilot NOT READY.

| 2026-12-04 | PR #2068 exact head `0e44c4c0c185c6178d38c1459497f3e5bb0a2bda`; run `47066360052`, focused job `144114252015` | GitHub Actions, Ubuntu hosted runner, Python 3.12.16; `PYTHONPATH=. python tests/test_document_intelligence.py`; `PYTHONPATH=. python tests/test_research_inspector.py`; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py`; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` | 48 + 35 + 13 + 17 = **113 passed**, job success (exit 0). Exact PR-head focused evidence. | CI pass |
| 2026-12-04 | PR #2068 head `0e44c4c0c185c6178d38c1459497f3e5bb0a2bda`; run `47066360052`, full-test job `144114252541` | GitHub Actions full Tests job | Failed frontend UX/accessibility contract: 229 tests, 31 failures, 12 errors. | CI failure |
| 2026-12-04 | PR #2068 head `0e44c4c0c185c6178d38c1459497f3e5bb0a2bda`; run `47066359815`, job `144114250069` | GitHub Actions Non-database safety regression | Failed at frontend Arabic/English UX contract; source permission register, acquisition/release readiness and collection safety steps passed before failure. | CI failure |
| 2026-12-04 | PR #2068 head `0e44c4c0c185c6178d38c1459497f3e5bb0a2bda`; run `47066359746`, Chromium job `144114277035` | GitHub Actions browser acceptance | Failed: 21 tests, 2 failures, 6 errors. Explicit failure: `test_research_scopes_keep_metadata_and_firm_documents_separate`, assertion that history filtering must retain search-field focus (line 808). | CI failure |
| 2026-12-04 | PR #2068 head `0e44c4c0c185c6178d38c1459497f3e5bb0a2bda`; runs `47066359616`, `47066359726` | GitHub Actions CodeQL and dependency audit | Both passed. | Security CI pass |

No local tests were executed in this checkpoint. The focused 113/113 result is exact-head CI evidence only; full UX, Non-database and browser acceptance remain failed. No implementation percentage increase is justified.


## 2026-12-05 — latest exact-head CI evidence

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-05 review; Actions run timestamp 2026-12-04 08:56–08:58 UTC | PR #2068 head `d32b6f6aa7deaa253db76efd189925a6611f117d`; focused run `47301920940`, job `144935310252` | `PYTHONPATH=. python tests/test_document_intelligence.py`; `PYTHONPATH=. python tests/test_research_inspector.py`; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py`; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` | GitHub Actions Python 3.12.16; 48 + 35 + 13 + 17 = **113 passed**, all commands OK, focused job success (exit 0). Env included `COPILOT_ENV=development` and counsel test allowlist ID 42. | Exact-head focused CI |
| Same PR head | Dependency run `47301920982`, job `144935310297`; CodeQL run `47301920973`, jobs `144935420035`, `144935420388`, `144935420555` | Dependency tree audit; CodeQL Python, Bandit, JavaScript/TypeScript | All listed jobs success. | Exact-head security CI |
| Same PR head | Full Tests run `47301920940`, job `144935310008`; Non-database run `47301920980`, job `144935309902` | Full and non-database UX contract steps | Both failed: 229 tests, 31 failures, 12 errors. | Exact-head CI failure |
| Same PR head | Browser run `47301920967`, job `144935436668` | Browser acceptance, Chromium | 21 tests, 2 failures, 6 errors. Assertions: research layout/evidence controls and filter focus retention. Six Playwright locator/click/focus timeouts also occurred. | Exact-head browser CI failure |
| Same PR head | Source and PR metadata read-back | GitHub read-back of issue #1903, PR #2068/#2069/#2050, retrieval tests and evidence adapter | #2068 draft/open/unmerged; #2069 draft/open/unmerged; #2050 merged. No new code authored in this checkpoint. | Inspection only |

No local checkout or local test execution is claimed. The above tests ran in hosted GitHub Actions. Repeat focused CI confirms the current code path but does not resolve full UX/browser acceptance or establish legal-source rights, independent review, tenant acceptance or pilot readiness.


## 2026-12-06 live GitHub inspection (not test execution)

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-06 | PR #2068 head `9250e793ff19065d1d16d9d6c26d519f30b762b4`; main `3373b935c126ea11d2b9123f924d11d19cdc41e9` | GitHub PR metadata + compare `main...head` | Open/draft/unmerged; 40 ahead, 2 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. | Repository inspection |
| 2026-12-06 | Issue #1903 and PR #2068 diff | GitHub issue/PR read-back; retrieval implementation and 334-line synthetic test module inspected | Scope and regression coverage present; current-head CI not confirmed from available workflow association. | Code inspection only |
| 2026-12-06 | Current PR head `9250e793...` | Compare and PR-body verification-history reconciliation | Earlier 113/113 runs belong to prior code-equivalent/documentation heads; not asserted for current head. | Evidence reconciliation |

No local checkout or tests executed. Do not transfer prior CI results to current head. Current PR branch is behind main by 2 commits; synchronize and rerun before acceptance.


## 2026-12-07 exact-head verification and live reconciliation

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-07 review; Actions run timestamp 2026-12-06 08:25–08:27 UTC | PR #2068 head `235a1f1d61eb5c82c951d200c598866209534d44`; focused run `47627787754`, job `146013119446` | `PYTHONPATH=. python tests/test_document_intelligence.py`; `PYTHONPATH=. python tests/test_research_inspector.py`; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py`; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` | GitHub-hosted Ubuntu, Python 3.12.16; 48 + 35 + 13 + 17 = **113 passed**; each command OK, focused job success (exit 0). Env included `COPILOT_ENV=development`, `LEGAL_QUALIFIED_EGYPTIAN_COUNSEL_USER_IDS=42`. | Exact-head focused CI pass |
| Same head | Full Tests run `47627787754`, job `146013119232` | Full test workflow; failing step `Test frontend UX and accessibility contract` | Failed: frontend UX/accessibility contract. The job log reports 229 tests, 31 failures, 12 errors. | Exact-head CI failure |
| Same head | Non-database run `47627787753`, job `146013119172` | Non-database legal/deadline/reminder/MFA workflow; failing step `Test frontend Arabic/English UX contract` | Failed at frontend Arabic/English UX contract. | Exact-head CI failure |
| Same head | Browser run `47627787770`, job `146013131657` | Chromium acceptance, synthetic disposable data | Failed: 21 tests, 2 assertion failures, 6 errors. Explicit assertions include research layout/evidence controls and history-filter focus retention; six Playwright locator/click/focus/wait timeouts affected accessibility smoke, invalid CSV, owner workflow, navigation, accessible names and research inspector scope. | Exact-head browser CI failure |
| Same head | CodeQL run `47627787760`; dependency audit run `47627787784` | GitHub Actions security workflows | Both completed successfully. | Security CI pass |
| 2026-12-07 | Current main vs PR #2068 | GitHub compare `main...235a1f1d61eb5c82c951d200c598866209534d44` | Main `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; PR 44 ahead / 3 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Main-only changes since merge base are CHANGELOG, manual reconciliation note, backup/recovery and original-file/tenant storage acceptance changes; no `app.py` change. | Repository inspection |

No local checkout or tests executed. Earlier clone attempts failed DNS (exit 128). PR #2068 is still draft/unmerged and requires safe synchronization plus rerun of all acceptance suites. #1903 remains 86% provisional; no percentage increase. Overall estimate 76.8% is historical and not independently recalculated. Pilot NOT READY; no production/verified-corpus gate relaxation or Law 14/2025 activation.
\n\n| 2026-12-08 | PR #2068 exact head `2937b610f3b9578d595e416d012b70baf69ffce9` | GitHub Actions run `47783200749`, focused job `146506919052`, Python 3.12.16; `PYTHONPATH=. python tests/test_document_intelligence.py` (48), `tests/test_research_inspector.py` (35), `tests/test_firm_test_source_matched_mode.py` (13), `tests/test_source_matched_candidate_retrieval.py` (17) | 113/113 passed; each command logged `OK` | Hosted focused CI; not local or full acceptance |\n| 2026-12-08 | Same PR head | Full Tests job `146506918643`; Non-database job `146506918558`; Browser job `146506962238` | Failed: 229 tests / 31 failures / 12 errors in each Python aggregate job; browser 21 tests / 2 failures / 6 errors | Hosted acceptance failure |\n| 2026-12-08 | Same PR head | CodeQL and dependency audit in run `47783200749` | Both succeeded | Hosted security CI |\n\n

## Live repository checkpoint — 2026-12-09

- Current `main`: `4cbfab8472bd433e6491b98d6290829dd8a01e5f`. PR #2068 head: `dcd55c130a0c5ac96bd91cbd7f4e3b3a6d789660`; GitHub compare reports 52 commits ahead / 3 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Do not merge until the branch is safely synchronized and revalidated.
- PR #2068 remains open, draft and unmerged. PR #2069 remains separate, open and unmerged. PR #2050 is closed/merged; its historical CI defects are not treated as current passes. Current open PR list also includes #2097 and #2098 for bounded reconciliation work; both are draft and unmerged.
- Exact-head GitHub Actions for #2068 head `dcd55c130a0c5ac96bd91cbd7f4e3b3a6d789660`: run `48021108420`, focused job `147322131449`, Python 3.12.16. Commands `PYTHONPATH=. python tests/test_document_intelligence.py` (48), `PYTHONPATH=. python tests/test_research_inspector.py` (35), `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` (13), and `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` (17) all exited 0; total 113/113. This is hosted CI, not local execution.
- Same head: CodeQL run `48021108379` passed; dependency audit run `48021108392` passed. Full Tests run `48021108420`, job `147322131038`, failed at frontend UX/accessibility contract: 229 tests, 31 failures, 12 errors (exit 1). Non-database run `48021108374`, job `147322131172`, failed at the same frontend Arabic/English UX contract (exit 1). Browser run `48021108555`, job `147322154174`, failed: 21 tests, 2 failures, 6 errors (exit 1); explicit assertions include outdated research-controls selector/Arabic subtitle contract and history-filter focus loss. These are not accepted or waived.
- Live main source read-back confirms `app.py` imports `load_source_match_evidence` and the answer trust-tier helper. PR #2068 contains the separate source-matched retrieval SQL, exact packet/source/version checks, test-firm/policy gates, and 17 synthetic retrieval tests. The PR implementation remains distinct from ordinary verified-corpus retrieval; do not relax `verified_corpus`, production, or lawyer-review gates.
- Current main's four project documents still show the 2026-11-28 baseline; the newer project-state records exist on the unmerged #2068 branch, not on main. This checkpoint is appended to the existing PR branch only. It does not certify main or resolve the stale base.
- Local checkout attempt `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` failed with exit 128: `Could not resolve host: github.com`. No local repository tests were executed.
- #1903 remains provisionally 86% implementation; no percentage increase this run. Overall estimate remains the last recorded 76.8%, not independently recalculated. Independent review, branch synchronization, full UX/browser acceptance, test-firm isolation acceptance, owner-operated fictional-data pilot and legal rights/lawyer evidence remain outstanding. Pilot NOT READY.


## 2026-12-10 adapter rights-boundary change — pending verification

- Branch: `issue-1903-exact-version-retrieval-20261202`.
- Application commits: `b73699d540dacbdff8b1b98eb5c5c1e33dc9233a` (`tools/source_match_evidence.py`), `66db7bb6243af7486175b7e69b0527590e0c156f` (`tests/test_source_matched_candidate_retrieval.py`).
- Change: `load_source_match_evidence()` now rejects the latest packet unless its approved-use set equals exactly `{collection, storage, text_extraction, indexing, commercial_product_use, excerpt_display}` and `reuse_rights_allowed` is strict integer 1. This prevents adapter callers from receiving partial/unpermissioned packets without relying on downstream classification.
- Regression: `test_incomplete_rights_use_list_is_not_retrieved` now additionally asserts direct adapter return is None for the superseding incomplete revision.
- Execution: NOT RUN in this automation turn. No command, environment, or exit status is claimed. Awaiting GitHub Actions on exact head; prior 113/113 results apply only to previously recorded commits, not these new code commits.
- Local checkout remains unestablished; previous clone attempt failed DNS with exit 128. No local tests claimed.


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


## 2026-12-12 — #1903 direct-adapter evidence-gate regression (not yet executed)

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-12 | Adapter commit `63bc71315e20f7cdca9f15e0be468a464517910a` | GitHub contents read-back of `tools/source_match_evidence.py`; `fetch_commit_workflow_runs` for commit SHA | Adapter requires all five evidence flags to equal strict integer 1 and rejects identical original/independent-copy hashes. No workflow runs returned. | Source inspection only; tests not run |
| 2026-12-12 | Regression commit `625a4990c04d23f43ad29587d5f123466d623214` | Read-back of `tests/test_source_matched_candidate_retrieval.py`; `fetch_commit_workflow_runs` for commit SHA | Synthetic regression covers each failed evidence flag with all six approved-use rows present; no workflow runs returned. | Test added, not executed |
| 2026-12-12 | Local runtime attempt | Prior `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` exit 128 (`Could not resolve host: github.com`) | No local Python tests executed. | Environment blocker |

Do not transfer earlier 113/113 focused CI evidence to these new commits. Await a workflow tied to the new PR head before recording execution evidence.


## 2026-12-12 CI correction — synthetic fixture constraint

The first hosted run after the new direct-adapter gate regression exposed a fixture error, not an application failure: GitHub Actions run `48954189417`, focused job `150568205822`, Python 3.12.16. The first three commands passed (48 + 35 + 13 = 96); `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` ran 18 tests and failed one subtest with `sqlite3.IntegrityError: approved use requires affirmative reuse-rights evidence` when the test attempted to attach six use rows to a revision with `reuse_rights_allowed=0`.

Corrected regression commit `baa3763c7179950788f4c2c2f47c9e41b6635191`: only add the six use rows where the schema permits them; for the denied-rights case, retain no use rows, matching the schema trigger. Also added a byte-identical independent-copy hash regression. The correction has NOT been executed; `fetch_commit_workflow_runs` returned no run for this commit at inspection. Do not report a pass. Earlier failed run remains part of the ledger.


## 2026-12-13 live verification reconciliation

| Date | Ref / command | Environment / result | Classification |
|---|---|---|---|
| 2026-12-13 | GitHub compare `main...issue-1903-exact-version-retrieval-20261202` | Main `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; branch 85 ahead / 3 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. | Repository state; synchronization outstanding |
| 2026-12-13 | `fetch_commit_workflow_runs` for corrected commit `baa3763c7179950788f4c2c2f47c9e41b6635191`, events `pull_request` and `push` | No workflow runs returned for either event. | Corrected synthetic tests NOT EXECUTED |
| 2026-12-13 | GitHub read-back of `tools/source_match_evidence.py` at main and corrected PR commit | Main does not yet contain strict all-positive evidence flags, exact six-use set enforcement, or byte-distinct independent-copy hash guard; PR branch does. | Source inspection only; no execution claim |
| 2026-12-13 | Local checkout attempt (previously recorded) | `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` exited 128: DNS could not resolve github.com. | No local tests |

Do not reuse the earlier 113/113 focused CI result as evidence for corrected commit `baa3763c...`. The earlier run `48954189417`, job `150568205822`, had one candidate-test fixture error; the schema correctly rejected approved-use rows on a denied-rights revision. The corrected fixture commit remains unexecuted.


## 2026-12-14 exact-head CI ledger

| Date | SHA / workflow | Command / environment | Result |
|---|---|---|---|
| 2026-12-13 (observed 2026-12-14) | PR #2068 head `422ed2509aad613a3a52ee98e34f966e6072b1a2`; run `49089040352`, job `151001119393` | Ubuntu 26.04, Python 3.12.16; `PYTHONPATH=. python tests/test_document_intelligence.py` (48), `PYTHONPATH=. python tests/test_research_inspector.py` (35), `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` (13), `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` (19) | 115 passed; all four exit 0 |
| 2026-12-13 (observed 2026-12-14) | Full Tests job `151001119740` | GitHub-hosted CI, same PR head | Failed at frontend UX/accessibility step 9; 229 tests, 31 failures, 12 errors; exit 1 |
| 2026-12-13 (observed 2026-12-14) | Non-database job `151001119101` | GitHub-hosted CI, same PR head | Failed at frontend Arabic/English UX step 11; exit 1 |
| 2026-12-13 (observed 2026-12-14) | Browser job `151001135329` | Chromium acceptance, synthetic disposable data | Failed; exit 1 |
| 2026-12-13 (observed 2026-12-14) | CodeQL run `49089040349`; dependency audit `49089040358` | GitHub Actions | Both success |
| 2026-12-14 | Local clone | `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` | Exit 128; `Could not resolve host: github.com`; no local tests |

The focused run includes the corrected candidate-retrieval tests (19) and must not be conflated with aggregate release acceptance. Main `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; PR branch is 89 ahead / 3 behind at this checkpoint.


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


## 2026-12-17 direct adapter gate regression — pending CI

- Important branch distinction from live read-back: the PR #2068 head is `issue-1903-exact-version-retrieval-20261202`, not the similarly named `issue-1903-source-matched-candidate-retrieval` branch. The actual PR adapter already requires all five gates to equal 1 and the exact six-use set; an earlier comparison against main/stale branch had incorrectly suggested this code was absent on the PR head.
- Added a narrowly scoped synthetic test on the actual PR head: `test_adapter_rejects_each_nonaffirmative_evidence_gate_directly`. It creates a later revision with one of the five flags denied (including schema-valid no-use rows when reuse is denied) and asserts direct `load_source_match_evidence()` returns None.
- Test commit: `7bce4ac359129b6cc9d338474d811f4865cfa732`. GitHub Actions lookup for this SHA returned no `pull_request` runs at 2026-12-17 10:18 +0200. No local checkout/runtime; no tests executed. The prior 115/115 result belongs to an earlier SHA and does not verify this regression.
- Main tip `a402efba880c7c0a031c5c992a4a8c9931ddf329`; compare main...PR #2068 remains 101 ahead / 5 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No rebase/merge.
- #2068 and #2069 remain draft/unmerged; #2050 remains merged. #1903 remains 86% provisional (0 pp); overall historical 76.8% (0 pp). Pilot NOT READY. No production or `verified_corpus` relaxation.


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


## 2026-12-21 — live main comparison and exact-head CI

| Date | SHA / workflow | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-12-21 | `main` `e1fcdffa11aae21293820ebd892dbbd5e1b84a25`; PR branch `issue-1903-exact-version-retrieval-20261202`; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431` | GitHub compare `main...issue-1903-exact-version-retrieval-20261202` | 118 ahead / 9 behind. No rebase or merge. | Repository state |
| 2026-12-21 | Commit `e33e63017df68b3b2efb0c83ebc12eb6962f509a`; Tests run `50601256882`, focused job `156136480191` | `PYTHONPATH=. python tests/test_document_intelligence.py`; `PYTHONPATH=. python tests/test_research_inspector.py`; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py`; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` | GitHub-hosted Python 3.12.16: 48 + 35 + 13 + 20 = **116 passed**; all four commands exit 0. | Exact-head focused CI pass |
| 2026-12-21 | Same commit; Tests job `156136480502` | Full Tests workflow | Frontend UX/accessibility step 9 failed; 229 tests, 31 failures, 12 errors; exit 1; later sequential steps skipped. | Exact-head aggregate CI failure |
| 2026-12-21 | Same commit; Non-database run `50601256947`; Browser run `50601256878` | Workflow run lookup | Both completed with failure. | Exact-head CI failure |
| 2026-12-21 | Same commit; CodeQL run `50601256866`; dependency audit run `50601256879` | Workflow run lookup | Both completed successfully. | Exact-head security CI |
| 2026-12-21 | Container runtime | `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` | Exit 128: `Could not resolve host: github.com`; no local checkout/tests. | Local runtime blocker |

Adapter source blob `b4784a32232c4da33e56f9574c7afffcca2c2516`; candidate retrieval test blob `ea6ab68f03ee4292226594e4dfa28f3f539235aa`. These are source read-back identities, not test execution evidence. PR #2050 description records tests not run by author; historical CI must remain separately classified.


## 2026-12-22 verified checkpoint

2026-12-22 exact-head CI and repository state: PR #2068 head 14d4defa6906fdee05b87a44ca1e45ef86736b8c. Tests run 50763595609: focused job 156648743647 passed; environment GitHub-hosted Ubuntu, Python 3.12.16; commands and outcomes: PYTHONPATH=. python tests/test_document_intelligence.py (48 tests, OK, exit 0); PYTHONPATH=. python tests/test_research_inspector.py (35, OK, exit 0); PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py (13, OK, exit 0); PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py (20, OK, exit 0). Total 116/116. Aggregate job 156648744368: frontend UX/accessibility step 9 failed; 229 tests, 31 failures, 12 errors; exit 1; later steps skipped. Non-database run 50763595586 failed; Browser run 50763595608 failed; CodeQL run 50763595589 and dependency audit 50763595594 passed. These results apply to PR head 14d4... only. Current compare main d94222bd7e2bb3de8d0d030ba47554926771b628...PR branch: 122 ahead / 12 behind; merge base 7b7a5b7bdfea1a85d9ded39da4053e8c91310431. Adapter blob b4784a32232c4da33e56f9574c7afffcca2c2516; synthetic test blob ea6ab68f03ee4292226594e4dfa28f3f539235aa. No local tests; local DNS/checkout blocker persists. No code changes or completion claim in this checkpoint.


## 2026-12-23 live GitHub checkpoint

- Live repository metadata: public repository, default branch `main`. Issue #1903 remains open; PR #2068 remains open, draft, and unmerged. Current PR head: `dd448eb1cfe8285a231707e0f8de7a7e3c7b2bb6`; base SHA: `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`.
- Current main SHA: `d94222bd7e2bb3de8d0d030ba47554926771b628`. Live compare main...PR: 126 ahead / 12 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No rebase, merge, or force update performed.
- Adapter read-back: PR blob `b4784a32232c4da33e56f9574c7afffcca2c2516`; main blob `6103ea7c11bbac6ebf3a02c8437c56cd91a8028b`. Main validates flag types but does not require all five flags to equal 1 and permits an incomplete/empty approved-use set. PR additionally requires all five affirmative flags, exact equality to the six-use allowlist, and byte-distinct independent-copy hash. Preserve the PR's stricter trust boundary when synchronizing.
- Synthetic candidate retrieval test blob: `ea6ab68f03ee4292226594e4dfa28f3f539235aa`. It contains adapter, exact identity, evidence/rights, matter isolation, and test-firm/production boundary regressions. No production or `verified_corpus` relaxation.
- Exact current PR-head CI: run `51008754093`; focused job `157479418760` succeeded, and focused steps for document intelligence, research inspector, answer tier, and candidate retrieval all concluded success. Aggregate job `157479418123` failed at step 14, responsive workspace layout regression; earlier frontend UX contract step 9 succeeded on this run. Non-database run `51008754150` and Browser run `51008754122` failed; CodeQL `51008754166` and dependency audit `51008754077` passed. Focused job step summaries are green; exact per-module counts were not returned in the step-summary payload for this run, so do not restate 116/116 as a newly confirmed count for this head.
- PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Historical workflows: dependency audit `46244139995` and CodeQL `46244140007` passed; Non-database `46244139990`, Tests `46244140013`, and Browser `46244140091` failed. The PR description says tests were not run during authoring; historical CI is separate evidence.
- Local checkout/test blocker remains unresolved. No local tests were run in this session. Prior direct Git connection failed with exit 128 because DNS could not resolve github.com. GitHub-hosted CI is the only test execution evidence available.
- Estimates unchanged: #1903 86% (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall historical estimate 76.8% (0 pp; not recalculated). Pilot NOT READY. No production enablement, lawyer-verification promotion, or Law 14/2025 activation.

## 2026-12-25 live checkpoint — repository connector verification

- Repository default branch `main` is `d94222bd7e2bb3de8d0d030ba47554926771b628` (commit: “Fix macOS launcher executable mode and port validation coverage (#2121)”). PR #2068 remains open, draft, unmerged; head `6acd2f2fc36de10837d61ac335baeb727c5f1b65`, base `main`. GitHub compare `main...issue-1903-exact-version-retrieval-20261202`: diverged, 145 ahead / 12 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Do not blind-rebase.
- Issue #1903 remains open (updated 2026-12-24 08:48:19Z; 31 comments). Acceptance still requires exact version/source binding, full evidence and six-use rights package, test-firm-only candidate retrieval, and no production or ordinary `verified_corpus` relaxation.
- Current PR adapter blob at head `6acd2f2...`: `b08c5836f28e7934cd46382cbd6b165bfa6ba754`. It selects the newest evidence revision for the requested version before validating source identity, uses a LEFT JOIN for independent-copy lookup, rejects source/version mismatch and byte-identical independent-copy hashes, requires all five evidence flags to be integer 1, and requires the exact six-use set. Current PR synthetic test blob: `cf878c91a109d63d3caaf56d4225289a97f67972`; the regression includes a newer conflicting-source revision. This is source inspection, not a new test execution.
- Exact-head Actions for `6acd2f2...`: Tests run `51549072194`, focused job `159316354887` succeeded; aggregate job `159316354395` failed at step 14 “Test responsive workspace layout regression contract”. Non-database run `51549072132`, job `159316353840`, failed at step 12 “Test deployment preflight”. Browser run `51549072252`, job `159316429323`, failed at step 8 browser acceptance. Dependency audit run `51549072177`, job `159316354357`, failed at step 5 dependency audit. CodeQL run `51549072230` succeeded. The focused job status is success; this lookup did not expose individual test counts or logs, so do not assert 116/116 for this run.
- PR #2050 is closed and merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Its PR body says tests were not run during authoring. It is historical; do not reopen absent a concrete regression.
- Local runtime attempt: `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` from the available container failed, exit 128: DNS could not resolve `github.com`. No local checkout or local tests. GitHub connector was usable for read operations; no application code was changed this run.
- Progress: #1903 remains 86%; overall historical estimate 76.8%; legal/compliance 43%; business readiness 28%. Change this run: 0 percentage points. No production access, `verified_corpus` relaxation, lawyer-verification promotion, or Law 14/2025 activation. Pilot NOT READY.
- Next: obtain a real Git runtime; reconcile 12 main-only commits while preserving PR adapter safeguards; inspect failing workflow logs and fix workspace layout, deployment-preflight fixture, browser acceptance, and dependency audit independently; rerun exact-head focused and aggregate acceptance. Keep PR #2068 draft/unmerged.


## 2026-12-26 exact-head checkpoint

- Current main: `d94222bd7e2bb3de8d0d030ba47554926771b628`. PR #2068 branch `issue-1903-exact-version-retrieval-20261202` now points to `465991eca88871831556a502e0231f01ffd10db3`; compare against main: **152 ahead / 12 behind**, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. PR #2068 remains open, draft, and unmerged. No rebase, force-push, or merge performed.
- P0 adapter unchanged at blob `b08c5836f28e7934cd46382cbd6b165bfa6ba754`; retrieval regression module blob `cf878c91a109d63d3caaf56d4225289a97f67972`. Read-back confirms version-wide latest evidence selection, source/document identity checks, LEFT JOIN independent-source lookup, five integer-1 evidence gates, exact six-use set, distinct source/copy identity and SHA-256, date/hash binding, and credential-free evidence URL. Candidate retrieval remains a separate test-firm-only scope; ordinary `verified_corpus` query remains unchanged.
- New CI-contract fix: commits `c0690a63edc1858dfe90d6fb09e03d212de2b19a`, `a4194022f8c6525db914e116b7fd217f4ef8dfb8`, and `465991eca88871831556a502e0231f01ffd10db3` update `tests/test_workspace_layout_regression.py` to read locally linked CSS assets as well as `static/index.html`. Current main moved workspace rules to `static/design-tokens.css` (blob `92f1e8fae3b949f3d27cd230dbc911cca6f1df9d`), while the test previously inspected only the HTML shell. This explains the exact aggregate failure at responsive-layout step 14. The updated test has **not** yet been executed; no success is claimed.
- Prior exact head `f6df5158e3f62354c39e29b7cf6c1ab106fefc62`, Tests run `51756397883`: focused job `160001063817` passed 48 document-intelligence + 35 research-inspector + 13 answer-tier + 21 source-matched retrieval tests = **117/117**, all four commands completed. Aggregate job `160001063491` failed only at responsive workspace layout contract step 14 (226 tests, 29 failures, 12 errors). Non-database job `160001063258` failed deployment preflight because its fixture omitted `COPILOT_IDENTITY_RATE_LIMIT_KEY` (required non-placeholder value >=32 bytes). Browser job `160001063504` failed (21 tests, 2 failures, 6 errors). Dependency audit job `160001063374` failed: `pypdf==7.1.0`, `CVE-2026-150312`, fixed version 7.2.0. CodeQL jobs `160001063333`, `160001063659`, `160001063662` passed.
- A current open Dependabot PR #2118 proposes `pypdf 7.4.1`; its dependency audit and CodeQL passed, but Tests and Browser acceptance failed. Do not treat the dependency bump as merged or fully accepted. PR #2125's current run also has Tests, Browser and dependency audit failures while CodeQL passed.
- PR #2050 is closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Its historical CI: focused source-trust subjob passed 48+35+13 = 96 tests; aggregate Tests failed (226 total, 29 failures, 12 errors); non-database safety failed frontend Arabic/English UX; Browser failed (21 tests, 2 failures, 6 errors); CodeQL and dependency audit passed. PR description explicitly states authoring tests were not run. No reopening warranted absent a concrete regression.
- Local checkout remains unavailable. GitHub connector/API reads and commits work, but Git clone previously failed with exit 128 / DNS resolution; codeload archive retrieval was inaccessible. No local Python tests were run. New test-contract commits have no returned Actions run at inspection.
- #1903 implementation estimate remains **86%** (0 pp); overall historical estimate remains **76.8%** (0 pp). Legal/compliance 43%, business readiness 28%; pilot **NOT READY**. No production access, `verified_corpus` relaxation, lawyer-verification promotion, or Law 14/2025 activation.


Exact commands from the focused job: `PYTHONPATH=. python tests/test_document_intelligence.py` (48), `PYTHONPATH=. python tests/test_research_inspector.py` (35), `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` (13), `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` (21). The four focused commands passed on head `f6df5158e3f62354c39e29b7cf6c1ab106fefc62`; the layout-contract test fix on `465991eca88871831556a502e0231f01ffd10db3` is unexecuted. Do not transfer prior results to the new head.

## 2026-12-26 follow-up — CI fixture corrections

- Commit `58b6267afa9558a9a0eea16092dd6ffdcdcefaf8` updates only the synthetic environment in `tests/test_deployment_preflight.py` to supply a dedicated fixture-only `COPILOT_IDENTITY_RATE_LIMIT_KEY` of at least 32 bytes. The production preflight requirement and validation logic are unchanged; this does not introduce a real secret or weaken the gate.
- The previous head's Non-database run `51920751408` / job `160527160748` failed specifically at `Test deployment preflight` because this fixture omitted the required key. This fix is committed but has not yet been verified by a new exact-head run.
- Workspace layout test contract fix remains in `tests/test_workspace_layout_regression.py` blob `2b6f4ce257843c9c9ef2d03b78ff853adf13a5c3`; it reads linked local CSS as well as the HTML shell. No exact-head test result is yet available for either fixture correction.
- P0 application adapter/retrieval implementation is unchanged; prior focused suite remains 117/117 on `f6df5158e3f62354c39e29b7cf6c1ab106fefc62` only. Do not transfer this result to later commits.


## 2026-12-26 follow-up — exact CI triage after stylesheet-aware test

- On documentation/test head `a1a6dd7f2963db28ba461b66c0a0c08003ada2e0`, Tests run `51920751391`: focused job `160527161548` passed all four commands (48 document intelligence + 35 research inspector + 13 answer-tier + 21 candidate-retrieval = **117/117**). Aggregate job `160527160977` still failed its 21-test workspace-layout contract, now with **3** stale assertions after the stylesheet loading correction: expected answer-tab font size 11px (current CSS is 12px), expected demo banner 10px (current CSS is 12px), and expected research topbar hidden (current main CSS explicitly displays it). The original three-column layout assertion passed after linked CSS was included.
- Commit `9d9e487c6bad0c380fe92f5443c136e7085cd06e` updates those three static test expectations to match the current main stylesheet's 12px values and visible topbar; no product CSS/behavior changed. This is not yet tested on the new head.
- The previous Non-database run `51920751408` / job `160527160748` failed deployment preflight because the separate-database test fixture omitted `COPILOT_IDENTITY_RATE_LIMIT_KEY`. Fixture-only correction commit `58b6267afa9558a9a0eea16092dd6ffdcdcefaf8` supplies a distinct synthetic value >=32 bytes; preflight production checks are unchanged and the correction is unverified.
- Browser run `51920751397` and CodeQL run `51920751326` were cancelled; dependency audit `51920751319` failed on the existing `pypdf==7.1.0` / `CVE-2026-150312` finding. No CI run is currently returned for the newest test/docs commits. Do not treat earlier 117/117 as current-head evidence.
