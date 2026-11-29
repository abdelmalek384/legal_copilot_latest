# AI Task Board — Legal for Today

Checkpoint: 2026-11-28. Continuity baseline merged in #2048 (`2a16454`). Estimates are task-oriented, not release readiness.

| Priority | Task | Status | Next acceptance |
|---|---|---|---|
| P0 | #1903 source-matched corpus adapter/retrieval integration | <escape>65% draft implementation; tests authored and SQL sanity checked, CI pending</escape>; target identified | Exact evidence package bound to version/source; gated candidate query; CI/security matrix wired; exact-head CI and Python 3.12 regressions must pass |
| P0 | #1902 source-status classifier dependency | Draft/unmerged | Review exact-head tests/CI and earlier blockers before integration |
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
