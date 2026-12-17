# Test Ledger — Legal for Today

Evidence log; no retroactive certification.

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-11-28 | Baseline `60b2ebd0d2a0940c904a6ac6afb54a4ac221fcec` | Source read-back of adapter, docs, issue #1903, PR #1902 | No tests executed | Inspection only |
| 2026-11-28 | Continuity docs #2048 merged `2a16454c52e660156d9fe7c6634678c442706db6` | GitHub merge response | Merge confirmed; documentation-only | Integration evidence |
| 2026-11-28 | #1903 code investigation | GitHub read-back: schema migrations 0005/0006, adapter, storage test, trust helper, provenance trace | Integration gap located; clone attempt failed DNS; tests not executed | Inspection/blocker |

## Evidence requirements
Record exact commit SHA, supported runtime, command, exit status, test output/count, and whether local or CI. Separate source inspection, synthetic harnesses, CI, staging, and live acceptance. Never claim unexecuted tests passed.

| 2026-11-29 | PR #2051 head `9c8b5a92640f7c9b3b51f3cace00cbb458daf2de` | Draft implementation and synthetic tests; workflow command `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` is registered in `.github/workflows/tests.yml` and security matrix. Local checkout attempt: `git clone --depth 1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_today` | Not executed locally; clone failed (DNS resolution). CI not yet confirmed. | Implementation/CI-pending |

| 2026-11-29 | PR #2051 head `8f1c87c12b94be7dcccabcc900836a60c6914feb` | Standalone SQLite sanity check using the candidate-query SQL and minimal synthetic schema (Python 3.13.5; SQLite 3.46.1) | Query parsed and returned 1 synthetic candidate row; **not** full app, migration, or repository test evidence. GitHub CI remains unconfirmed. | SQL-only sanity |

| 2026-11-29 | PR #2050 head `5f5d3262f63e37a81b1fb734825b787e83b686a4`; workflow runs `46243971785`, `46243971831` | GitHub Actions exact-head logs: `tests/test_research_inspector.py` (35 tests, PASS); `tests/test_firm_test_source_matched_mode.py` (13 tests, 1 FAIL in nested-packet fixture); `test` job reported 226 tests, 29 failures/12 errors in frontend UX contract; non-database job reported source permission register, acquisition readiness, legal release readiness, and collection pipeline steps PASS, but frontend UX contract FAIL. Dependency audit PASS; CodeQL/browser runs still in progress at read-back. | Exact SHA 5f; follow-up fixture commit `af9a9c3c50caf9435ead45305f43b81c40dc931f` fixes the nested packet test fixture; no exact-head rerun evidence yet. | CI partial / failures |

| 2026-11-29 | PR #2050 head `af9a9c3c50caf9435ead45305f43b81c40dc931f`; run `46244140013` | GitHub Actions focused `ai1-source-trust-focused` job: document intelligence, research inspector, and source-matched answer-tier tests all PASS; source-matched tier module ran 13 tests, OK. Full test job: frontend UX contract FAIL (reported 226 tests, 29 failures/12 errors). Non-database job: frontend Arabic/English UX contract FAIL; dependency security audit PASS. CodeQL and browser acceptance still in progress at read-back. | Exact-head focused source-trust job PASS; repository overall CI remains FAIL/incomplete due unrelated UI contracts and pending checks. | CI partial |


| 2026-11-30 | PR #2051 superseded head `b597323b184757075c8b4154402b420c563112a1`; run `46392412783` | GitHub Actions Python 3.12.16 focused command `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` | 11 tests; 1 error: the incomplete-use test attempted to DELETE from the append-only approved-use table. Test was corrected in subsequent commits by inserting a new evidence revision; no overall PASS claimed for this run. | CI failure / test correction |

| 2026-11-30 | PR #2051 superseded head `b597323b184757075c8b4154402b420c563112a1`; run `46392412783` | `python tests/test_frontend_ux_contract.py` | 227 tests, 31 failures, 12 errors. The non-database safety run `46392412726` also failed this frontend UX contract. | CI failure |

| 2026-11-30 | PR #2051 superseded head `b597323b184757075c8b4154402b420c563112a1`; runs `46392412616`, `46392412633`, `46392412591` | Dependency audit; browser acceptance; CodeQL | Dependency audit PASS. Browser acceptance and CodeQL were cancelled after branch advancement; no results claimed. | CI partial |

