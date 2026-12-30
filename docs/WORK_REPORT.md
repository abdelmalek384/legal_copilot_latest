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

### R01 continuation — 2026-12-23
Application SHA 88da42f808d01a5d0a39077ddd98c6e34c2d7dc2. Remote static inspection only. New coverage: app.py 45–49,1417–1461,1533–1542,2285–2414; windows_objects.py 1–268; database_backup.py 321–452,1257–1445; original_file_reconciliation.py 138–305; database_runtime.py 416–518; desktop_setup.py 1–132; standalone.py 1–92; tests/test_research_providers.py 1–34.
F02 confirmed policy parity defect (medium): SYS at app.py 45–49 includes same-language, dialect uncertainty, citation-per-claim and abstention rules; configured adapters omit system instruction. ask at 2389 does include explicit untrusted JSON, temporal and locator instructions, and 2393–2414 independently validates answers, so this is not proof of a successful injection or absence of grounding controls. Fix explicit system_instruction parameter mapped to Claude system, Gemini systemInstruction, local system message; synthetic connectivity test remains synthetic. Capture mock request bodies and assert policy parity and unchanged output validation. Existing provider test 11–15 only checks response shapes.
F03 high reliability / recovery integrity, source-confirmed non-atomic desktop recovery: desktop_setup.py 78–81 authenticates vault, publishes restored database tree, then separately rereads and writes vault. database_backup.py 1437 publishes before returning. Failure of final write or interruption leaves occupied destination without vault; retry refuses existing target. Source vault may also change between authentication and second read. Regression: inject vault-write failure after valid fictional bundle restoration, assert no incomplete published destination; test source replacement between validation and publication. Fix read/authenticate vault bytes once, include those exact bytes in private staged restore before exclusive publication; preserve no-replace and all validation, no deletion of existing target. Native Mac/Windows tests needed. Do not publish exploit scripts or customer data.
F04 medium functional consent configuration mismatch: standalone.py 7–16 removes all LLM_ variables; desktop_setup.py 84–90 does not restore LLM_FIRM_DATA_PROCESSING_APPROVED; app.py 2296 gates case-linked and contextual research on that variable, regardless of firm admin provider consent. Thus standalone configured AI can remain sources-only for matter/context questions. This is fail-closed, not unauthorized disclosure. Decide whether standalone edition intentionally excludes external matter processing; if so expose explicit UI explanation and document limitation. If owner wants it enabled, design separate explicit firm/matter authorization with privacy review; never set global approval automatically or remove gate. Test with mock transport and no real keys.
Positive: Windows child opens are handle-relative, reject reparse points and multiple file links, pin NTFS root; reconciliation reads both inventories and checks hashes without repair; restore authenticates bundle, validates archive inventory, tenant bindings, hashes and WAL before no-replace publication; production runtime preflights fleet and profile storage; AI transport disables ambient proxies and redirects and pins public HTTPS destination. Native execution not verified. Remaining static scope: full archive-member and backup creation validation, migration ledger/fleet internals and broader authorization paths. No release sign-off. R07 priority F03 then F02; F01/F04 require product decision. All application writes require explicit owner authorization. R05 design unchanged; no repeated tests.

### R07 • Codex • 2026-12-23

Control 42499f349ce6d5cbefb41b1ccb9af5be3ca208c4. Frozen 88da42f808d01a5d0a39077ddd98c6e34c2d7dc2 → fix/phase2-recovery-provider-policy cf5cd95fd886001386860b677a625c08112a2928, published for review. Diff +75/−21 across desktop_setup.py, database_backup.py, app.py, tools/research_providers.py, tests/test_desktop_setup.py, tests/test_litigation_workflow.py and tests/test_research_providers.py. git diff --check passed.

F03 stages and syncs the authenticated vault bytes before exclusive publication. Injected write failure leaves no target and source replacement preserves authenticated bytes. F02 sends SYS separately to Claude, Gemini and local adapters. Mock bodies checked. Synthetic probe, consent and output checks unchanged.

Darwin arm64, Python 3.12.16, fictional fixtures and mocked providers. Commands from correction worktree, overlapping selections.

```zsh
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_desktop_setup 2>&1 | tail -10
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_research_providers tests.test_litigation_workflow.LitigationWorkflowTests.test_provider_consent_quota_and_credentials 2>&1 | tail -10
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest -v tests.test_desktop_setup tests.test_desktop_upgrade tests.test_database_backup_bundle tests.test_windows_publication tests.test_research_providers tests.test_litigation_workflow tests.test_phase2_handoff tests.test_answer_citation_coverage tests.test_citation_quantity_binding 2>&1 | grep -E 'skipped|^Ran |^OK|^FAIL|^ERROR|Error:' | tail -14
```

Focused runs passed 1 and 5. Broader run 120 total, 119 passed, only test_native_restore_preserves_existing_destination skipped for Windows kernel handles. No live provider calls, installer acceptance or full suite. Native Windows publication remains open. No migration or verification changes. Next independent review of correction commit, then native acceptance when available. F01/F04 await decisions.

### R01 independent checkpoint of R07 and remaining infrastructure — 2026-12-23
Frozen baseline 88da42f808d01a5d0a39077ddd98c6e34c2d7dc2; correction commit cf5cd95fd886001386860b677a625c08112a2928. Independent GitHub connector read: fetch_commit patch and compare_commits show exactly 1 ahead, 0 behind, 7 changed files. No local or native execution by reviewer. Codex recorded 119 passed/1 skipped broad suite (overlaps focused 1 and 5); these are agent-reported, not independently reproduced.

R07 F03 static review: desktop_setup.py now reads and authenticates vault once, passes exact bytes to restore. database_backup.py writes and fsyncs recovery.lck into private staged tree before exclusive rename. Injected write-failure and source-swap regressions present in tests/test_desktop_setup.py; no publish on vault write error. Scoped fix addresses original incomplete-destination window. Caveat: standalone call sites passing recovery_vault=None remain supported; manual restore API callers should not assume vault is included. Windows native publication untested. No blocking issue identified in patch.
R07 F02 static review: app.py passes SYS as system_instruction; tools/research_providers.py maps it to Claude system, Gemini systemInstruction, local system-role message. Mock-body checks added, synthetic connection test remains without SYS. Output citation checks and consent/quotas untouched by patch. No blocking issue identified in patch.
Remaining R01 code inspected at frozen baseline: database_backup.py 705–938, 941–1008, 1100–1198, 1257–1445; tools/migrate_tenant_fleet.py 1–545; database_runtime.py 1216–1370. Backup requires quiesced=True, captures per-file SQLite snapshots, validates catalog and original inventory, encrypts and exclusively links final bundle; restore rejects aliases/symlinks/special ZIP members, file-directory conflicts and archive overlimits, validates manifests/hashes/tenant profiles before exclusive restore. Fleet checks migration ledger ordered prefix and per-file checksum, schema-prefix inventory, tenant binding, integrity and file identities, backs up all targets before sequential migration. Tenant connection revalidates active membership/role and attachment identity; revoke cached handle on failure.
R01-F05 (medium reliability, review candidate): tools/migrate_tenant_fleet.py 439–455 and 383–399 repeatedly calls _persist_manifest with the SAME run_id destination, using os.replace, while 483–516 migrations commit sequentially. A malicious/accidental manifest-path replacement or write error after a successful tenant migration can leave the fleet partially migrated with stale manifest; current code does not rollback migrations (documented stop-on-failure behavior). On controlled fictional fixtures inject manifest persistence failure after first tenant migration, examine existing last-successful manifest, and verify safe restart; design durable atomic step logging and recovery guidance. This is a resilience/test gap, not proven exploitable tenant isolation issue. No application change authorized.
R01-F06 (low/medium reliability candidate): database_backup.py 931–938 sorts retention candidates and unlinks old backup filenames without no-follow identity validation. In a writable backup destination shared with another process, an attacker could race the cleanup list or replace a candidate symlink; unlink only deletes the link itself, but unintended retained-backup deletion remains possible. Confirm trust boundary and concurrency model before filing as defect. Safer: dedicated private owner-only destination and fd-relative identity-checked retention, failures reported rather than silently discard. No confirmed cross-directory deletion.
R01 security release review remains partial: comprehensive route-level authorization trace, native Windows, actual installer recovery and end-to-end UI not signed off. F01/F04 require owner choices. Next: await native acceptance and correction integration review; do not merge without separate authorization.

### R07 owner decisions • 2026-12-23

Owner approved F01 scoped approved-answer reuse and F04 explicit administrator consent for protected case AI. Assigned both to Codex along with one F05 migration recovery test and one F06 retention investigation. F05/F06 fixes require confirmed defects. This supersedes earlier decision holds. Coordination update only, no application changes or test execution. Next assignment is R07-F01. Main and frozen branch remain protected.

