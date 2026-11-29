# Manual Test Readiness Runbook

This runbook consolidates the shortest safe manual acceptance path for a controlled, synthetic-data pilot. It is an execution checklist, not evidence that tests have passed. Do not use client matter data.

## Entry conditions
- Record candidate commit SHA, deployment environment, build/runtime versions, tester, date, and firm IDs used (synthetic only).
- Confirm the environment is non-production and test accounts/fixtures are explicitly allowlisted.
- Stop and record a failure on any tenant-boundary, authorization, data-integrity, secret-exposure, or source-trust issue. Do not retry destructive steps.

## P0: Security and account access
- [ ] MFA: enrollment, valid/invalid TOTP, replay rejection, recovery-code single use, rotation, and audit record.
- [ ] Recovery: verify generic outward response, rate limits, session revocation, and two-person privileged recovery procedure.
- [ ] Tenant isolation: with two synthetic firms, verify matter, document, search, reminder, and export results remain firm-bound; test cross-firm identifiers as denied.
- [ ] Proxy trust: verify client identity is accepted only through configured trusted proxies; untrusted forwarded headers cannot alter identity or throttling.
- [ ] Authorization: verify privileged routes reject non-authorized roles and inactive memberships.

## P0: Original-file lifecycle (staging only)
- [ ] Reconcile synthetic object key, tenant binding, size, and SHA-256 before lifecycle action.
- [ ] Verify legal hold and incomplete/in-flight states refuse purge.
- [ ] Verify purge requires distinct requester/approver/operator roles and expected object fingerprint.
- [ ] Witness recovery of a synthetic encrypted bundle into an isolated target; record actual outcome, integrity, and recovery duration.
- [ ] Do not perform a live purge until the AWS/KMS/IAM policy and independent no-writer acceptance prerequisites in issue #886 are complete.

## P1: Reminder delivery acceptance (synthetic records)
- [ ] Preview scheduler output in dry-run mode and confirm deterministic due items and recipients.
- [ ] Confirm completed/duplicate events are suppressed and two-firm outboxes remain separate.
- [ ] Use a controlled staging mailbox only; record provider acceptance separately from inbox receipt.
- [ ] Reconcile ambiguous SMTP submission outcomes manually; do not automatically resubmit ambiguous deliveries.

## P1: Bilingual research workflow and accessibility
- [ ] Arabic RTL and English LTR: research scope, result status, exact passage, source/version provenance, citation copy, and memo export.
- [ ] Confirm unverified sources are not presented as verified/current law and firm documents are not blended with corpus sources.
- [ ] Keyboard-only: navigation, dialogs, focus return, Escape, form errors, disclosure state, and copy actions.
- [ ] Screen reader: labels, async status, result summaries, dialog naming, and error association.
- [ ] Reflow/zoom/contrast: 320px, 390px, tablet, desktop, 200% zoom, forced colors, and representative WCAG contrast pairs.
- [ ] Record browser/OS/device, locale, dimensions, observed result, evidence reference, and defect IDs for each manual run.

## Evidence record
For every item, record PASS/FAIL/NOT RUN; exact candidate SHA; test environment; tester/witness; steps performed; outcome; evidence reference; and any issue/PR. Do not treat source inspection, synthetic-only tests, or CI wiring as runtime acceptance.

## Exit criteria
- All critical security and tenant-isolation checks pass with evidence.
- No unresolved high/critical security or data-integrity issues.
- MFA, recovery, reminder, storage/recovery, and research/accessibility gates have appropriate staging evidence.
- Legal source permissions, authenticity/currentness/amendment review, and qualified counsel benchmark acceptance remain separate mandatory gates; this runbook cannot waive them.
