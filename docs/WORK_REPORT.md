# Work Report

| Module | Result | Commit |
|---|---|---|
| test_app_separate_database_runtime.py | PILOT: fixed calendar export to include assigned tasks after completion | committed |
| test_identity_lifecycle.py | PILOT: corrected two tests to verify serialized JSON semantically instead of whitespace/implementation substrings | committed |
| test_windows_launcher_contract.py | PILOT: corrected test regex to match the launcher’s existing safe-failure wording | committed |
| test_app_separate_database_runtime.py | PILOT: limited calendar hearing exports to the 14-day Cairo window | committed |
| test_app_separate_database_runtime.py | TEST: aligned calendar 90-day hearing coverage and completed-task export expectations | committed |
| test_app_separate_database_runtime.py | TEST: use a cross-thread-safe tenant connection for the injected audit-failure request; isolated test reaches a separate lifecycle-event ordering failure | committed |
| test_app_separate_database_runtime.py | TEST: separate PDF page markers into their own blocks; parked event history is newest-first, tests expect oldest-first in upload/download (line 1788) and deletion-lifecycle tests | pending |


## Active coordination log
2026-12-23 — Technical lead: created documentation-only control branch from frozen 88da42f80; reconciled AGENTS and task board, established PROJECT_STATUS. No application changes or test execution. Next R01 independent review. Historical rows above are not current assignments.

### R04 • Codex • 2026-12-23

Frozen application 88da42f808d01a5d0a39077ddd98c6e34c2d7dc2, control 7623472eb61bf974a549abbab66f0378b5a32102. Darwin arm64, Python 3.12.16, temporary fictional fixtures. Report only. Application status unchanged.

```zsh
TMPDIR=/private/tmp .venv-phase2/bin/python -B -m unittest tests.test_mfa_account_security 2>&1 | tail -12
TMPDIR=/private/tmp .venv-phase2/bin/python -B -m unittest tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_{case_detail_update_and_delete_are_isolated_between_firms,generated_fictional_pdf_upload_is_searchable_and_original_is_integrity_checked,original_file_upload_download_integrity_and_cross_firm_denial,dashboard_calendar_and_finance_are_isolated_between_firms,same_firm_nonmember_cannot_search_or_ask_private_case_documents,search_and_ask_reject_case_ids_from_another_firm} 2>&1 | tail -20
```

Unittest reported OK for 19 MFA tests (12.836s) and 6 isolation and document tests (2.145s), zero skips. Covered MFA recovery, replay and firm switching, case authorization, generated PDF search and original integrity, cross-firm download denial, calendar isolation and unauthorized search/ask. Injected audit failures were expected. Starlette TestClient emitted a deprecation warning.

Partial API evidence only. Prior schedule export, reviewed Arabic reuse and offline abstention checks were not repeated. Integrated UI isolation and full fictional journeys await R08. R02 requires an approved isolated Mac installation target, R03 requires native Windows. Next Codex task is R02 when safe and approved or R03 when available.

### R01 partial static review / R05 evaluation design — 2026-12-23
Frozen application 88da42f808d01a5d0a39077ddd98c6e34c2d7dc2. Read actual source via GitHub fetch_file, no runtime execution. Reviewed app.py 1571–1663, 4251–4303, 9627–9671, 11012–11017, 11408–11586, 11681–12124; tools/research_providers.py; desktop_browser.py; desktop_upgrade.py; windows_publication.py; migration 0035. Not a complete security audit.

R01-F01 (medium, confirmed source-level contract inconsistency; runtime regression pending): app.py 11681–11693 saves matter-scoped approved knowledge with a matter prefix; GET /research/knowledge/reuse at 11768–11774 has no scope parameter and calls _knowledge_match with its default verified_corpus. At 11800–11801 matter rows are explicitly skipped. A reviewed matter answer can therefore be reused in conversation but not through the standalone reuse endpoint. Reproduce with fictional reviewed matter passage, approved question and authorized case member: compare direct reuse with conversation reuse. Fix if direct matter reuse is intended: explicit validated scope, require case for firm_documents, retain need() and current evidence validation; update OpenAPI and handoff, test unauthorized case and cross-firm denial. Otherwise document verified-only endpoint and ensure UI uses conversation path. No application change authorized.
R01-F02 (medium, source-level semantic discrepancy): tools/research_providers.py 20–28 sends only user content for all configured providers, while app.py 1618 legacy adapter sends SYS as system instruction. Inspect actual prompt assembly before classifying security impact; mock each provider and verify identical mandatory grounding/abstention policy and untrusted evidence separation. Do not send real requests or credentials. No confirmed exploit.
Positive observations: original release checks bytes/hash and rechecks authorization under audit write lock (9627–9657); transfer requires admin, both matters and version/hash, rejects linked records (12047–12096); firm provider allowlist and quota reservation check current consent/config (1571–1607,1635–1663); review approval revalidates evidence (11642–11668); Windows publication requests no replacement (windows_publication.py 21,83–85). Native behavior not verified. Remaining R01: windows_objects.py, database_backup.py, reconciliation, migration runtime, prompt construction/transport and complete authorization review. No release sign-off.
### R05 fictional evaluation matrix (design only)
Use invented matter records, no real law assertions or new corpus. Seed reviewed fictional contract A with hearing date 2027-01-15, amount 1200 EGP and separate contract B with different values; two firms, admin/lawyer/junior and nonmember. Record expected vs actual answer, sources, scope, provider calls, role, SHA. Cases:
E01 Arabic diacritics/courtesy variants of same question: reuse same approved answer and evidence.
E02 Arabic vs Western digits ١٢٠٠/1200: equivalent; 12000, negative amount, decimal or different date must not reuse incompatible answer.
E03 negation (هل تم السداد / هل لم يتم السداد): no incompatible reuse.
E04 explicit contextual followup (ما رقم العقد / وما تاريخه): only same subject/scope/matter, current approved evidence; ambiguous subject abstain or fresh search.
E05 changed/revoked reviewed passage: no stale reuse.
E06 nonmember and second firm: no private answer, source, history or original.
E07 offline/no evidence: no provider call, explicit abstention; no invented legal citation.
E08 historical as_of: no undated approved answer reuse.
E09 mock provider returns unsupported citation or instruction embedded in document: reject unsupported answer; preserve evidence warnings.
E10 direct reuse vs conversation scope consistency (F01).
Frontend acceptance: Arabic RTL and English LTR at desktop 1280 and mobile 390; login/sidebar keyboard focus and collapse, case stages and hearing history, schedule filters shared across views and export excludes private notes, original preview/download and confidential move invalidates cache, research scope/source/provenance/abstention/review, admin-only AI settings masked key and consent, first-run and backup/recovery. Exercise actual APIs, no fake success. Test every denied state with fictional data. Record screenshots without secrets. Design complete; execution pending R06/R08 and owner approval for any code edits.