### R01 route authorization checkpoint — 2026-12-23
Reviewed actual app.py at cf5cd95fd886001386860b677a625c08112a2928, lines 3550–3569, 8225–8353, 8384–8525, 11347–11469, 11516–11607, 11843–12036, 12116–12124. No runtime tests. Latest shared report contains owner decisions but no new F01/F04/F05/F06 implementation evidence.
F07 HIGH confidentiality, source-confirmed missing authorization check: save_research_to_matter (11349–11383) checks conversation ownership and destination matter access, but does not check the assistant result's source case_id after parsing message_json. get_research_conversation (11421–11422) does enforce current source case access; send_research_message (11566 onward) persists source case_id. A former member retaining a conversation and message ID can potentially save its confidential answer to another accessible matter after revocation, bypassing history denial. Even while authorized for both matters, copying protected source content across different membership boundaries needs explicit policy. Regression with fictional cases A/B: generate case A answer, revoke A membership, attempt save into B; expect denial and no note/audit mutation. Fix current source case authorization before memo creation; for case-bound answers restrict destination to same matter unless explicitly authorized disclosure workflow; fail closed on ambiguous legacy protected provenance. Preserve verified-corpus memo functionality and conversation ownership. Runtime reproduction pending; owner authorization required before Codex edits F07.
Positive checks: schedule queries bind firm and case membership; task and meeting mutation checks case and assignee membership; saved views scoped to owner; preparation private row scoped to owner; library reads enforce firm and case/client membership, confidential records admin-only; cross-location moves admin-only with version check and destination permission; history admin-only. Remaining exhaustive legacy route audit not claimed. R01 planned infrastructure and selected new route review complete, F07 requires correction decision; integrated and native acceptance pending. No application writes.

### R07 F01/F04/F05/F06 • Codex • 2026-12-23

Control a2ab72028bd1d947394861653806d5ceceb33367 reconciled through a35558082. Parent cf5cd95fd886001386860b677a625c08112a2928 → fix/phase2-final-backend 01137f9210f1d94fa5508665599fa5acb66cf330 published for review. Darwin arm64 Python 3.12.16, fictional data, mocked providers. Diff +206/−26, git diff --check and staged checks clean.

Files: app.py database_backup.py desktop_setup.py docs/ANTIGRAVITY_PHASE2.md standalone.py tests/test_database_backup_bundle.py tests/test_desktop_upgrade.py tests/test_litigation_workflow.py tests/test_tenant_fleet_migration.py tools/migrate_tenant_fleet.py tools/phase2_contracts.py migrations/firm/0036_matter_processing_consent.sql

F01 direct reuse accepts firm_documents with required authorized case and fresh evidence. Revocation, recheck and cross-firm denial covered. F04 firm migration 0036 defaults matter_processing_approved off. Explicit admin changes audited. Omission revokes. Provider consent, case access and deployment restrictions retained. Environment-only model fallback blocked for matter data. Identifier filtering is incomplete anonymization. OpenAPI export via python -m tools.phase2_contracts has 113 operations, 88 paths, SHA-256 ae0fcc11ef57eb6af0d9d698ee309c3d3142d339d0df19fb3676487854576f18.

F05 injected first post-commit manifest failure exposed invalid JSON (literal backslash-n). Corrected terminator and persisted pending firm before migration. Both snapshots survive and restart skips the migrated tenant. F06 future-dated prior bundle caused keep=1 to delete the new bundle. Reserve newest publication, ignore links and recheck metadata. Desktop uses a fresh private directory. Generic backup still requires trusted exclusive writers, since lstat and unlink are separate. No cross-directory deletion established.

```zsh
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_litigation_workflow.LitigationWorkflowTests.test_review_queue_and_matter_reuse tests.test_litigation_workflow.LitigationWorkflowTests.test_matter_consent_is_separate_revocable_and_firm_scoped tests.test_tenant_fleet_migration.TenantFleetMigrationTests.test_restart_after_first_migration_manifest_failure tests.test_database_backup_bundle.DatabaseBackupBundleTests.test_retention_preserves_new_bundle_after_clock_rollback 2>&1 | tail -20
set -o pipefail; TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest -v tests.test_desktop_setup tests.test_desktop_upgrade tests.test_database_backup_bundle tests.test_windows_publication tests.test_research_providers tests.test_litigation_workflow tests.test_phase2_handoff tests.test_answer_citation_coverage tests.test_citation_quantity_binding tests.test_tenant_fleet_migration tests.test_db_migrations tests.test_migration_history_ordering tests.test_profile_initial_schemas tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_uploaded_matter_prompt_injection_reaches_model_only_as_untrusted_json tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_context_does_not_cross_scope_or_matter_boundaries 2>&1 | grep -E '^FAIL|^ERROR|^Ran|^OK|\.\.\. skipped'
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_tenant_fleet_migration tests.test_db_migrations tests.test_migration_history_ordering tests.test_profile_initial_schemas tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_uploaded_matter_prompt_injection_reaches_model_only_as_untrusted_json tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_context_does_not_cross_scope_or_matter_boundaries 2>&1 | grep -E '^FAIL|^ERROR|^Ran|^OK|^AssertionError|^  File .*tests/' | cut -c1-170
```

Focused 4 passed. Broad run FAILED, 187 total, 183 passed, 3 failed, native Windows publication skipped. Comparison selection reproduced all three on parent (64 total) and correction (65 total). test_document_classification_integrity_guards_allow_retention_cascade expected IntegrityError, test_identity_event_migration_preserves_existing_platform_audit_rows expected shorter version list, test_uploaded_matter_prompt_injection_reaches_model_only_as_untrusted_json received OCR sentinel instead of renewal date. No changes to failing tests. Full suite, live providers, installers and integrated UI not run. Next independent review and owner decision on F07. No merge or release sign-off.

Owner authorization 2026-12-23: prioritize R07-F07 on fix/phase2-final-backend alongside existing F01/F04/F05/F06 assignments. Revalidate current source matter authorization before saving research memos; prevent unauthorized cross-matter disclosure (default same-matter for protected answers), fail closed on ambiguous protected provenance, preserve public research memo saving. Add fictional regression tests for revoked membership, unauthorized destinations, and permitted saves. Commit/push only the already authorized final backend branch; no merges or changes to main, frozen baseline or prior correction branch.

### R07-F07 • Codex • 2026-12-23

Control 7ebfe3bb8749d1d6830ea792ee95b726537e3ea5. Published fix/phase2-final-backend 0b70ad53500861d835ea011b000df4e1bcfb2dad over 01137f921. Darwin arm64, Python 3.12.16, fictional fixtures and mocked answers. app.py, docs/ANTIGRAVITY_PHASE2.md and tests/test_app_separate_database_runtime.py (+122/−23). git diff --check passed.

The new test initially observed 201 for a cross-matter save with access to both matters. The corrected route checks ownership, current access, same-matter binding and both stored source lists in the note/audit transaction. Invalid metadata now gets 404 and unlinked legacy questions are omitted. Public corpus saves remain supported. Denial checks verify unchanged note and event counts.

```zsh
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_rechecks_source_and_restricts_destination 2>&1 | tail -20
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_rechecks_source_and_restricts_destination tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_handles_non_object_message_metadata tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_requires_case_membership_and_rolls_back_audit_failure tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_uses_exact_question_link_when_messages_interleave tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_conversations_are_isolated_across_firms tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_same_firm_research_conversations_are_private_to_their_owner 2>&1 | tail -20
set -o pipefail; TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest -v tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_rechecks_source_and_restricts_destination tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_handles_non_object_message_metadata tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_requires_case_membership_and_rolls_back_audit_failure tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_uses_exact_question_link_when_messages_interleave tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_conversations_are_isolated_across_firms tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_same_firm_research_conversations_are_private_to_their_owner tests.test_route_auth_audit tests.test_desktop_setup tests.test_desktop_upgrade tests.test_database_backup_bundle tests.test_windows_publication tests.test_research_providers tests.test_litigation_workflow tests.test_phase2_handoff tests.test_answer_citation_coverage tests.test_citation_quantity_binding tests.test_tenant_fleet_migration tests.test_db_migrations tests.test_migration_history_ordering tests.test_profile_initial_schemas tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_uploaded_matter_prompt_injection_reaches_model_only_as_untrusted_json tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_context_does_not_cross_scope_or_matter_boundaries 2>&1 | grep -E '^FAIL|^ERROR|^Ran|^OK|\.\.\. skipped'
```

Focused 6 passed, including revoked access, unauthorized destination, valid saves, malformed provenance, owner isolation and audit rollback. Broad suite FAILED with 212 passed of 216, one native Windows skip and the same three failures documented on 01137f921 and its parent (classification retention, identity migration versions and OCR prompt fixture). No new failures observed. Earlier F01–F06 corrections are included and their focused regressions passed in this selection. No schema change for F07. Full suite, installers, live providers and integrated UI outside this run. Next independent review and triage of existing failures before integration. No merge.

Owner authorization 2026-12-23: Codex may investigate and resolve the three reported baseline regression failures on fix/phase2-final-backend only, preserving security assertions and migration history; distinguish actual defects from stale expectations and OCR environment issues, run focused regressions and report exact evidence. No main merge. Branding acceptance requires the actual owner-approved logo (not a substitute) in macOS ICNS bundle/Dock/Finder, Windows ICO executable/installer/shortcuts/Start/taskbar, browser favicon and login branding. Codex owns packaging integration after logo asset confirmed; Antigravity owns UI branding when available. No new paid tools or signing bypass. Coordinate asset ownership before edits.

