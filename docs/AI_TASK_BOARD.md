# AI Task Board — Legal for Today

Checkpoint: 2026-12-02. Main `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Estimates are task-oriented, not release-readiness scores.

| Priority | Task | Status | Next acceptance |
|---|---|---|---|
| P0 | #1903 source-matched corpus retrieval | 82% draft implementation on [PR #2068](https://github.com/abdelmalek384/legal_copilot_latest/pull/2068); exact-head CI pending | Python 3.12 focused tests on current head; exact packet/hit/provenance binding; matter-row exclusion; test-firm and separate-runtime isolation; local fictional-data Mac run |
| P0 | #1902 source-status classifier prerequisite | Merged at `aa4081bb36c2455858950274ff718627231c87b4` | Preserve classifier contract; no additional scope relaxation |
| P0 | Tenant/storage security acceptance | Outstanding | Supported runtime, cross-firm regression execution, recovery and restore evidence |
| P0 | Legal rights, authenticity, status and lawyer review | Outstanding; lawyer verification 0% | Explicit source-specific reuse rights and independent lawyer review; no inferred permissions |
| P1 | Frontend/browser/accessibility acceptance | Outstanding; prior browser suite failed | Fix research controls/Arabic UI and focus-retention failures; rerun browser suite |
| P1 | MFA/SMTP/staging acceptance | Outstanding | Real staging acceptance and documented operational controls |
| P1 | Corpus coverage/provenance report | Outstanding | Reconcile corpus scope, source coverage and version provenance |

## #1903 branch continuity

- PR #2051 is closed unmerged; its branch was 55 commits ahead and 129 behind current main. It is not the active integration branch.
- PR #2068 is based on current main and is 13 commits ahead, 0 behind at this checkpoint.
- Current `citation_provenance()` already loads the exact source/version evidence packet. The remaining gap addressed by #2068 is candidate retrieval plus strict packet-to-hit identity validation.
- Candidate chunks remain unverified and not in force; no production or `verified_corpus` relaxation; Law 14/2025 remains inactive.

## Operating rules

- Source read-back/static review is not test execution.
- Record exact SHA, runtime, command, exit status, output/count, and whether local or CI.
- Do not count prior-branch CI as exact-head evidence for PR #2068.
- Do not loosen verified-corpus, production, or tenant-isolation policy.
- Do not merge without explicit authorization.
