# Active AI task board — 2026-12-23
Read AGENTS.md and PROJECT_STATUS.md on this branch first. Only the active assignments below may be selected. Technical lead maintains queue; owner approves scope and application writes. No task is complete without recorded acceptance evidence.

| ID | Owner | Status | Assignment / acceptance |
|---|---|---|---|
| R01 | ChatGPT | Planned static review checkpoint published; F07 high priority; exhaustive legacy audit not claimed | Independent static review of frozen backend: storage/Windows handles, backup/restore, tenant authorization, migration and AI consent; exact file/line, severity, reproduction and proposed fix. No application edits. |
| R02 | Codex | Ready with owner-approved isolated Mac | Follow frozen PHASE2_ACCEPTANCE.md; actual Installer, Dock quit, login startup, clean upgrade and recovery; stop on OS policy or live-volume risk. Do not repeat passed extracted-app tests. |
| R03 | Codex + owner | Blocked until Windows available | Run native Windows security tests and clean NTFS installer acceptance per runbook. Record actual outcomes and skips. |
| R04 | Codex | Partial API acceptance recorded; remaining UI checks R08 | Review outstanding fictional workflow acceptance (MFA, two-firm isolation, document original/extraction, schedule, offline research); run only missing checks on isolated data, classify failures. |
| R05 | ChatGPT | Evaluation matrix published; execution pending | Prepare Arabic fictional relevance/evidence evaluation and frontend acceptance matrix; no new corpus. |
| R06 | Antigravity | Waiting for availability | Separate UI branch from frozen revision, integrate documented APIs; premium navy login, collapsible sidebar, modern palette, Arabic RTL/English LTR, litigation, schedule, docs, research settings, onboarding. Real API contracts; no backend security edits. Obtain owner approval for branch writes. |
| R07 | Codex | F01–F08 published; independent security/SQL review pending | Preserve the existing correction branch. Owner approved the following four assignments on 2026-12-23. |
| R07-F01 | Codex | Approved | Align direct and conversational reuse of approved answers. Require explicit scope and an authorized case for firm documents. Recheck access, approval and current evidence. Test revocation and cross-firm denial. Update API contract and handoff. |
| R07-F04 | Codex | Approved | Allow case AI with separate explicit, revocable firm-admin consent and current case access. Default off. Preserve provider consent, deployment restrictions, audit, redaction and quotas. Test denial, revocation and firm isolation using mocks only. No automatic global approval. |
| R07-F05 | Codex | Assigned, conditional fix | Run one targeted fictional fleet recovery test. Inject manifest persistence failure after the first tenant migration, inspect durable state and verify safe restart. Fix only a confirmed defect. |
| R07-F06 | Codex | Assigned, conditional fix | Investigate backup retention once, including directory ownership, concurrent changes and file identity. Record the conclusion. Fix only a demonstrated defect. |
| R07-F07 | Codex | Implemented; selected source review complete | Revalidate source matter access before saving research memo; prevent unauthorized cross-matter disclosure; fictional revocation regression. See WORK_REPORT.md. |
| R07-F08 | Codex | Implemented and reported: 215 pass, 1 Windows skip | Resolve three baseline failures: classification retention integrity, identity migration version expectation, OCR prompt fixture. Preserve security checks; focused evidence then broad regression. |
| R10 | Codex + Antigravity | Owner approved option 3 gold L logo; integration pending | Actual approved logo in Mac ICNS, Windows ICO, installer and shortcuts, Dock/taskbar, favicon and login. Verify packaged appearance on native OS. |
| R11 | Codex backend published 9a23e2bc5; Antigravity UI pending; independent security/SQL review pending | Centralized users, invitations, client/case assignments, module/action permissions, backend enforcement and audit. See R11 specification in AGENTS.md. Required before R08. |
| R08 | All + owner | Waiting for integration | Full fictional acceptance; review before any main merge. |
| R09 | Owner | Deferred | Production signing/notarization, operational readiness and lawyer review; no purchase or gate bypass. |

Codex: R07-F08 and R11 backend are published; prioritize correction work only after review, R10 native packaging when approved asset is accessible, and outstanding acceptance under the explicit authorization in AGENTS.md. Otherwise select R02 if safe and approved, otherwise consult R04 evidence in WORK_REPORT.md; do not repeat the recorded checks. R03 only on native Windows. Read existing runbook before execution. No new feature development. Local test execution in authorized isolated worktrees is allowed; application writes remain confined to explicitly authorized branch/task scopes, including fix/phase2-access-management for R11. No main merges. Report defects for approval. Technical lead starts R01 then R05. Antigravity waits for availability and branch authorization.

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

R11 exception to correction-only publication: separate fix/phase2-access-management branch from recorded reviewed F08-complete SHA, per AGENTS.md. No merges.