Independent checkpoint: compare cf5cd95fd to fix/phase2-final-backend shows 2 ahead, 0 behind, 13 files. Reported head 0b70ad53500861d835ea011b000df4e1bcfb2dad inspected directly: app.py 1599–1627, 4268–4332, 11394–11470, 11851–11895; standalone.py; migration 0036; database_backup.py 925–943; tools/migrate_tenant_fleet.py 475–516. F01 explicit scope and case check, F04 default-off migration and atomic quota consent predicate, F07 source case recheck and same-case binding in note transaction with both source lists checked, F06 reserves new bundle and rejects changed retention candidates, F05 post-migration outcome persistence inspected but pre-migration pending record and tests not yet independently reviewed. No blocking issue identified in inspected sections; F06 still requires trusted exclusive writers, F07 conservative legacy denial intentional. Not full diff or test review. Codex reports 212 pass, 3 fail, 1 Windows skip; no independent execution. Three failures remain release blockers until triaged. No application writes.

Owner approved R11 centralized user/access management as a Phase 2 release gate. Backend follows F08 on separate fix/phase2-access-management from reviewed F08-complete SHA; UI follows contract and separate branch approval. See AGENTS.md R11 specification. Coordination only; implementation and tests pending.

### R07-F08 • Codex • 2026-12-23

Control 73542da30 reconciled through 0066a0d4491985fcb6a8c862ef717a2719326797. Published fix/phase2-final-backend 1d463c57e7da82a0c950d43da009c6a108c3dd73 over 0b70ad535. Candidate for independent F08 review before R11. Darwin arm64, Python 3.12.16, fictional fixtures. Only tests/test_profile_initial_schemas.py and tests/test_app_separate_database_runtime.py changed (+33/−9). git diff --check clean.

All three failures reproduced before edits. Classification rollback removed the fixture. Committed setup and asserted foreign keys, unchanged audit note and actual parent deletion. Control migrations now extend through 27. Checked contiguous upgrade from 6 and empty rerun with preserved events. The model mock incorrectly chose OCR whenever both sources matched and the second call escaped its mock context. Both calls now use question-specific mocked answers with actual passage indices. No native OCR diagnosis implied. No application, migration or security policy changes.

```zsh
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_profile_initial_schemas.ProfileInitialSchemaTests.test_document_classification_integrity_guards_allow_retention_cascade tests.test_profile_initial_schemas.ProfileInitialSchemaTests.test_identity_event_migration_preserves_existing_platform_audit_rows tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_uploaded_matter_prompt_injection_reaches_model_only_as_untrusted_json 2>&1 | tail -20
set -o pipefail; TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest -v tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_rechecks_source_and_restricts_destination tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_handles_non_object_message_metadata tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_requires_case_membership_and_rolls_back_audit_failure tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_uses_exact_question_link_when_messages_interleave tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_conversations_are_isolated_across_firms tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_same_firm_research_conversations_are_private_to_their_owner tests.test_route_auth_audit tests.test_desktop_setup tests.test_desktop_upgrade tests.test_database_backup_bundle tests.test_windows_publication tests.test_research_providers tests.test_litigation_workflow tests.test_phase2_handoff tests.test_answer_citation_coverage tests.test_citation_quantity_binding tests.test_tenant_fleet_migration tests.test_db_migrations tests.test_migration_history_ordering tests.test_profile_initial_schemas tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_uploaded_matter_prompt_injection_reaches_model_only_as_untrusted_json tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_context_does_not_cross_scope_or_matter_boundaries 2>&1 | grep -E '^FAIL|^ERROR: test_|^Ran|^OK|\.\.\. skipped'
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.audit_route_auth --strict
```

Focused 3 failed before, 3 passed after. Broad 216 total, 215 passed, zero failures, one native Windows publication skip. Static route inventory 197 routes, 17 public allowlisted, 180 authenticated (81 GET, 75 POST, 14 PUT, 6 DELETE, 4 PATCH), zero missing authentication. Fine-grained action mapping and enforcement remain R11 work pending reviewed base. Full suite, native installer and integrated UI acceptance not run. R02 requires approved isolated Mac, R03 native Windows, R08 integration. Owner confirmed static/app-icon.svg is not the approved R10 asset. Branding pending. No merge.

### 2026-12-23 · Codex · R11 backend review

Owner approved the published F08 revision 1d463c57e7da82a0c950d43da009c6a108c3dd73 as base. The preceding F08 evidence stands. Published fix/phase2-access-management at 9a23e2bc5c78e1811d188ceb6700ce52ebca2551 for security and contract review. No PR or merge.

Added server-side action checks, membership-filtered selections, preview, optimistic version checks, administrator limits, audit history, reminder delivery checks and the UI contract. Existing memberships inherit their role until managed. New invitees start with no module grants. All and assigned remain bounded by membership for non-admins. Client snapshots exclude future matters unless explicitly opted in. Administrator limits apply to management and confidential library access only. Apply control migration 0028 and firm migration 0037 before using the new server or reminder worker. No legal evidence or corpus changes.

Files from git diff --name-only 1d463c57e HEAD
```
access_policy.py
app.py
database_runtime.py
docs/ANTIGRAVITY_PHASE2.md
migrations/control_plane/0028_invited_access.sql
migrations/firm/0037_access_policy.sql
tests/test_access_management.py
tests/test_desktop_upgrade.py
tests/test_identity_lifecycle.py
tools/phase2_contracts.py
tools/reminder_service.py
```

Validation on macOS arm64 with Python 3.12.16 and fictional test data
```zsh
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_access_management tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_firm_admin_can_promote_and_demote_members_with_audit_and_live_authorization
set -o pipefail; TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest -v tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_rechecks_source_and_restricts_destination tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_handles_non_object_message_metadata tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_requires_case_membership_and_rolls_back_audit_failure tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_save_to_matter_uses_exact_question_link_when_messages_interleave tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_conversations_are_isolated_across_firms tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_same_firm_research_conversations_are_private_to_their_owner tests.test_route_auth_audit tests.test_desktop_setup tests.test_desktop_upgrade tests.test_database_backup_bundle tests.test_windows_publication tests.test_research_providers tests.test_litigation_workflow tests.test_phase2_handoff tests.test_answer_citation_coverage tests.test_citation_quantity_binding tests.test_tenant_fleet_migration tests.test_db_migrations tests.test_migration_history_ordering tests.test_profile_initial_schemas tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_uploaded_matter_prompt_injection_reaches_model_only_as_untrusted_json tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_research_context_does_not_cross_scope_or_matter_boundaries tests.test_access_management tests.test_identity_lifecycle tests.test_mfa_account_security tests.test_reminder_service tests.test_reminder_outbox tests.test_client_profiles tests.test_client_wide_document_search tests.test_reminder_preferences_routes tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_case_member_removal_requires_case_lead_and_clears_task_assignment tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_existing_session_loses_suspended_firm_access_immediately tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_firm_admin_can_promote_and_demote_members_with_audit_and_live_authorization tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_firm_admin_can_reactivate_suspended_membership_with_seat_and_audit_checks tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_firm_admin_cannot_suspend_an_administrator_membership tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_firm_admin_cannot_suspend_another_firms_membership tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_same_firm_nonmember_cannot_read_or_mutate_case_data tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_cross_firm_document_and_membership_writes_are_denied tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_assigned_tasks_do_not_bypass_case_membership_in_dashboard_or_calendar tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_nonmember_cannot_infer_finance_deadline_or_hearing_data tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_case_member_cannot_mutate_other_cases_tasks_or_deadlines_by_guessed_ids tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_same_firm_nonmember_cannot_search_or_ask_private_case_documents tests.test_app_separate_database_runtime.SeparateDatabaseApplicationTests.test_security_audit_exports_require_firm_admin 2>&1 | grep -E '^FAIL|^ERROR: test_|^Ran|^OK|\.\.\. skipped|^AssertionError|^sqlite3\.' | tail -25
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.audit_route_auth --strict
TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.phase2_contracts | TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -c 'import sys,json,hashlib; b=sys.stdin.buffer.read(); d=json.loads(b);print(hashlib.sha256(b).hexdigest(),len(d["paths"]),sum(len(x) for x in d["paths"].values()))'
set -o pipefail; TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.audit_route_sql_access --strict --json | TMPDIR=/private/tmp /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -c 'import json,sys,collections;d,_=json.JSONDecoder().raw_decode(sys.stdin.read());print(d["unresolved_sql_call_count"],len(d["unreviewed_dynamic_sql_sites"]),collections.Counter(x["function"] for x in d["unreviewed_dynamic_sql_sites"]),len(d["unclassified_sql_routes"]))'
git diff --cached --check
```

