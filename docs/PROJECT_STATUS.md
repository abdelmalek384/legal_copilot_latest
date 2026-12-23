# Current project status — 2026-12-23
Authoritative coordination branch: coordination/project-control. Documentation only; never merge it into application branches as a way to obtain assignments.
Application baseline: feature/litigation-workflow at 88da42f808d01a5d0a39077ddd98c6e34c2d7dc2; backend 7e35af44f013fd67afbdcb39c2baa02b5648504d. Main remains outside this assignment. Goal: complete standalone fictional-data lawyer-testing edition, not commercial release.
## Evidence
GitHub commits and comparison against recorded main d94222bd7 verified: 35 commits, 51 files. Owner-supplied Codex report: isolated Mac graphical setup/restart/recovery/upgrade passed; 104 security/handoff tests passed, 3 native Windows skips; 29 integration/provider tests passed; 44 previously skipped storage checks passed on Mac. Overlapping counts, not independent execution by technical lead. Unsigned 2.0.3 arm64 package reported preserved locally. See frozen docs/PHASE2_ACCEPTANCE.md and docs/ANTIGRAVITY_PHASE2.md (113 operations, 88 paths reported).
Codex R04 report received directly on coordination branch: 19 MFA and 6 isolation/document API tests reported passing, zero skips, on frozen 88da42f80, Darwin arm64 Python 3.12.16. Integrated UI acceptance remains pending; do not repeat these checks solely for reporting. Technical lead read report, did not execute tests.
## Gates
- Backend implemented; independent static review in progress. F03 recovery publication and F02 provider policy parity are authorized for correction on a separate branch; F01/F04 contract decisions pending. See WORK_REPORT.md. R05 evaluation design published; execution pending.
- Windows native handle/restore/junction tests and clean installation/upgrade/startup pending.
- Mac actual Installer, Dock quit and login registration pending; isolated extraction is not system installation.
- Frontend integration pending (Antigravity target Dec 29, not guaranteed).
- Full fictional UI workflows, integrated MFA and two-firm isolation, broader Arabic relevance and lawyer acceptance pending.
- Signing/notarization and production operational acceptance blocked/deferred. No real customer data.
## Approved scope
Local offline core, optional firm-admin BYOK AI with consent, reviewed evidence reuse, litigation stages/hearing history, scheduling/exports, client/matter/confidential documents, graphical installation and recovery. Premium navy login with restrained gold; modern app palette #172B4D #315FBA #F4F6FA #FFFFFF #263449; collapsible sidebar, Arabic RTL and English LTR. No additional corpus collection, model training, PostgreSQL, payments or major refactoring.
Historical #1903 local changes on fix/source-match-evidence-validation are parked and must be preserved; not reviewed or merged. Historical task board is superseded for release work.
Read AI_TASK_BOARD.md for assignments. Report actual evidence in WORK_REPORT.md on coordination branch only, with exact code SHA; no secrets or private records (repository is public).

Owner authorization 2026-12-23: Codex may create a separate clean worktree and correction branch fix/phase2-recovery-provider-policy from frozen 88da42f808d01a5d0a39077ddd98c6e34c2d7dc2, implement F03 then F02 only, run focused and relevant regression tests with fictional data and mocked providers, commit and publish the isolated correction branch for review. No main/frozen branch edits or merges, no force push, no paid calls. Preserve all existing worktrees. Report exact SHA, diff, tests, skips and risks on coordination branch. F01/F04 remain decision-blocked.