| 2026-11-30 | PR #2051 head `ccf6ff4534ba6f7a58e744a70fdb3cecff724fbf` | GitHub commit read-back; test module amended with public-search dispatch, matter-scope refusal, date binding, rights-denied latest revision, and source-ID mismatch regressions | Exact-head workflow run not yet visible; local clone blocked by DNS (`github.com` resolution failure). Tests not executed at this head. | Implementation / CI pending |

| 2026-11-29 | PR #2051 head `46e2103e44a06851806fa38e6671654d4913ca87`; runs `46244233639`, `46244233674`, `46244233657`, `46244233715`, `46244233689` | Focused trust job, non-database safety, browser acceptance, CodeQL, dependency audit | Research inspector: 35 tests, 1 failure; source permission register: 44 tests, 1 failure (empty-ID message contract); browser: 21 tests, 2 failures and 6 errors; CodeQL: 3 jobs PASS; dependency audit PASS. These runs predate PR #2050 merge. | CI partial / failures |


| 2026-11-30 | Main read-back | Commit search and compare: current main HEAD `41f0306b7f344148a608570fdddd3144dc910c6b`, 7 commits ahead of #2050 merge commit `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96` | Current main ref confirmed; this is repository metadata, not test evidence. | Source read-back |


| 2026-11-30 | PR #2051 head `4485adc60696d0e226eb6cee36a1b81ad198bc78`; run `46393171883`, job `141760428326` | GitHub Actions Python 3.12.16: `PYTHONPATH=. python tests/test_research_inspector.py`; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py`; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` | 35 + 13 + 13 tests, all OK (61 total; exit success in focused job). Includes both public-search runtime dispatch paths and fail-closed regressions. | CI PASS (focused) |

| 2026-11-30 | PR #2051 head `4485adc60696d0e226eb6cee36a1b81ad198bc78`; runs `46393171883`, `46393171897` | `python tests/test_frontend_ux_contract.py` in full and non-database jobs | Frontend UX contract: 227 tests, 31 failures, 12 errors; both jobs fail. | CI failure |

| 2026-11-30 | PR #2051 head `4485adc60696d0e226eb6cee36a1b81ad198bc78`; run `46393171876` | Browser acceptance suite with pinned Chromium and synthetic disposable data | 21 tests; 2 failures, 6 errors. | Browser acceptance failure |

| 2026-11-30 | PR #2051 head `4485adc60696d0e226eb6cee36a1b81ad198bc78`; runs `46393171867`, `46393171904` | CodeQL/Bandit and dependency audit | CodeQL (JS/TS and Python analysis) and Bandit jobs PASS; dependency audit PASS. | CI PASS |


## 2026-12-01 exact-head verification update

| Date | Commit / scope | Command or evidence | Outcome | Classification |
|---|---|---|---|---|
| 2026-11-30 | PR #2051 head `c7fa9e97101c298f15d03f01f9d7c340a1387eda`; Tests run `46393563768`, focused job `141761755867` | GitHub Actions Python 3.12.16: `PYTHONPATH=. python tests/test_research_inspector.py`; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py`; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` | 35 + 13 + 13 tests, all OK; focused job exit success. | CI PASS (focused) |
| 2026-11-30 | PR #2051 head `c7fa9e97101c298f15d03f01f9d7c340a1387eda`; runs `46393563768`, `46393563657` | `python tests/test_frontend_ux_contract.py` in full/non-database jobs | 227 tests, 31 failures, 12 errors; both jobs failed. | CI failure |
| 2026-11-30 | PR #2051 head `c7fa9e97101c298f15d03f01f9d7c340a1387eda`; run `46393563711` | Pinned Chromium browser acceptance, synthetic disposable data | 21 tests, 2 failures, 6 errors. | Browser acceptance failure |
| 2026-11-30 | PR #2051 head `c7fa9e97101c298f15d03f01f9d7c340a1387eda`; runs `46393563699`, `46393563789` | CodeQL and dependency audit | CodeQL PASS; dependency audit PASS. | CI PASS |
| 2026-12-01 | PR #2051 head `16dc4ef86ffadd576d890fbb94f36eb56ff19802` (includes commit `2791057353d8de85341e251a60ac454fb1ab8b31`) | GitHub Actions Python 3.12.16: 48 document intelligence, 35 research-inspector, 13 answer-tier, 15 retrieval tests | 111 total passed; new production override and wrong-firm `ask()` regressions passed. | CI PASS (focused) |