Focused 10 passed. An earlier fee test returned 422 because paid was missing. With a complete request the non-lead received 404. Final run 321 in 54.485s, 320 passed, zero failures, one native Windows kernel handle test skipped on macOS. Coverage includes two firms, live revocation, assignment and lead boundaries, denied exports and originals, research history, consent, MFA, reminders, admin restrictions, rollback, upgrade and encrypted restore. Injected database errors are expected in rollback tests. Authentication audit passed with 204 routes, 187 authenticated, 17 public allowlisted and zero missing. OpenAPI exporter returned 97 paths and 123 operations, SHA-256 a23c64c82f55640c521abb7b5d1c300057463a5c6c715b237e459d79c0ea2a1c. Diff check passed.

Strict SQL audit failed on both approved base and candidate with 6 unresolved expressions, 18 unreviewed dynamic sites in the same functions and zero unclassified routes. Manual SQL review remains open. Full suite, hosted CI, concurrent stress testing and release packaging were outside this targeted run. Next steps are independent security review and Antigravity integration against the published contract, including Arabic and English desktop/mobile negative tests. R11 acceptance remains open. R10 awaits the approved asset.

### Technical lead independent R11 checkpoint — 2026-12-23
Fetched actual GitHub commits 9a23e2bc5c78e1811d188ceb6700ce52ebca2551 and 7346b469f2d03c2b55944c9f1894e4a081419091. Verified ancestry: R11 is one commit ahead of approved F08 base 1d463c57e7da82a0c950d43da009c6a108c3dd73, zero behind, 11 files. Read full access_policy.py (229 lines), firm migration 0037, R11 tests (221 lines), Antigravity handoff, and selected app.py guards/routes (user dependency, selected endpoint mapping, access endpoints, case membership, client filtering, write rechecks), reminder integration. Confirmed 204 named routes mapped in policy by test assertion (not independently executed), selected/assigned membership intersection, versioned recheck, audit immutability trigger, fail-closed newly invited users, admin self-edit restriction, role ceilings, snapshot/future selection, and signed-off only as source-level observations. Independent test execution not performed. The user-provided Codex report records 320 passed, 1 Windows skip, 0 failures in selected run; auth inventory zero missing; OpenAPI 97 paths/123 operations; baseline-matching strict SQL audit failure (6 unresolved,18 dynamic sites,0 unclassified). Outstanding: independent manual review of unresolved SQL and remaining routes/transactions, broader regression/stress checks, real UI and native Windows acceptance. Admin confidential limit deliberately narrows admin/confidential library permissions, not all case/finance access per contract; ensure UI explains this. R10 owner approved option 3 gold-L navy icon; integrate actual asset only after verified import, no placeholder. No main/frozen/application changes or merges in this checkpoint.

### 2026-12-24 · Codex · R06 and R11 frontend

The owner reassigned Antigravity’s UI work directly to Codex. Published feature/phase2-users-ui at 3fea617cd4fcb68dfea99f44c17dcff46cced690 from R11 backend 9a23e2bc5c78e1811d188ceb6700ce52ebca2551. No PR or main merge. Other implementation worktrees preserved.

- static/index.html connects administration, invitations, roles, assignments, permission preview and history, litigation stages, hearings, meetings, agenda export, document library and research settings and review to existing APIs. Permission checks filter navigation and actions. The server remains authoritative. Preview uses its own endpoint.
- static/design-tokens.css updates sign-in, collapsible navigation, access controls and responsive research layout. static/ar-ui-review.json adds pending Arabic review entries.
- tests/browser/test_acceptance.py adds access, library, offline configuration and litigation workflows. Updated existing selectors for grouped matter tabs, scope buttons, settings panels and the evidence inspector. The export fixture now targets the synthetic firm’s scoped loopback rate bucket. tests/test_firm_data_export_frontend_contract.py requires both administration and confidential access.

Local validation on Darwin arm64, Python 3.12.16, headless installed Chrome and fictional data. The temporary Playwright sitecustomize.py selects channel="chrome" for BrowserType.launch. No application requests were mocked for the new workflows. The project’s axe bundle and diagnostic screenshots were moved outside the worktree after tests.

```zsh
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m pip install --target /private/tmp/r11-browser-packages -r requirements-browser.txt
npm install --prefix .ci/axe --no-save --ignore-scripts --no-audit --no-fund axe-core@4.10.3
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_access_management tests.test_frontend_ux_contract tests.test_first_run_wizard_frontend_contract tests.test_firm_data_export_frontend_contract tests.test_phase2_handoff tests.test_subscription_audit_frontend_contract tests.test_platform_pilot_metrics_frontend_contract tests.test_product_feedback_frontend_contract
TMPDIR=/private/tmp PYTHONPATH=/private/tmp/r11-browser-packages /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.browser.test_acceptance.BrowserAcceptanceTests >/private/tmp/r11-nine.log 2>&1
sed -n '/^<script>$/,/^<\/script>$/p' static/index.html | sed '1d;$d' | node --check
git diff --check
git diff --cached --check
```

Initial archived R11 baseline ran 21 browser tests with 6 failures and 9 errors, including a missing axe bundle. An intermediate sidebar preference race also caused hidden navigation in later tests. Serialized preference saves and verified both persisted states. Final browser run passed 24/24 in 29.609s including accessibility, mobile and desktop, canceled preview, persisted permissions, restricted lawyer denial, two stages and preserved adjournment history. Targeted tests passed 250/250 in 6.251s. JavaScript syntax and diff checks passed.

No backend, schema or legal evidence edits. The existing R11 migrations are required. R08 remains open for independent security and SQL review, native packaged testing and owner acceptance. No full repository suite, hosted CI, live SMTP or external AI calls. Native Arabic copy review remains pending. R10 option 3 artwork was unavailable in the fetched tree. No substitute added. Next step is integrated review against this branch.

### 2026-12-24 · R11 / R08 / R02 · Codex

Published feature/phase2-users-ui 4913ea5bab0b90c728428fe1232f2dc9427ae2b3. Updated static/index.html, static/ar-ui-review.json and tests/browser/test_acceptance.py. Enforced UI grants for exports, invoices and downloads. Recheck stale access on denied or missing resources. Ignore legacy saved searches without deleting them. New searches stay on-page and matter queries cannot be saved. Fixed late dashboard rendering.

SQL review found no unsafe interpolation. Six unresolved entries cover three schedule queries reached by two routes. All 18 dynamic sites use fixed projections, allowlisted identifiers or bound placeholders. Strict audit still fails unchanged. Auth inventory passed 204 routes. No backend edits.

Darwin arm64 Python 3.12.16, fictional fixtures. 368 tests passed. Chrome initially passed 24/25 with a litigation navigation timeout. After correction 4 dashboard checks and 25/25 Chrome tests passed. Syntax and diff checks passed.

```zsh
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.audit_route_sql_access --strict --json
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.audit_route_auth --strict
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_access_management tests.test_frontend_ux_contract tests.test_first_run_wizard_frontend_contract tests.test_firm_data_export_frontend_contract tests.test_phase2_handoff tests.test_subscription_audit_frontend_contract tests.test_platform_pilot_metrics_frontend_contract tests.test_product_feedback_frontend_contract tests.test_litigation_workflow tests.test_desktop_upgrade tests.test_desktop_setup tests.test_identity_lifecycle tests.test_mfa_account_security tests.test_reminder_service tests.test_reminder_outbox tests.test_route_auth_audit
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest -k dashboard tests.test_frontend_ux_contract tests.test_first_run_wizard_frontend_contract
TMPDIR=/private/tmp PYTHONPATH=/private/tmp/r11-browser-packages /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.browser.test_acceptance.BrowserAcceptanceTests
PYINSTALLER_CONFIG_DIR=/private/tmp/lc-build-cache PYTHONPATH=/private/tmp/lc-freezer-bade4a6d8 /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.build_standalone 2.0.4 /private/tmp/lc-release-204/LegalCopilot-Standalone-Test-2.0.4-arm64.pkg
shasum -a 256 /private/tmp/lc-release-204/LegalCopilot-Standalone-Test-2.0.4-arm64.pkg
pkg=/private/tmp/lc-release-204/LegalCopilot-Standalone-Test-2.0.4-arm64.pkg
directory=$(mktemp -d /private/tmp/phase2-204.XXXXXXXX)
echo "$directory"
pkgutil --expand-full "$pkg" "$directory/package"
app=$(find "$directory/package" -name 'Legal Copilot Standalone Test.app' -type d -print -quit)
test -n "$app"
codesign --verify --strict "$app"
plutil -lint "$app/Contents/Info.plist" "$directory"/package/Payload/Library/LaunchAgents/*.plist
file "$app/Contents/MacOS/Launcher"
server="$app/Contents/Resources/server"
cmp static/index.html "$server/_internal/static/index.html"
cmp migrations/firm/0037_access_policy.sql "$server/_internal/migrations/firm/0037_access_policy.sql"
cmp migrations/control_plane/0028_invited_access.sql "$server/_internal/migrations/control_plane/0028_invited_access.sql"
cd "$directory"
env -i PATH=/usr/bin:/bin HOME="$directory" TMPDIR="$directory" "$server/LegalCopilot" --live-test
```

