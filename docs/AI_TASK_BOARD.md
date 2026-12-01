# AI Task Board — Legal for Today

Checkpoint: 2026-12-01. Estimates are task-oriented, not release readiness.

| Priority | Task | Status | Next acceptance |
|---|---|---|---|
| P0 | #1903 source-matched corpus adapter/retrieval integration | 80% draft implementation; exact-head focused CI passes 61 tests across three modules | Review, full UX/browser acceptance, legal/staging acceptance |
| P0 | #1902 source-status classifier dependency | Merged (#1902; merge commit `aa4081bb36c2455858950274ff718627231c87b4`) | Prerequisite merged; integration remains in #2051 |
| P0 | Tenant/storage security acceptance | Outstanding | Supported runtime, exact regression, live adapter/recovery evidence |
| P0 | Legal rights, authenticity, status and lawyer review | Outstanding | Explicit rights and reviewer evidence; lawyer verification 0 |
| P1 | MFA/SMTP/staging acceptance | Outstanding | Real staging acceptance |
| P1 | Browser/accessibility/two-firm acceptance | Outstanding | Exact-head browser suite and manual firm workflow |
| P1 | Corpus coverage/provenance report | Outstanding | Reconcile corpus scope and provenance |

## Operating rules
- Source read-back/static review is not test execution.
- Record SHA, runtime, command, outcome and execution context.
- Do not loosen verified-corpus or tenant-isolation policy.
- Avoid main writes; branch and PR integration.


## 2026-11-29 update
- #1903 retrieval integration is drafted in PR #2051; acceptance remains incomplete pending exact-head CI and review. This task-level estimate does not increase overall release readiness.


## 2026-11-30 update
- PR #2051 contains additional synthetic regressions and test corrections, but exact-head test execution is not yet confirmed. Keep #1903 at 65% draft implementation; no acceptance percentage increase.
- PR #2050 merged as `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Current main HEAD: `41f0306b7f344148a608570fdddd3144dc910c6b`; app-file blob SHA `511d5a7b86c240cca2fd455a300e96c725567800`.
- Overall readiness is unchanged; pilot remains NOT READY.


## 2026-11-30 CI update
- Exact-head focused source-trust CI passed: 35 research-inspector tests, 13 source-matched answer-tier tests and 13 retrieval tests (Python 3.12.16).
- CodeQL/Bandit and dependency audit passed. Full frontend UX contract and browser acceptance remain failing; no overall project-readiness increase.


## 2026-12-01 update
- #1903 stays **80% draft implementation**. Exact PR head `c7fa9e97101c298f15d03f01f9d7c340a1387eda` focused CI: 61 tests passed (35 research inspector, 13 answer-tier, 13 candidate retrieval); CodeQL and dependency audit passed.
- Two additional ask-path regressions committed at `2791057353d8de85341e251a60ac454fb1ab8b31`; CI queued/pending, not counted as passed.
- PR #2051 is 22 commits behind main `c2c9b495f63315b354aba6a126db019808051007`; full frontend UX and browser acceptance remain failed. No sync or merge made.
- Whole-project estimate stays 76.8% (repository-recorded, not revalidated); pilot NOT READY.
