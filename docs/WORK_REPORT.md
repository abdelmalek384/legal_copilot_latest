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