2.0.4 test package SHA-256 0b2c43fc869afb80525157896b7d74982e6601d6126d0fd436eb0fe6ce0dbda6. Frozen self-tests, ad hoc integrity, plist checks, bundled file comparisons and isolated loopback passed. Unsigned installer. Next gates require approved artwork, isolated Mac Installer and Dock checks, native Windows and independent signoff. No main merge.

## 2026-12-24 independent static security review checkpoint (accepted)
- Reviewed release-critical areas on `feature/phase2-users-ui` exact head `4913ea5ba`: R11 permission enforcement/revocation, confidentiality/cross-firm isolation, frontend stale state, SQL expressions/dynamic sites, transaction safety, administrator restrictions.
- `access_policy.py` (new) wired centrally into `user` dependency (`app.py:3567-3593`); route enforcement via `access.enforce`/`enforce_admin`; mutating access routes use `BEGIN IMMEDIATE` + `recheck` (`access_policy.py:148-154`, `_access_writer` `app.py:6987-6998`, rollback decorator `app.py:4250-4258`, `delete_case` `app.py:931-932`).
- Tenant-plane mutating routes consistently call `need()` firm-scoping before writes (`add_member`, `remove_member`, `new_task`, `patch_case`, `new_session`, `create_schedule_meeting`, `patch_schedule_meeting`, `delete_schedule_meeting`, schedule contacts, task claim); `case_draft_skeleton` (`app.py:8023`) uses parameterized firm-scoped reads.
- Admin demotion (`update_firm_member_role`, `app.py:7071-7140`) and membership suspension (`disable_user`, `app.py:7215-7284`) run `BEGIN IMMEDIATE` + rowcount re-check + session revocation + platform audit; last-active-admin lockout protected (`app.py:7110-7117`).
- Frontend stale state mitigated by `checkWorkspace`/`refreshRights` revalidating `/access/me` with `location.reload()` on role/active/version/effective_case_ids/memberships change (`static/index.html:82-104`); residual stale nav presentation only, no authorization bypass (server authoritative).
- `can`/`is_lead`/`_ensure_client_profile`/`upcoming`/`dashboard`/`cases`/`search_cases`/`schedule-preparation` all firm-scoped via parameterized queries; `enforce_admin` gated by `resolve_context` active status checks (`tenant_context.py:73-94`), so deactivated/suspended admins never reach admin enforcement.
- Conclusion: no confirmed defect; independent static review checkpoint accepted. No application changes required.

## 2026-12-24 R11 and R02 follow-up
Nemotron's preceding review was moved verbatim from the uncommitted root report addition. It covers 4913ea5bab0b90c728428fe1232f2dc9427ae2b3. The malformed Arabic label was local only. Application commit 0016d304d71d81fc2949d834552fc32cfa27c16b shares Arabic role names and retains مسؤول القضية for Lead.

macOS arm64, Python 3.12.16. Node reproduced the unexpected colon before correction. Syntax and three role assertions passed afterward. Access workspace browser smoke and encrypted temporary Path setup/recovery passed (2/2). Existing deprecation warnings only. New unsigned test package 2.0.5 SHA-256 35ed4d3971b2086df7e450cda0dfeb3c4ced8a78c9aeff2571e550442e2d6bdb passed frozen checks, strict ad hoc signature verification, both plist checks, HTML comparison and isolated loopback. No repeat of prior full suites or security audits. No migration or authorization changes. Pending approved artwork, isolated Mac installation/Dock/login/upgrade, native Windows, broader fictional acceptance and human review. No main merge.

```sh
sed -n '10,3172p' static/index.html | node --check
{ sed -n '13p;109,116p' static/index.html; echo "function cairoDateKey(){} function uiText(ar,en){return ar} require('node:assert/strict').deepEqual(['admin','associate','lead'].map(permissionName),['مسؤول المكتب','محامٍ مساعد','مسؤول القضية'])"; } | node
TMPDIR=/private/tmp PYTHONPATH=/private/tmp/r11-browser-packages /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.browser.test_acceptance.BrowserAcceptanceTests.test_access_workspace tests.test_desktop_setup
out=$(mktemp -d /private/tmp/lc-release-205.XXXXXXXX) && echo "$out" && PYINSTALLER_CONFIG_DIR=/private/tmp/lc-build-cache PYTHONPATH=/private/tmp/lc-freezer-bade4a6d8 /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.build_standalone 2.0.5 "$out/LegalCopilot-Standalone-Test-2.0.5-arm64.pkg"
set -e
pkg=/private/tmp/lc-release-205.YE4NT47a/LegalCopilot-Standalone-Test-2.0.5-arm64.pkg
shasum -a 256 "$pkg"
directory=$(mktemp -d /private/tmp/phase2-205.XXXXXXXX)
pkgutil --expand-full "$pkg" "$directory/package"
app=$(find "$directory/package" -name 'Legal Copilot Standalone Test.app' -type d -print -quit)
test -n "$app"
codesign --verify --strict "$app"
plutil -lint "$app/Contents/Info.plist" "$directory"/package/Payload/Library/LaunchAgents/*.plist
server="$app/Contents/Resources/server"
cmp static/index.html "$server/_internal/static/index.html"
cd "$directory"
env -i PATH=/usr/bin:/bin HOME="$directory" TMPDIR="$directory" "$server/LegalCopilot" --live-test
```

## R05 fictional Arabic evaluation and R02 build — 2026-12-24
Application 637a49eae71a5fe1b4abe6d23010e04cd0ef72ec on feature/phase2-users-ui, macOS arm64 Python 3.12.16. Before correction four subtests failed. Two short courtesy variants missed, direct historical lookup returned undated knowledge and an impossible date returned 200. Updated app.py, docs/ANTIGRAVITY_PHASE2.md and tests/test_litigation_workflow.py. No schema or evidence flag changes.

- E01–03 owner, firm_documents. Expected and received A17 from the reviewed fictional DOCX chunk with verified=false for three variants. Arabic ١٢٠٠ matched 1200. Larger, negative, decimal, changed hearing date and negated questions missed.
- E04–06 and E10. Conversation A17 then 2026-01-05 matched the explicit subject. Contract B did not inherit A. Review withdrawal stopped reuse. Other firm owner and nonmember lawyer/junior denied reuse, history and original. Owner original bytes matched. Focused prior scope and ambiguous subject regressions passed.
- E07–09. Empty verified_corpus abstained without sources. No LLM calls in the fictional conversation test. Explicit historical dates prevented direct and conversational reuse, invalid date returned 422. One mocked unsupported citation produced abstention and a citation warning. No external provider calls.
- 12 focused tests and one research browser smoke passed. Node syntax passed. OpenAPI export included as_of. Unsigned 2.0.6 SHA-256 a1957db5efe3169085d79bb09090b42c04a43ab3531474450bc3e3401924a386 passed frozen tests, strict ad hoc signature, plists, HTML comparison and loopback. Deprecation warnings only. Full prior suites omitted. Next R08 manual workflows, approved artwork, isolated Mac installation and native Windows remain pending. Fictional evaluation provides no legal sign-off.

```sh
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_litigation_workflow.LitigationWorkflowTests.test_fictional_contract_reuse
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.test_litigation_workflow.LitigationWorkflowTests.test_fictional_contract_reuse tests.test_litigation_workflow.LitigationWorkflowTests.test_review_queue_and_matter_reuse tests.test_litigation_workflow.LitigationWorkflowTests.test_arabic_scoped_research_scenarios tests.test_litigation_workflow.LitigationWorkflowTests.test_knowledge_review_reuse_and_evidence_change tests.test_research_prompt_injection_boundary
sed -n '10,3172p' static/index.html | node --check && TMPDIR=/private/tmp PYTHONPATH=/private/tmp/r11-browser-packages /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.browser.test_acceptance.BrowserAcceptanceTests.test_research_scopes_keep_metadata_and_firm_documents_separate
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.phase2_contracts | /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -c 'import json,sys; print([x["name"] for x in json.load(sys.stdin)["paths"]["/research/knowledge/reuse"]["get"]["parameters"]])'
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B - <<'PY'
from unittest.mock import patch
from tests.test_research_prompt_injection_boundary import ResearchPromptInjectionBoundaryTests, app
t = ResearchPromptInjectionBoundaryTests()
t.setUp()
with patch.object(app, "search", return_value=[t.hit]), patch.object(app, "LLM", return_value="رقم العقد A17 [99].") as model:
    result = app.ask(object(), "ما رقم العقد؟")
    model.assert_called_once()
    assert result["abstained"] and result["answer"] is None
    print(result["message"])
PY
out=$(mktemp -d /private/tmp/lc-release-206.XXXXXXXX) && echo "$out" && PYINSTALLER_CONFIG_DIR=/private/tmp/lc-build-cache PYTHONPATH=/private/tmp/lc-freezer-bade4a6d8 /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.build_standalone 2.0.6 "$out/LegalCopilot-Standalone-Test-2.0.6-arm64.pkg"
set -e
pkg=/private/tmp/lc-release-206.r8U6SPkR/LegalCopilot-Standalone-Test-2.0.6-arm64.pkg
shasum -a 256 "$pkg"
directory=$(mktemp -d /private/tmp/phase2-206.XXXXXXXX)
pkgutil --expand-full "$pkg" "$directory/package"
app=$(find "$directory/package" -name 'Legal Copilot Standalone Test.app' -type d -print -quit)
test -n "$app"
codesign --verify --strict "$app"
plutil -lint "$app/Contents/Info.plist" "$directory"/package/Payload/Library/LaunchAgents/*.plist
server="$app/Contents/Resources/server"
cmp static/index.html "$server/_internal/static/index.html"
cd "$directory"
env -i PATH=/usr/bin:/bin HOME="$directory" TMPDIR="$directory" "$server/LegalCopilot" --live-test
```

