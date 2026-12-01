# AI Task Board — Legal for Today

Checkpoint: 2026-12-01. Estimates are implementation progress, not release readiness.

| Priority | Task | Status | Next acceptance |
|---|---|---|---|
| P0 | #1903 source-matched retrieval integration | **80% draft implementation**; focused CI passed 61 tests at head `c7fa9e9`; two ask-path regressions at `2791057` pending CI | Confirm latest CI, sync/review branch, full UX/browser acceptance, staging/legal review |
| P0 | #1902 source-status classifier | Merged (`aa4081bb36c2455858950274ff718627231c87b4`) | Integrated prerequisite; end-to-end review remains in #2051 |
| P0 | Tenant/storage security acceptance | Outstanding | Supported runtime, tenant regressions, recovery/staging evidence |
| P0 | Legal rights/authenticity/status/lawyer review | Outstanding; lawyer verification remains 0 | Explicit rights and independent lawyer review; no Law 14/2025 activation |
| P1 | Frontend UX/browser/accessibility | Failing CI | Resolve frontend contract (227 tests: 31 failures, 12 errors) and browser acceptance (21 tests: 2 failures, 6 errors) |
| P1 | MFA/SMTP/staging acceptance | Outstanding | Real staging acceptance |
| P1 | Corpus coverage/provenance report | Outstanding | Reconcile coverage and provenance |

## Operating rules
- Source read-back/static review is not test execution.
- Record exact SHA, runtime, command, exit status and output.
- Do not loosen verified-corpus, rights, or tenant-isolation policy.
- No merges without authorization.

## 2026-12-01 checkpoint
- Main: `c2c9b495f63315b354aba6a126db019808051007`.
- PR #2051 is 22 commits behind main and 34 commits ahead; GitHub reports mergeable, but no synchronization or merge was performed.
- Focused CI at `c7fa9e97101c298f15d03f01f9d7c340a1387eda`: 61 tests passed; CodeQL and dependency audit passed. Full UX/browser failures remain.
- Added production and non-allowlisted-firm `ask()` tests at `2791057353d8de85341e251a60ac454fb1ab8b31`; CI pending.
- Whole-project estimate remains repository-recorded 76.8% (not revalidated); pilot NOT READY.
