# Active coordination instructions — 2026-12-23
This branch is the authoritative control plane, not an implementation checkout. Owner authorized maintaining this branch only; no writes to main or frozen feature branch under this authorization. The historical direct-main exception below is superseded for all current assignments. Read these instructions, docs/PROJECT_STATUS.md and docs/AI_TASK_BOARD.md from origin/coordination/project-control before selecting work. Historical queues are not actionable. If the control branch cannot be read, stop task selection.
Use git fetch origin coordination/project-control and git show FETCH_HEAD:AGENTS.md (and the two docs paths); do not checkout or merge coordination into a working application branch. Pin the fetched SHA for the session. Locate intended existing worktree with git worktree list; never edit a wrong or dirty checkout. The known pre-existing untracked .venv-phase2/ alone may be preserved and used in the authorized Phase 2 worktree; any other dirty state requires owner clarification. No reset, stash, clean, force push or merge. Read-only review may proceed remotely.
Technical lead owns queue and status; Codex owns native validation and approved backend fixes; Antigravity owns frontend on a separate branch once available. No concurrent edits to same files. Report evidence via a separate clean coordination worktree or authorized GitHub file update, append-only WORK_REPORT.md, fetch latest first and reconcile conflicts. No public secrets, local paths containing personal information, customer data or raw sensitive logs. Do not publish implementation changes without explicit branch-specific permission. Blocked tasks are recorded once; move to independent authorized work. No unattended execution implied.
 
# Agent instructions — Legal Copilot

## Project purpose
Legal Copilot is an Arabic-first legal case-management and research assistant for Egyptian legal professionals. Treat legal accuracy, tenant isolation, privacy, and auditability as release-critical.

## Working agreement
- Work only in the currently opened Legal Copilot checkout. Never treat the user's home directory as a project root.
- Before editing, inspect `git status --short --branch`, the current branch, recent commits, relevant files, and existing tests.
- Normally create one focused branch per task (for example `fix/<short-task-name>`). Direct commits to main are not authorized for the current release. Do not force-push or rewrite shared history.
- Do not overwrite, reset, clean, or discard pre-existing user changes. If the worktree is not clean, stop and report the exact files before proceeding.
- Keep changes small and scoped. Do not refactor unrelated code or repeat completed work.
- Do not run two agents on the same files at the same time. Coordinate ownership before editing; if concurrent changes cause a conflict, refetch and reconcile rather than overwrite.
- Before committing, inspect `git diff --check`, `git diff --stat`, and the full diff. Never commit secrets, credentials, local databases, customer data, generated artifacts, or virtual environments.
- Do not force-push, rewrite shared history, merge a PR, or disable required/security checks without explicit authorization.
- Report exact commands and actual results. Never claim tests, scans, CI, or deployment passed unless they were run and the result was observed. Separate not-run, blocked, and failed checks.

Owner authorization 2026-12-23: Codex may create a separate clean worktree and correction branch fix/phase2-recovery-provider-policy from frozen 88da42f808d01a5d0a39077ddd98c6e34c2d7dc2, implement F03 then F02 only, run focused and relevant regression tests with fictional data and mocked providers, commit and publish the isolated correction branch for review. No main/frozen branch edits or merges, no force push, no paid calls. Preserve all existing worktrees. Report exact SHA, diff, tests, skips and risks on coordination branch. The owner subsequently approved F01 and F04 and assigned F01, F04, F05 and F06 to Codex under R07. See the active board for scope. The prior correction branch remains limited to F03 and F02. Owner authorization: Codex may create fix/phase2-final-backend from cf5cd95fd886001386860b677a625c08112a2928 in a separate clean worktree, implement F01/F04, investigate F05/F06 once and fix confirmed defects only, test with fictional fixtures and mocks, commit and push only that branch. Preserve main, frozen baseline, prior correction branch and parked changes. No merges. F04 must preserve deployment-level restrictions, default-off revocable matter consent and current case authorization.

## Legal evidence rules
- Never label Egyptian legislation or legal propositions as lawyer-verified without explicit sign-off by a qualified Egyptian lawyer.
- Machine matching, Gazette comparison, extraction, or automated checks may support only a label such as `source-matched, not lawyer-reviewed`.
- Preserve existing `verified=0` flags unless documented human sign-off is supplied and the authorized workflow explicitly changes them.
- Do not invent statutory text, article numbers, case citations, court principles, effective dates, amendments, or currentness claims.
- Legal answers must be grounded in retrieved, traceable sources. If the sources do not support an answer, abstain or say the information was not found.
- Keep fictional fixtures and test cases clearly separated from real Egyptian legal authorities.

