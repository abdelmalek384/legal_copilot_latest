# Active AI task board — 2026-12-23
Read AGENTS.md and PROJECT_STATUS.md on this branch first. Only the active assignments below may be selected. Technical lead maintains queue; owner approves scope and application writes. No task is complete without recorded acceptance evidence.

| ID | Owner | Status | Assignment / acceptance |
|---|---|---|---|
| R01 | ChatGPT | Extended static review recorded; remaining archive/fleet/auth checks | Independent static review of frozen backend: storage/Windows handles, backup/restore, tenant authorization, migration and AI consent; exact file/line, severity, reproduction and proposed fix. No application edits. |
| R02 | Codex | Ready with owner-approved isolated Mac | Follow frozen PHASE2_ACCEPTANCE.md; actual Installer, Dock quit, login startup, clean upgrade and recovery; stop on OS policy or live-volume risk. Do not repeat passed extracted-app tests. |
| R03 | Codex + owner | Blocked until Windows available | Run native Windows security tests and clean NTFS installer acceptance per runbook. Record actual outcomes and skips. |
| R04 | Codex | Partial API acceptance recorded; remaining UI checks R08 | Review outstanding fictional workflow acceptance (MFA, two-firm isolation, document original/extraction, schedule, offline research); run only missing checks on isolated data, classify failures. |
| R05 | ChatGPT | Evaluation matrix published; execution pending | Prepare Arabic fictional relevance/evidence evaluation and frontend acceptance matrix; no new corpus. |
| R06 | Antigravity | Waiting for availability | Separate UI branch from frozen revision, integrate documented APIs; premium navy login, collapsible sidebar, modern palette, Arabic RTL/English LTR, litigation, schedule, docs, research settings, onboarding. Real API contracts; no backend security edits. Obtain owner approval for branch writes. |
| R07 | Codex | Ready — F03 then F02 authorized on isolated correction branch | Fix confirmed defects only after owner authorizes application branch changes; targeted regression and broader relevant tests. |
| R08 | All + owner | Waiting for integration | Full fictional acceptance; review before any main merge. |
| R09 | Owner | Deferred | Production signing/notarization, operational readiness and lawyer review; no purchase or gate bypass. |

Codex: prioritize R07 under the explicit authorization in AGENTS.md. Otherwise select R02 if safe and approved, otherwise consult R04 evidence in WORK_REPORT.md; do not repeat the recorded checks. R03 only on native Windows. Read existing runbook before execution. No new feature development. Local test execution in authorized isolated worktree is allowed; no application branch commits/pushes except the explicitly authorized R07 correction branch. Report defects for approval. Technical lead starts R01 then R05. Antigravity waits for availability and branch authorization.

Report format: task ID, date, exact application SHA, environment, changes, exact commands and results, skips/not-run, risks, next task. Append sanitized evidence to coordination WORK_REPORT.md only. Fetch latest and reconcile before pushing; never force-push. If reporting access fails, return a concise report to owner. Do not claim tests passed from static inspection.

## Archived task board (not actionable)
All historical corpus tasks including #1902/#1903, reminder PRs and dependency work are parked. No further data collection or verification changes. Preserve local #1903 changes. Historical text retained below for traceability only.

# AI Task Board — Legal for Today

Checkpoint: 2026-11-28. Continuity baseline merged in #2048 (`2a16454`). Estimates are task-oriented, not release readiness.

| Priority | Task | Status | Next acceptance |
|---|---|---|---|
| P0 | #1903 source-matched corpus adapter/retrieval integration | <escape>0% implementation in this session</escape>; target identified | Exact evidence package bound to version/source; candidate query isolated to gated test-firm; synthetic regressions; Python 3.12 tests |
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