## R08 integrated fictional acceptance — 2026-12-24
macOS arm64, Python 3.12.16, Playwright Chromium. Started at 637a49eae. Server session switched to B while the dropdown showed A. 8013ddffbb01a9cb088c29ac20102a7ab21199ba sets selected on the active option. No cross-firm disclosure observed. Screenshot review then found Arabic role text in English and navigation hint overlap. a391feaebc83a63720cc1e39ee6ccf5122ca7db2 localizes roles and separates the hint. Files across both commits were static/index.html, static/design-tokens.css, tests/browser/test_acceptance.py and tests/test_frontend_ux_contract.py.

- Four distinct focused browser tests and three frontend contract tests passed. Includes keyboard collapse/reload, delayed A search across B switch, reload and return, mobile RTL MFA setup, one recovery acceptance then 401 on reuse, two old sessions rejected, bilingual layout and navigation geometry.
- Additional mobile Chrome workflows passed. Filtered CSV included the meeting, excluded the out-of-range task and private marker. Rejected draft missed, corrected approval matched a polite Arabic variant and revocation stopped reuse. Generated dummy provider key masked, removed, consent cleared after model edit, junior UI hidden and GET denied 403. No external provider calls. Early harness timeouts during MFA and provider navigation resolved by waiting for the intended page. No CSP changes.
- Disposable desktop office via TestClient before the final cosmetic patch. Confidential DOCX and client PDF moved to matter Blue, stale writes 409, category history and previews passed. Nonmember junior and second firm denied list contents, detail, history, original and preview. Recovered to a fresh path, signed in, filtered results and reminder preference persisted, originals byte-identical. SHA-256 DOCX 23860e234fa4f5bad16275469be099856856a302c4241aa30ea05bb7eb11adeb and PDF b174e0397ab991a06f6cc8e8e595bd332e9d2725eeaa26bf71afd70a75abf566. Separate scheduler fixture with one due task and two runs captured one delivery. No email sent.
- Intermediate 2.0.7 superseded by unsigned test package 2.0.8 SHA-256 c8fb233becc4168aec52edffb624844fd9d7a100b2bc376ac8037a52a08cb00f. Frozen checks, strict ad hoc signature, plists, HTML/CSS comparison and isolated live test passed. Local scripts and synthetic screenshots retained outside Git. Previous full suites omitted. No backend, migration or evidence changes.
- Open gates include owner walkthrough, approved artwork, isolated Mac system installation/upgrade, Dock and login, native Windows, signing and human review. No main merge.

```sh
sed -n '10,3172p' static/index.html | node --check
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest -k active_firm_context tests.test_frontend_ux_contract
TMPDIR=/private/tmp PYTHONPATH=/private/tmp/r11-browser-packages /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.browser.test_acceptance.BrowserAcceptanceTests.test_switch_firm_with_pending_search tests.browser.test_acceptance.BrowserAcceptanceTests.test_mobile_mfa_recovery_and_logout
TMPDIR=/private/tmp PYTHONPATH=/private/tmp/r11-browser-packages /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.browser.test_acceptance.BrowserAcceptanceTests.test_switch_firm_with_pending_search tests.browser.test_acceptance.BrowserAcceptanceTests.test_phone_ui_readability_navigation_targets_and_contrast tests.browser.test_acceptance.BrowserAcceptanceTests.test_arabic_rtl_and_english_ltr_have_no_mobile_horizontal_overflow
/private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest -k mobile_navigation_hint tests.test_frontend_ux_contract && TMPDIR=/private/tmp PYTHONPATH=/private/tmp/r11-browser-packages /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m unittest tests.browser.test_acceptance.BrowserAcceptanceTests.test_mobile_mfa_recovery_and_logout
out=$(mktemp -d /private/tmp/lc-release-208.XXXXXXXX) && echo "$out" && PYINSTALLER_CONFIG_DIR=/private/tmp/lc-build-cache PYTHONPATH=/private/tmp/lc-freezer-bade4a6d8 /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.build_standalone 2.0.8 "$out/LegalCopilot-Standalone-Test-2.0.8-arm64.pkg"
set -e
pkg=/private/tmp/lc-release-208.P4wIYM6t/LegalCopilot-Standalone-Test-2.0.8-arm64.pkg
shasum -a 256 "$pkg"
directory=$(mktemp -d /private/tmp/phase2-208.XXXXXXXX)
pkgutil --expand-full "$pkg" "$directory/package"
app=$(find "$directory/package" -name 'Legal Copilot Standalone Test.app' -type d -print -quit)
test -n "$app"
codesign --verify --strict "$app"
plutil -lint "$app/Contents/Info.plist" "$directory"/package/Payload/Library/LaunchAgents/*.plist
server="$app/Contents/Resources/server"
cmp static/index.html "$server/_internal/static/index.html"
cmp static/design-tokens.css "$server/_internal/static/design-tokens.css"
cd "$directory"
env -i PATH=/usr/bin:/bin HOME="$directory" TMPDIR="$directory" "$server/LegalCopilot" --live-test
```

## R10 source search and R02 native preflight — 2026-12-24
Application feature/phase2-users-ui a391feaebc83a63720cc1e39ee6ccf5122ca7db2. No application edits. Reconciled PROJECT_STATUS.md and AI_TASK_BOARD.md against the recorded work. Option 3 is approved. The exact image could not be identified in Downloads, project assets or relevant project archives. The white scales SVG is not the approved gold L. Requested only the source location. No artwork generated or substituted. Final branded build awaits that file.

On Darwin arm64 the existing extracted 2.0.8 AppKit launcher ran with a unique temporary home and browser auto-open suppressed. Its regular application identity matched the bundle, setup returned HTTP 200 on a single loopback listener, and a normal NSRunningApplication termination request exited 0 with the child and listener gone. The Aqua RunAtLoad target matched the expected installed path. Six simulated preinstall cases passed with controlled receipt and process responses. Fresh and older versions allowed installation. Equal, newer, malformed and running-instance cases blocked it.

Read-only checks used the existing package. Initial sandbox volume discovery failed. Outside the sandbox FileVault was enabled and Installer listed one selected component. The signing check reported no signature (exit 1). No installed receipt was found. The host is not confirmed as an isolated install target. No live-volume install, OS policy change, login registration, Dock interaction, Windows execution or owner sign-off. No repeat R08, build or audit suites.

```sh
/usr/sbin/pkgutil --pkg-info app.legalcopilot.standalone.test
/usr/sbin/diskutil info / | grep -E 'Virtual|FileVault|Read-Only Volume'; /usr/sbin/installer -showChoicesXML -pkg /private/tmp/lc-release-208.P4wIYM6t/LegalCopilot-Standalone-Test-2.0.8-arm64.pkg -target /; /usr/sbin/pkgutil --check-signature /private/tmp/lc-release-208.P4wIYM6t/LegalCopilot-Standalone-Test-2.0.8-arm64.pkg
```

## Phase 2 stopping point — 2026-12-24

Final application revision at pause is feature/phase2-users-ui `a391feaebc83a63720cc1e39ee6ccf5122ca7db2` (local and remote). R06, R07 and R11 implementation, R05 and R08 fictional checks, packaging and extracted Mac acceptance are recorded above. Preserved the unsigned pre-branding 2.0.8 installer outside temporary storage. The copy matched the recorded SHA-256. No rebuild, repeated acceptance suite, application edit or merge.

```sh
set -eu
umask 077
release="$HOME/Downloads/Legal-for-Today-Releases/Phase-2/2.0.8"
pkg=LegalCopilot-Standalone-Test-2.0.8-arm64.pkg
mkdir -p "$release"
cd "$release"
set -C
cp -n "/private/tmp/lc-release-208.P4wIYM6t/$pkg" "$pkg"
printf '%s  %s\n' c8fb233becc4168aec52edffb624844fd9d7a100b2bc376ac8037a52a08cb00f "$pkg" > "$pkg.sha256"
shasum -a 256 -c "$pkg.sha256"
ls -l
```

Pending prerequisites are the original approved Option 3 file, an approved isolated Mac for installation and upgrade, and a native Windows NTFS test machine. Final branded installer and owner walkthrough await these gates. Use fictional offices for the walkthrough. Confirm branding, bilingual navigation, access boundaries, a hearing and export, offline research, backup and restore, then record the build digest and owner decision. Stop before Phase 3 until explicitly authorized.