## Engineering and security rules
- Preserve tenant isolation and per-firm access boundaries. Do not move or expose private firm data into shared legal-corpus paths.
- Treat authentication, authorization, session handling, uploads, exports, backups, and audit logs as security-sensitive.
- Do not weaken security controls or remove tests merely to obtain a green CI run.
- Follow the repository's pinned dependency files and documented runtime version. Prefer the project's Python 3.12 lock file when running its supported test environment; do not silently substitute another Python version.
- Run the narrowest relevant tests first, then broader checks when feasible. Record environment limitations and exact failures.
- Inspect existing architecture and migration conventions before changing schemas, database runtime, or tenant data. Avoid database changes unless explicitly assigned.

## Task completion report
For every task, report:
1. What changed and why.
2. Exact files changed.
3. Tests/checks run and their actual outcomes.
4. Checks not run and why.
5. Security, legal-evidence, migration, or compatibility risks.
6. Branch and PR link, if created.
7. Remaining blockers and the next unblocked task.

## Scope discipline
- Follow the task's explicit ownership boundaries. Do not take over database or product/UI work assigned to another agent.
- If blocked by missing source material, credentials, lawyer review, external service access, or unavailable hardware, document the blocker and move to an independent unblocked task.
- Do not manufacture progress percentages. Base completion estimates on verified acceptance criteria.

Owner authorization 2026-12-23: prioritize R07-F07 on fix/phase2-final-backend alongside existing F01/F04/F05/F06 assignments. Revalidate current source matter authorization before saving research memos; prevent unauthorized cross-matter disclosure (default same-matter for protected answers), fail closed on ambiguous protected provenance, preserve public research memo saving. Add fictional regression tests for revoked membership, unauthorized destinations, and permitted saves. Commit/push only the already authorized final backend branch; no merges or changes to main, frozen baseline or prior correction branch.

Owner authorization 2026-12-23: Codex may investigate and resolve the three reported baseline regression failures on fix/phase2-final-backend only, preserving security assertions and migration history; distinguish actual defects from stale expectations and OCR environment issues, run focused regressions and report exact evidence. No main merge. Branding acceptance requires the actual owner-approved logo (not a substitute) in macOS ICNS bundle/Dock/Finder, Windows ICO executable/installer/shortcuts/Start/taskbar, browser favicon and login branding. Codex owns packaging integration after logo asset confirmed; Antigravity owns UI branding when available. No new paid tools or signing bypass. Coordinate asset ownership before edits.

### R11 — Centralized user and access management (owner-approved 2026-12-23)
Phase 2 release requirement, after F08 regression cleanup. Codex owns backend; Antigravity owns UI after availability; ChatGPT reviews contracts/security. Existing final backend branch remains limited to existing corrections: Codex may create a separate fix/phase2-access-management branch from the exact reviewed F08-complete revision, commit/push only that branch for R11; record base SHA before work. No main/frozen/previous correction edits or merges. Antigravity frontend branch publication still requires separate branch authorization; integrate against recorded R11 contract, not mock success.
Central admin Users & Access page: create users via existing secure onboarding/invitation flows (no plaintext password sharing), invite/revoke/disable/reactivate, firm role and case role, searchable client/case assignment, per-module view and granular actions (create/edit/delete, original preview/download, export, finance, research approval/AI, task assignment, confidential access and administration). Define explicit all/selected/assigned scopes; client selection must not silently grant confidential or unrelated matters; distinguish current and future cases, show effective access and explain inherited permissions. Default deny new grants, preserve existing legitimate access on migration, no cross-firm grants, no self-escalation, no last-admin lockout. Existing tenant, case membership, lead, confidential, platform reviewer, provider consent and storage restrictions remain mandatory; granular permissions cannot bypass these ceilings. UI hides unavailable tabs/actions but server is authoritative. Enforce on direct API, nested objects, lists/search/counts, exports, previews/downloads, research history/reuse, background tasks and cached sessions; immediate revocation for subsequent requests, transaction-safe sensitive writes. Audit actor/target/firm/time and old/new grants without secrets or document content. Explicit admin-only grant management; no arbitrary role escalation or privilege delegation. Inventory route/action mapping before implementation, reuse existing membership mechanisms, versioned migration and upgrade/restore coverage, publish OpenAPI and UI contract. Test two fictional firms, admin/lawyer/junior, same-firm nonmember, selected client/case, deny direct endpoints, permission changes/revocation with existing sessions, conflicting grants, confidential/finance/export/AI ceilings, audit rollback, migration compatibility, last admin protection. UI Arabic RTL/English LTR desktop/mobile, accessible controls, effective permissions preview and confirmation for broad grants. R11 acceptance requires actual API/UI integration and negative tests; no real client data. Resolve ambiguous role expansion conservatively, document policy decisions; no commercial licensing or corpus expansion.