Local checkout/test execution remains blocked by DNS/network resolution. The focused CI pass above does not clear the full UX/browser acceptance failures or pilot/legal gates.


## 2026-12-01 current-head checkpoint

- Exact PR #2051 head `16dc4ef86ffadd576d890fbb94f36eb56ff19802`; run `46608482985`, focused job `142507272664`: 48 document-intelligence, 35 research-inspector, 13 answer-tier, and 15 retrieval tests (111 total) passed under Python 3.12.16. The two new ask-path isolation tests passed.
- UX contract failed in full and non-database jobs: 227 tests, 31 failures, 12 errors. Current browser acceptance is still in progress; the prior head `c7fa9e9` browser run failed 21 tests (2 failures, 6 errors).
- Bandit and dependency audit passed. CodeQL analysis is still in progress.
- PR #2051 remains 22 commits behind main; local test execution blocked by DNS/network. #1903 estimate is 82% draft implementation; no overall readiness increase.


| 2026-12-01 | PR #2051 code-equivalent head `16dc4ef86ffadd576d890fbb94f36eb56ff19802`; browser rerun job `142508524150` | Pinned Chromium acceptance against synthetic disposable data | 21 tests; 2 failures, 6 errors. | Browser acceptance failure |

| 2026-12-01 | PR #2051 code-equivalent head `16dc4ef86ffadd576d890fbb94f36eb56ff19802`; CodeQL jobs `142508548416`, `142508633673` and Bandit job `142508549354` | GitHub Actions security analyses | Python CodeQL PASS, JavaScript/TypeScript CodeQL PASS, Bandit PASS. | CI PASS |

| 2026-12-01 | PR #2051 code-equivalent head `16dc4ef86ffadd576d890fbb94f36eb56ff19802`; dependency audit run `46608482975`, job `142507273064` | GitHub Actions dependency audit | PASS. | CI PASS |

Branch synchronization was attempted through GitHub ref API but not completed; compare read-back remains 22 commits behind and 45 ahead. No rebase or merge is claimed.


| 2026-12-01 | PR #2051 commit `f7a9fa4735df462102fca2f5ac30970094b101ca` | Added a positive synthetic `ask()` integration regression asserting the explicit `source_matched` trust-tier label and `verified=0`/`in_force=0` output; workflow run not yet visible. | Not yet executed at this commit. | CI pending |


## 2026-12-17 P0 adapter gate correction — not yet executed

- Live inspection found a mismatch between the documented adapter guarantees and `tools/source_match_evidence.py`: the adapter accepted zero-valued evidence flags and a partial/empty approved-use list, relying on downstream candidate filtering. This violated the direct adapter fail-closed contract.
- Commit `4b4383cc201da0620007d31485ac1dac88f5154f`: adapter now requires all five evidence flags to be strict integer 1 and the approved-use set to equal all six allowed uses exactly (no missing, duplicate, or extra use).
- Commit `83fb26c68f1b15acf9468cc142ba5e9ef31bbc3b`: added a direct-adapter assertion for a superseding incomplete-rights revision.
- Commit `0bc0687a75ad911311534c8ff88feb1408108764`: added synthetic direct-adapter regressions for each of the five evidence flags, including schema-valid handling when reuse rights are denied.
- Commands executed locally: none. Local checkout/runtime remains unavailable; no test result is claimed. GitHub Actions lookup for this exact commit returned no runs for both `push` and `pull_request` at 2026-12-17 10:16 +0200. CI status is therefore NOT RUN / NOT OBSERVED, not passed.
- Environment: GitHub repository Contents API only; no local Python runtime. The prior recorded clone failure remains DNS resolution for github.com (exit 128).
- Current main `a402efba880c7c0a031c5c992a4a8c9931ddf329`; compare main...PR branch `refs/pull/2068/head`: 101 ahead / 5 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No rebase/merge performed.
- PR #2068 remains draft/open/unmerged; PR #2069 remains draft/open/unmerged; PR #2050 is merged. #1903 remains 86% provisional (0 pp); overall historical estimate 76.8% (0 pp). Pilot NOT READY. No production, `verified_corpus`, lawyer-review, or Law 14/2025 relaxation.
