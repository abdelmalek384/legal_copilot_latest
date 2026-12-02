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