## R10 source received and branded Phase 2 build

Application feature/phase2-users-ui `1eb95cc7611bf3cf79dfe1f71be003146c1a0117`. Original LegalForToday.ico SHA-256 b7da9e11fa9be6f80d8716ba4778dd4d18f6a6a535fbc2454792ed62c00179ff. Seven supplied PNG frames up to 256 px. No replacement artwork. Updated packaging/standalone/LegalForToday.ico, packaging/standalone/windows.iss, tools/build_standalone.py, static/index.html, static/design-tokens.css, static/app-icon.svg and static/apple-touch-icon.png.b64.

Node syntax, ICO identity, SVG payload, touch dimensions and Windows configuration checks passed. One isolated Chromium test verified login/sidebar pixel equality and favicon routing. Native iconutil failed inside the sandbox and passed outside it. Darwin arm64 Python 3.12.16 build and packaged self-tests passed. Strict ad hoc bundle verification, ICNS extraction, four bundled asset comparisons and NSWorkspace icon inspection passed. NSRunningApplication exposed the correct icon and quit normally despite a sandbox extension warning. No installed Dock interaction or Windows execution. A normal browser window may show its browser's taskbar icon.

Unsigned 2.0.9 installer SHA-256 6579712e1e9f08d674e3af80525ecfc9a95e91e1543c37a7940c846754923c63. Permanent copy verified with shasum. Owner guide prepared. Preserved 2.0.8. No repeated R08 or security suites. Pause continues pending isolated native installation, Windows validation and owner walkthrough. Phase 3 requires explicit approval.

```sh
sed -n '10,3172p' static/index.html | node --check
out=$(mktemp -d /private/tmp/lc-release-209.XXXXXXXX) && echo "$out" && PYINSTALLER_CONFIG_DIR=/private/tmp/lc-build-cache PYTHONPATH=/private/tmp/lc-freezer-bade4a6d8 /private/tmp/legal-copilot-litigation-workflow/.venv-phase2/bin/python -B -m tools.build_standalone 2.0.9 "$out/LegalCopilot-Standalone-Test-2.0.9-arm64.pkg"
cd "$HOME/Downloads/Legal-for-Today-Releases/Phase-2/2.0.9"
shasum -a 256 -c LegalCopilot-Standalone-Test-2.0.9-arm64.pkg.sha256
```

### 2026-12-27 — Phase 2 owner corrections, acceptance pending

