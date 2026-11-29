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