Published [feature/phase2-users-ui](https://github.com/abdelmalek384/legal_copilot_latest/commit/f7dfab95a4a4724394981e37e2dcd6b4489df49b). Restored calendar styling with one view selector and direct day creation. Simplified cases, client-first uploads, local users and access, research views, search and overview colors.

Python 3.12.16 ran `python -B -m pytest -q tests/test_uploaded_filename_sanitization.py --tb=short` (8 passed, two warnings). Chrome ran tests/phase2_owner_checks.py against fictional data in Arabic and English at bab8c5a1f, including PDF/DOCX upload, preview and retrieval. FOCUS_SCHEDULE=1 passed at f7dfab95a on desktop and 390px. Keyboard-only selection remains unconfirmed. No broad rerun or installation.

[Installer review](https://github.com/abdelmalek384/legal_copilot_latest/blob/f7dfab95a4a4724394981e37e2dcd6b4489df49b/docs/PHASE2_MACOS_2.0.11_REVIEW.md) records unsigned 2.0.11, empty corpus and encryption gaps for live databases and originals. [Arabic beta draft v0.1](https://github.com/abdelmalek384/legal_copilot_latest/blob/f7dfab95a4a4724394981e37e2dcd6b4489df49b/docs/BETA_AGREEMENT_AR_v0.1.md) awaits owner and qualified Egyptian counsel review. Next check keyboard navigation and obtain personal owner review before closure. No main merge.

### 2026-12-27 — Functional walkthrough, Phase 2 OPEN

Published [76a94edf90357c84c6a90cc54c4b7f7059d40c22](https://github.com/abdelmalek384/legal_copilot_latest/commit/76a94edf90357c84c6a90cc54c4b7f7059d40c22) on feature/phase2-users-ui. A valid adjournment returned 201 while the new date was outside the displayed period. Scheduling now follows the date, checks Cairo dates, exposes both sides of the history and edits open items in a dialog. Hearing titles use the first note line. Unified library and case document search, added audited text copies and simplified research. Local passage lookup stays out of saved history. No native DOCX/PDF editing, provider changes or installer rebuild.

Python 3.12 focused checks passed (13 distinct tests, deprecation warnings). The successful selectors for python -B -m pytest -q with --tb=short were

- `tests/test_litigation_workflow.py tests/test_client_wide_document_search.py -k "adjournment_keeps or library_original or text_search_accepts"` (3)
- `tests/test_litigation_workflow.py -k "scoped_files or library_permissions or library_text"` (3)
- `tests/test_app_separate_database_runtime.py -k "document_metadata_search_is_limited or document_search_and_matter_indexes or research_conversations_are_isolated or research_conversations_are_private or research_context_does_not_cross"` (5)
- `tests/test_access_management.py -k "route_inventory or client_snapshot_future_and_research_history"` (2)

Chrome ran tests/phase2_walkthrough.py against a disposable office. Arabic and English passed, including keyboard navigation, 390px calendar, reload, client and case filtering, original bytes, annotated copies, local excerpts, evidence and restricted access. Separate two-firm fixtures verified revocation including research history. Initial SQL ambiguity and corpus schema errors were corrected. The upload test now verifies saved records via GET after a Chrome response-body wait stalled. 30 screenshots retained locally. Broad suites skipped per owner. Next gate is the owner's personal walkthrough. Release protections and legal review remain outstanding.

## Phase 2 operational simulation, 28 December 2026

Phase 2 open pending owner acceptance. Phase 3 prohibited. Local application branch `fix/phase2-simulation` at `efdd4bed2` derives from published `76a94edf9`. The owner walkthrough and existing packages were preserved. No external model or real client files were used.

- M2, 8 GiB, Python 3.12.16. Only the isolated office received the approved 11-seat and validity fixtures. The unchanged 10 uploads/hour throttle initially returned 429. Historical ingestion used an accelerated process-local clock, separate from the 30-day workflow run. This does not demonstrate 40,000 interactive uploads in 30 days.
- Stage A reached 100 clients, 400 cases, 4,000 originals and 3,200 activities before workflow additions. The 30-day run covered assigned access, hearing edits and adjournments, invalid dates, delegated tasks, annotations, invoice payments, reassignment and revocation. Disabling the secretary invalidated the active session even after reactivation. Concurrent reads returned zero errors in 384 measured operations. Forty direct restricted requests were denied across ten staff accounts after restore.
- Stage B reached 1,000 clients, 4,000 cases, 36,000 PDF and 4,000 DOCX originals, 30 drafts, 16,030 tasks and 16,038 hearing records. All original bytes matched the ingestion manifest. No empty text, broken adjournment links or foreign key violations. Twenty closed cases carry an Archived stage label because the application supports only open and closed status.
- Fixed active schedule history leakage, protected historical hearing details from subsequent edits, loaded month pages beyond 60 entries, added adjacent dates, document find and permission-aware copy controls. Reproduced the missing father passage on a bilingual DOCX. Library text existed outside the case-record index. A separate authorized keyword search now returns traceable excerpts. The 12 synthetic probes included 11 evidence matches and one empty result. Model answer quality remains untested. Separate optional OCR recovered a scanned receipt with an imperfect Arabic heading, marked unverified.
- Backup initially failed above 2,048 entries. The approved separate object allowance supports 40,000 canonical originals with the pre-existing ordinary-entry and byte limits. All 4,000 Stage A originals restored with matching hashes. Backup tests passed 51 tests and 30 subtests. Stage C is blocked by the backup limit.
- Local resumable evidence is in the ignored `runtime-data/sim-run/CHECKPOINT.md` and adjacent journals. No simulation records, credentials or packages belong in Git.
- Stage B encrypted backup, verification, restore, SQLite integrity check and all 40,000 restored hashes passed in 132.04 s. Peak RSS was 1.19 GiB. The 267 MiB bundle is local. Do not add originals beyond the approved allowance without revisiting recoverability.
- On the restored database, 11 authenticated in-process sessions returned zero HTTP errors across 390 measured operations. All 55 restricted-matter assertions passed. The initial calendar, client and document paths missed their targets. The final calendar preview counts 10,547 January hearings and fetches overflow on demand. Eight expansion checks returned complete ordered rows for busy days, including 530 tasks and 529 hearings. Dashboard and full case-list parity held across all 11 accounts.
- Final first-call / concurrent median / p95 in milliseconds, rounded. Dashboard 135 / 246 / 375, clients 15 / 239 / 310, cases 16 / 176 / 247, calendar 102 / 601 / 992, metadata 30 / 146 / 221, text 12 / 123 / 192. Peak process RSS 427 MiB. CPU user 14.55 s, system 33.28 s over 12.45 s elapsed. First call is process-cold with OS caches retained. Timings exclude browser rendering. Stage B live server approval was blocked. No full desktop acceptance or AI answer claim.

### Stage B browser acceptance at 72b33316a

Phase 2 remains open for personal acceptance. Live browser testing used the existing restored office with 1,000 clients and 40,000 originals. The source dataset and checkpoints were preserved.

- Chrome 159 at 1366 × 820, single observations through visible UI and two animation frames. Login to dashboard 810 ms, library 824 ms, next 25 rows 77 ms, combined client and case filter 852 ms, long document 123 ms, find 120 matches 43 ms. These are samples, not load percentiles.
- Eleven isolated browser logins with concurrent session requests passed 87 access checks. The manager reviewed users, three seniors delegated, six juniors received 403 on delegation and the secretary handled scheduling support without document access. Ten tasks completed in the mixed activity exercise.
- Calendar month view showed two entries and two more on one day. Adjacent dates had 0.55 opacity. Same-day adjournment was rejected. A later date persisted with history after reload. Expansion took 94 ms and adjournment 108 ms.
- The annotation editor started below the viewport. It now scrolls to the working text. A senior saved a separate copy. Checked cancellation and narrow layout at 390 px. Research shows one excerpt expanded initially and rechecks source access, case, version and text before highlighting. Manager, senior and junior exercised expansion. Changing scope and a simulated denial cleared excerpts. Two focused UI tests passed. Offline evidence is keyword retrieval without an AI answer guarantee.
- Six clean raster samples with bilingual OCR and whitespace normalization. Arabic character errors 24/140 and word errors 7/26 included incorrect dates and amounts. English errors 0/188 characters and 0/33 words. Compare every material fact to the original.
- Backup entry checks accepted 40,000 originals and rejected 40,001 and 2,049 ordinary entries. Twelve focused backup tests passed including cross-firm, path, size and integrity checks. Avoid adding more originals at this limit. No repeat backend benchmarks, installer work or Stage C.

### Owner walkthrough corrections at 018ce276f

Phase 2 remains open. The owner rejected the earlier walkthrough. Use the existing restored Stage B office for the next decision. No migrations, providers, billing changes, packages or new dependencies.

- Chrome reproduced the lost selection after moving a hearing. The old date had no active hearing. Navigation still worked, so a full freeze remains unconfirmed. After correction the destination was selected in 127 ms and survived as an active event after reload. History, overflow, rapid day changes, adjacent dates and month navigation were checked. Reset initially picked the last case. Explicit selection of All fixed it.
- Schedule text now matches before paging and calendar preview. The restored database and browser agreed on 2,641 January tasks in open matters for a known title, one after matter filtering. Combined court, status, title and team returned 94 cases. A delayed older query lost to the newer search. Checked invoice, user and document filters, 25-row paging, global file opening and secretary denial.
- Clients now open from a paginated list or folders. General files exclude case documents. Personal section order and visibility operate on authorized sections. Cases show leads, workload, upcoming hearings and deadlines. The reader has zoom, fullscreen, text search, copying and history. Original formats remain read-only.
- Offline case and document searches show quotations. Two individual family questions located different passages in the original local document. A combined question located both and an ambiguous pronoun returned zero. This is keyword retrieval with no inferred parentage. No source content was published.
- Guided role setup uses existing server membership, preview and policy checks. Desktop browser testing stopped at review because all seats are occupied. Temporary-office tests covered creation, assignment, server preview, task creation, reassignment, revocation and direct denial. The secretary preset uses a restricted junior policy. Multiple writes can require manual completion after interruption.
- Targeted Python and frontend checks passed after corrections. Chrome inspection covered manager, senior, junior and secretary, Arabic and English, desktop and 390 px. Secondary catalog and advanced extraction controls received code review only. No full suite, broad benchmark or installer build. Keep acceptance pending owner review.

## Phase 2 document and research review · 30 December 2026

Phase 2 remains open for owner acceptance. Local application checkpoint d8af31bee precedes cb6458b30 on fix/phase2-simulation. GitHub tips observed with git ls-remote were 018ce276f for the app and 5105c45c9 for coordination/project-control. Local work only.

Chrome 159 used the existing restored office for read checks and a separate temporary small-office snapshot for writes. The first queue test removed the PDF by mistake, leaving two DOCX files. The corrected run checked both filenames before sending and indexed 2/2. Duplicate DOCX results in that office reflect the earlier uploads.

| Fictional input | Expected | Observed | Outcome |
|---|---|---|---|
| When will goods be delivered? | Both dates | Friday in DOCX, Tuesday in PDF | Pass |
| البضاعة هتتسلم امتى | Matching delivery clause | DOCX with Thursday clause | Pass |
| من هو والد ليلى؟ | فريد | Exact Arabic sentence retrieved | Pass |
| Who is her father? | No unrelated names | No hits | Pass |
| What is Lily’s telephone number? | No invented number | No hits | Pass |
| 345 and ١٢٣ | Match alternate digits | DOCX ٣٤٥ and PDF 123 | Pass |
| Was payment made? | Preserve negation | DOCX passage includes Payment was not made | Pass |
| Who is Lliy? | No invented correction | No hits, no typo recovery | Pass for abstention |
| Who is Omar's father? | Adel in permitted family file | Client search returned five passages, selected file one, exact sentence expanded | Pass |
| What is law number ١٢ of ٢٠٠٣? | Metadata request | HTTP 200, no substantive legal conclusion checked | Transport only |
| What is the law about Case_A_١٠٠%_Contract? | Only synthetic target | Matched target without decoy in isolated test | Pass |
| Which verified law covers notices? | Empty corpus indicated | UI reported no verified text, HTTP 200, memo contained question | UI and transport pass, answer quality unassessed |

The private long-document check stayed local. All 117 matches appeared together. Reverse navigation reached 117/117. Browser checks covered zoom, fullscreen, selected-text research, combined filters, pagination, reset and optional PDF split. A saved working copy returned 201 and original bytes remained identical. A version change cleared stale evidence. Live excerpts have no durable snapshot and cannot be saved or exported as memos. A stored turn exported and saved to an authorized matter (201). The test conversation was renamed and deleted.

The directory showed eleven accounts. A secretary label describes a restricted permission preset on an underlying junior account. Both senior and junior case queries returned five hits. The restricted account had no research link. A direct confidential selection returned 404 for senior and junior and 403 for secretary. Revocation, cross-firm and history checks used isolated tests. English and Arabic narrow layouts measured 390 CSS pixels at scale 1.

Focused Python run passed 21 tests with 367 deselected and three warnings. Inline scripts passed node --check. No broad benchmarks, new AI provider, billing work, migration, release build, Stage C or Phase 3. Offline matching returns up to five excerpts, cannot reconcile conflicts or guarantee recall, and does not establish legal correctness. No native Word or PDF editing. The original and case-upload paths have different copy capabilities. Pending owner review.

## Phase 2 closure report · final research actions

**Phase 2 CLOSED — 30 December 2026.** The owner officially accepted application commit `7689bcbee33b16578ecac95616bc060bfff156f4` on `fix/phase2-simulation` and approved GitHub publication of the application and coordination report. This decision supersedes earlier pending-acceptance entries. The documented limitations remain on record. Phase 3 remains unauthorized.

The reviewed empty-result change at 2f6bbff5b kept scope changes explicit, removed empty evidence panels and moved technical actions to More. Nine targeted tests passed in that earlier run. The last acceptance defect was a shortcut that focused the composer without initiating a search. The dates shortcut inserted sample text and comparison stopped at file selection.

| Action | English and Arabic Chrome 159 observations on the restored office |
|---|---|
| Find evidence | Missing case and empty question prompted for input. “Who is Omar's father?” and “من هو والد عمر؟” retrieved the expected Adel / عادل passage in case 1 and in client 1. Five English and three Arabic matches returned per scope. |
| Find dates | Case 1 returned five date excerpts in each language, including 2030-01-07. The action recognizes valid year-first or day-first numeric dates with a four-digit year. Results are limited to five occurrences and do not constitute a deadline calculation. |
| Compare documents | The picker requested two distinct documents. Lease1.pdf and Dispute1.pdf returned two excerpts and highlighted 10037 and 10537. The supporting passage opened. Comparison covers the initial extracted excerpt of each document, up to 500 characters, and highlights words and numbers absent from the other excerpt. It cannot establish clause equivalence or detect every edit. |

Unavailable shortcuts were hidden in the empty verified-law scope. No fallback to office data was used. Existing authorization applies before reading either document store. The focused tests exercised Arabic digits, invalid dates, missing and duplicate selections, cross-firm denial, revocation, empty states and source revalidation. Four passed initially. One frontend ordering assertion failed when initial highlighting used the same DOM method as full-source expansion. The corrected rendering path passed that test on rerun. Inline script syntax and git diff checks passed.

Changed application files were app.py, static/index.html and tests/test_litigation_workflow.py. No schema, billing, provider, installer or dataset changes. Prior OCR errors, empty verified corpus, original-file editing limitations and the 40,000-original backup ceiling remain as documented above. No new broad simulation or claim of full-suite coverage.
