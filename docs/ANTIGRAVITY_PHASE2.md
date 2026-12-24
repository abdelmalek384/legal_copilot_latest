# Antigravity integration notes

Use the signed-in session and active firm cookies. Copy lc_csrf into X-CSRF-Token on mutations. Clear cached results on firm changes. Treat 403 as forbidden, 404 as unavailable, and 422 as invalid input. Never log prompts, credentials, private notes or document contents.

## Research

- GET /admin/research-config returns provider, model, endpoint, external_processing_approved, matter_processing_approved, monthly_limit, monthly_used and api_key_masked. The mask is a presence boolean. No secret is returned. Usage resets on the first provider reservation of a new Cairo month.
- PUT the same path as admin with provider, model, endpoint, external_processing_approved and matter_processing_approved (strict booleans, default false), monthly_limit (0 means unlimited), optional api_key or remove_key. Omit the key to retain it for the same provider. Changing providers clears it unless replaced. A missing encryption key prevents saving a credential (503). Offline requires an empty endpoint and no consent.
- Ask a firm administrator separately before enabling matter processing. Omission or false revokes it on save. Migration 0036 starts all offices with matter processing disabled. Provider consent and current case access are also required. Managed deployments still require explicit operator approval. Standalone research honors explicit denial and uses the office setting when no deployment setting exists. Matter prompts may contain personal data despite masking common identifiers. Use fictional data only.
- Claude accepts https://api.anthropic.com/v1/messages and Gemini accepts https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent. Local accepts HTTP on 127.0.0.1 ports 11434 and 1234 at /v1/chat/completions. POST /admin/research-config/test sends synthetic text. Expect 409 for unavailable configuration and 502 for provider failure.
- POST /research/conversations then POST /research/conversations/{id}/messages with message and optional scope, case_id and as_of. New verified_corpus and firm_documents questions without an explicit date attempt reuse. Within one scope and matter, an explicit repeat or a supported Arabic follow-up can reuse approved evidence. For example, وما موعده؟ can refer to a single previously identified request. The server rechecks the anchor and the new evidence. A hit includes reused=true, knowledge_id, answer, sources, approved_by and provider_independent=true. Handle abstentions and sources-only responses separately.
- Explicit review uses POST /research/knowledge with question, answer, optional case_id and sources (1–50 objects with id). A lawyer or admin needs lead access for a case. The default scope requires verified versioned corpus hits. For firm_documents supply case_id and reviewed chunk IDs. A 201 response includes id, status and sources. Resubmitting the same normalized question in that scope replaces the answer and clears votes. Never post automatically. Approval does not confer legal verification.
- GET /research/knowledge/reuse with question, scope and optional case_id returns reused=false on a miss. POST /research/knowledge/{id}/feedback?helpful=true or false replaces the caller's vote. POST /research/knowledge/{id}/revoke withdraws approval. The separate pending queue is documented below. Migration 0032 invalidates older approvals without evidence hashes.

## Documents

GET /documents/search supports q, case_id, file_type, extraction_status and classification. GET /documents/search-text accepts q and client_id. Both support limit up to 100 and offset. Under /cases/{cid}/docs/{document_id}, GET /classification before a lead PUT /classification with expected_version, optional note and category (unclassified, court_judgment, contract, pleading, correspondence or evidence_or_receipt). GET /original/preview opens PDF or escaped DOCX text in a separate authenticated tab. Framing is denied. Do not cache the response.

## Scheduling

GET /api/schedule takes start and end dates, repeated client_ids, case_ids and activity_types, offset and limit (maximum 500). GET /api/schedule/export.csv uses the dates and repeated filters and exports all matching authorized rows. Only hearing rows include official notes. Private notes are excluded from the column list.

GET and PUT /api/schedule/preferences use preferred_view (calendar, cards or list), density (comfortable or compact), font_size (12–24) and sidebar_expanded (boolean, default true). Send all four on each save to avoid resetting omitted values. GET and PUT /reminder-preferences use eight booleans defaulting to true. Send email_enabled, deadline_7_days, deadline_3_days, deadline_1_day, deadline_day_of, deadline_overdue, session_day_of and task_reminders.

## Onboarding

Authenticated admins use GET /setup/health and GET /setup/first-run. The latter starts timing and returns firm_id, is_demo, checklist, completed, total, firm_profile, first_case_id, health and timing fields. GET /users lists users. GET and POST /invitations list and create invitations. POST /invitations/{invitation_id}/revoke withdraws one. These routes assume an initialized installation and existing identity.

## Request conventions and account management

Send JSON unless a route specifies multipart or query parameters. Use ISO calendar dates. Keep server IDs opaque and scoped to the selected firm. A 409 on a versioned mutation requires a reload before another edit. A 401 requires sign-in. Send credentials only in request bodies and keep them out of browser persistence.

| Method and path | Request and result |
|---|---|
| POST /login | email and password. Retain session cookies and honor MFA challenges. |
| POST /session/firm | firm_id. Reload all firm-specific state on success. |
| GET /firm/profile | Admin profile for the selected firm. |
| PUT /firm/profile | name (2–120), phone (7–30) and address (up to 300). Returns the updated profile. |
| POST /invitations | email and role (lawyer or junior). Direct creation through POST /users is disabled. |
| POST /invitations/{invitation_id}/revoke | reason (5–500 characters). |
| POST /invitations/accept/new | token, name and password. |
| POST /invitations/accept-existing | Signed-in invitee supplies token. |
| PUT /users/{uid}/role | Admin supplies role (admin, lawyer or junior). |
| POST /users/{uid}/disable | No body. Disable membership in the current firm. |
| POST /users/{uid}/enable | No body. Restore membership. Neither action permits self-targeting. |

## Research decisions and evidence

To rotate a provider key, send the full settings PUT with a replacement api_key. Use printable ASCII without spaces. Consent requires a JSON boolean. A blank key is invalid. Send remove_key=true without api_key for removal. Key events are recorded without credential values. Only administrators may read, change or test settings. A synthetic connection test is separate from the monthly answer counter.

| Method and path | Request and result |
|---|---|
| POST /research/reviews | question (3–2000), answer (1–20000), sources (1–50 objects with id), optional case_id and scope. Returns 201 with id and pending status. |
| GET /research/reviews | Optional case_id selects that exact matter. Omit for firm-wide proposals. Returns a list of pending snapshots with id, submitted_by, created_at and proposal fields. Lawyer or admin required, plus lead access for a matter. |
| POST /research/reviews/{review_id}/decision | action is approve or reject. Approval may include a corrected answer. Rejection requires reason (up to 2000). Approval returns knowledge id, approved status and sources. Rejection returns rejected status. A repeated decision returns 409. |
| GET /research/knowledge/reuse | question, scope (verified_corpus by default or firm_documents), and case_id (required for firm_documents). Optional as_of (YYYY-MM-DD) disables reuse of undated answers. Invalid dates return 422. Only current, approved evidence can be reused. |
| POST /research/knowledge/{knowledge_id}/feedback | Required query parameter helpful. Returns ok. A correction clears existing votes. |
| POST /research/knowledge/{knowledge_id}/revoke | Reviewer withdrawal. Returns ok. |
| GET /research/conversations | Current user's conversations. |
| GET /research/conversations/{conversation_id} | Returns conversation and messages with parsed sources and result. Inaccessible case context can return 404. |
| PATCH /research/conversations/{conversation_id} | title, up to 120 characters. |
| DELETE /research/conversations/{conversation_id} | Remove an owned conversation. |
| POST /research/conversations/{conversation_id}/messages | message up to 2000 characters. Scopes are verified_corpus (default), firm_documents (requires case_id) and all_permitted. Response includes question, answer and answer_id. Do not assume every response has reused. |
| POST /research/conversations/{conversation_id}/save-to-matter | case_id and message_id. Returns 201. Save case-bound answers only to their original matter with current access. Public corpus answers may be saved to an accessible matter. A 404 can indicate revoked access, a different destination or ambiguous provenance. |
| POST /research/discover | q (2–200) and optional as_of. Metadata discovery only. |
| GET /research/answers/{answer_id}/rating | Read the caller's rating. |
| PUT /research/answers/{answer_id}/rating | rating (correct, partially_correct or wrong), cited_article_accuracy (right, wrong or not_applicable), optional expected_article_ids, answerable and notes. This does not approve knowledge. |

A matter source carries id, document_id, case_id, citation, page, verified=false, sha256, original_sha256 and review_id. Its latest extraction decision must be accepted or corrected and match the current text. Recheck or missing evidence blocks reuse. A corpus source includes document_version_id, source_id, ref and provenance_sha256. Evidence changes can return 409 during approval, or 422 when a source no longer qualifies. Refresh the queue and request a new submission. Do not render a proposal as an approved answer.

## Library and original files

Library records have their own IDs and may retain private originals. They do not share IDs with retained original files. Use include_library=true on GET /documents/search-text to receive a separate library_items list with the same limit and offset. The total counts matter hits only. Never use a library ID in a matter attachment or extraction-review request.

| Method and path | Request and result |
|---|---|
| GET /clients | Accessible profiles and matters. Check can_edit before editing. |
| POST /clients | Admin sends name and optional phone, email, address and notes. Returns profile with id. |
| PUT /clients/{client_id} | Same profile fields. |
| POST /documents/library/import-text | Multipart file (PDF or DOCX, up to 15 MB). Supply location, category and any destination ID as query parameters. Imports up to 300000 characters without OCR. Returns 201 with id, version, verified=false and original_file_retained=false. Keep the original separately. |
| POST /documents/library | name (1–200), text (1–300000), location, category and destination ID as applicable. Returns 201 with id and version. |
| GET /documents/library | Optional q (normalized title and body search), category, client_id, case_id, limit (1–100) and offset. Returns items with id, name, category, client_id, case_id and version. |
| GET /documents/library/{document_id} | Same record plus text. Render as escaped text. Inaccessible records return 404. |
| PUT /documents/library/{document_id}/location | location, destination ID if needed, category and expected_version. Returns id and incremented version. A stale version returns 409. |
| POST /cases/{cid}/docs | name and text. Returns document_id, sha256 and chunks. |
| POST /cases/{cid}/upload | Multipart file up to 15,000,000 bytes. Check original_file_retained before offering download. |
| GET /cases/{cid}/docs/{document_id}/original | Authorized attachment with verified bytes. |
| GET /cases/{cid}/docs/{document_id}/chunks | Extracted passages and review candidates. |
| POST /cases/{cid}/docs/{document_id}/chunks/{chunk_id}/review | outcome (accepted, corrected or needs_recheck), optional note and page_reference. Corrections require corrected_text and expected_text_sha256. Returns 201 with review_id. |
| GET /cases/{cid}/docs/{document_id}/reviews | Extraction history. |

Library locations are client with client_id, case with case_id, or confidential with neither. Confidential records are admin-only. Client readers need access to a matter of that client unless admin. Client editors need lead access to a client matter or admin. Case records use case membership for reading and lead access for writing. Only admins can change location. Category values are unclassified, court_judgment, contract, pleading, correspondence and evidence_or_receipt.

## Scheduling details

The schedule returns items, total, offset and limit. Use an ordered range of at most 366 days. Defaults include task, hearing and deadline. Request meeting explicitly. Repeated filters are separate query parameters. An inaccessible selected case or client yields 404. CSV exports escape formula-like values. Keep preparation fields out of exported content.

| Method and path | Request and result |
|---|---|
| GET /api/hearings/print.html | start and end. Returns an Arabic printable hearing sheet. |
| GET /api/schedule/views | Caller-owned saved filters, pinned first. |
| POST /api/schedule/views | name, filters object and pinned boolean. Returns 201 with id. |
| PUT /api/schedule/views/{view_id} | Replace the same fields. |
| DELETE /api/schedule/views/{view_id} | Returns ok. |
| GET /cases/{cid}/meetings | Up to 500 meetings, latest first. |
| POST /cases/{cid}/meetings | title, starts_at, ends_at, optional assignee, location, notes, priority and related_hearing_id. Returns 201 with meeting. |
| PATCH /cases/{cid}/meetings/{meeting_id} | Lead edits meeting fields except related_hearing_id. status accepts scheduled, completed or cancelled. Only assignee may be cleared with null. |
| DELETE /cases/{cid}/meetings/{meeting_id} | Lead deletion. Returns ok. |
| GET /cases/{cid}/schedule-contacts | Case contacts. |
| POST /cases/{cid}/schedule-contacts | name and optional role, phone, email and notes. Returns 201. |
| DELETE /cases/{cid}/schedule-contacts/{contact_id} | Lead deletion. |
| GET /cases/{cid}/schedule-preparation/{activity_type}/{activity_id} | Owner-specific fields for task, hearing or deadline. |
| PUT /cases/{cid}/schedule-preparation/{activity_type}/{activity_id} | Optional personal_notes, shared_notes, checklist, document_ids, contact_ids and reminder object. Omitted fields are preserved. Returns ok. |
| POST /cases/{cid}/tasks | title, optional assignee, due, priority and paired follow_up_of_type (hearing or meeting) and follow_up_of_id. Returns ok and id. |
| POST /cases/{cid}/litigation-stages | stage_type (first_instance, appeal, cassation or other), proceeding_name, case_number, case_year, circuit and court. Returns 201. |
| POST /cases/{cid}/sessions | date and optional note, decision and litigation_stage_id. |
| PATCH /cases/{cid}/sessions/{session_id} | note and/or decision. |
| POST /cases/{cid}/sessions/{session_id}/adjournments | next_date, reason and optional note. Returns 201. |
| GET /cases/{cid}/sessions/{session_id}/history | Hearing history. |

The scheduler runs outside HTTP. SMTP acceptance is distinct from inbox delivery. Saving a preparation reminder object alone does not guarantee dispatch. Do not send email from the browser.

## OpenAPI handoff

The integration team can export the Phase 2 schema from the checkout with `.venv-phase2/bin/python -m tools.phase2_contracts`. It writes JSON to standard output and requires no database connection. Use the component references for request bodies, query fields, enums and limits. Success responses describe stable fields and permit additional metadata. Some nested records, including health checks and extracted intelligence, remain extensible objects. Error codes describe possible categories across routes. The service can return a detail string, a validation list with loc, type and msg, or a structured detail object. Handle 413 for oversize content, 415 for unsupported formats, 429 for throttling, 502 for failed provider tests and 503 for unavailable storage, keys or audit writes. Do not expose server exception text.

### Account and setup operations

| Method and path | Authorization, input and result |
|---|---|
| GET /setup/first-run | Admin. Returns the checklist, timing, firm profile and health. |
| GET /setup/health | Admin. Returns checks, ready_for_test_reminder and all_configured. |
| POST /setup/test-reminder | Admin. May send email to the signed-in user. Inspect status and localized messages even on HTTP 200. |
| GET /users | Firm members. Non-admin users see active identities only. |
| GET /invitations | Admin. Returns invitations with status and timestamps. |
| POST /account/recovery/request | Public. email. Always present the generic message without confirming account existence. |
| POST /account/recovery/consume | Public. token and new_password. On success prompt for sign-in. |
| POST /account/password | Signed-in user. current_password and new_password. Success revokes sessions and requires login. |
| POST /account/mfa/enroll | current_password. Show the secret or otpauth_uri only to the enrolling user. |
| POST /account/mfa/confirm | current_password and code. Show recovery_codes once. |
| POST /account/mfa/verify | code or recovery_code. Returns mfa_verified, factor and recovery_codes_remaining. |
| POST /account/mfa/re-enroll | current_password and recent verification. Returns a new enrollment secret and expiry. |
| POST /account/mfa/recovery-codes/rotate | current_password and verification factor. Replace the previous recovery codes. |
| POST /account/mfa/disable | current_password and verification factor. Enforcement policy can prohibit disabling. |

### Research and schedule operations

| Method and path | Authorization, input and result |
|---|---|
| GET /admin/research-config | Admin. Masked credential state and monthly counters only. |
| PUT /admin/research-config | Admin. Complete provider settings. Returns ok and api_key_masked. |
| POST /admin/research-config/test | Admin. No body. Returns ok and message after synthetic processing. |
| POST /research/conversations | Signed-in user. No body. Returns an owned conversation. |
| POST /research/knowledge | Explicit reviewer operation. Body matches the submission schema. Returns 201 with id, approved status and checked sources. |
| GET /research/answer-ratings | Admin. limit up to 500 and offset. Returns items, total, limit and offset. |
| GET /research/answer-ratings/export.csv | Admin. Private firm CSV. Never forward to training services. |
| GET /api/schedule | Authorized open cases only. See range and filters above. |
| GET /api/schedule/export.csv | Same case and client authorization as list. Returns text/csv. |
| GET /api/schedule/preferences | Signed-in user's display preferences. |
| PUT /api/schedule/preferences | Full display settings including sidebar_expanded. Returns saved preferences. |
| GET /reminder-preferences | Signed-in user's eight notification booleans. |
| PUT /reminder-preferences | Full notification settings. Returns ok and the saved booleans. |
| GET /cases/{cid}/litigation-stages | Case access. Ordered stages. |
| GET /cases/{cid}/sessions | Case access. Hearing list. |

### Binary storage and history

| Method and path | Authorization, input and result |
|---|---|
| GET /clients/{client_id} | Accessible profile and visible matters. |
| GET /documents/search | Authorized metadata matches, statuses and page counters. |
| GET /documents/search-text | Extracted passage matches. Use include_library for the separate library list. |
| POST /documents/library/upload | Multipart file plus the same location query fields as import-text. PDF or DOCX. Returns 201 with id, version, sha256, verified=false and original_file_retained=true. |
| GET /documents/library/{document_id}/original | Current library read permission. Returns application/octet-stream attachment. |
| GET /documents/library/{document_id}/original/preview | Same permission. Sandboxed PDF or escaped HTML. |
| GET /cases/{cid}/docs/{document_id}/original/preview | Current matter access. Same preview formats. |
| GET /cases/{cid}/docs/{document_id}/classification | Matter access. Returns classification, events and can_edit. |
| PUT /cases/{cid}/docs/{document_id}/classification | Lead. Returns document_id, classification and saved. |
| GET /documents/library/{document_id}/history | Admin. Returns version, original_sha256 and ordered location and category events. Move all library records before deleting a case. A remaining link returns 409. |
| GET /cases/{cid}/docs/{document_id}/transfer | Admin at the current case. Read version, sha256, hold and storage state and ordered transfer events before moving. |
| POST /cases/{cid}/docs/{document_id}/transfer | Admin. destination_case, expected_version (initially 1) and expected_sha256. Returns document_id, case_id, version and sha256. |
| POST /cases/{cid}/docs/{document_id}/original/legal-hold | Admin. reason. Returns document_id, legal_hold and hold_set_at. |
| POST /cases/{cid}/docs/{document_id}/original/legal-hold/release | Admin. reason. Returns document_id, legal_hold and hold_released_at. |
| GET /cases/{cid}/docs/{document_id}/original/legal-hold/events | Admin. limit up to 200 and offset. Returns events and pagination. |
| POST /cases/{cid}/docs/{document_id}/original/deletion-requests | Admin. reason. Returns document_id, request_id and status. |
| POST /cases/{cid}/docs/{document_id}/original/deletion-requests/{request_id}/approve | Different admin. reason. Approval is separate from purging bytes. |
| GET /cases/{cid}/docs/{document_id}/original/deletion-requests | Admin. limit up to 200 and offset. Returns requests and pagination. |

Library search and detail include original_sha256 when ready. A null hash means no ready original. Library moves preserve the original and increment the record version. Case originals move only between cases. Holds, changed hashes or versions, deletion requests, extraction reviews, classifications, linked research passages and preparation links can prevent transfers. On 409 reload and review the existing records. Never remove a hold or audit record to force a move.

## Desktop and managed distribution

The preview launchers use Python 3.12 and a temporary loopback browser form. They refuse production mode. The form accepts one successful operation and expires after ten minutes. Its token is private to the local launcher. Do not integrate that form into the hosted API. Use the existing first-run checklist after sign-in.

New installations create independent keys in recovery.lck protected by a separate recovery phrase. Keep an offline copy and store the phrase separately. Stop all writers before backup. Recovery requires the encrypted bundle, the recovery file, the phrase and a new directory. Account-password reset cannot replace the vault. Windows exclusive restore requires native acceptance before release.

The managed client uses the firm's approved HTTPS deployment. Release engineering runs tools.package_managed_client on the native build host with the release evidence, signing identity and version. Customers install the signed platform package and sign in. The package opens the service at desktop login and contains no Python runtime, credentials or case data. The service must be reachable. Server updates remain subject to the existing deployment gates. Client updates require a newer signed package. A preview build or an unsigned test fixture must never be distributed as production.

## Session and matter navigation

Target backend `7e35af44f013fd67afbdcb39c2baa02b5648504d`. Use the exporter from this handoff revision. See [standalone acceptance](PHASE2_ACCEPTANCE.md) for setup and fictional workflows.

| Method and path | Client behavior |
| --- | --- |
| GET /session | Hydrate identity, active firm, roles and MFA flags before mounting private screens. On 401 clear private state and sign in. |
| POST /logout | Clear all local state even on audit_warning. The server revokes the session before writing the audit event. |
| GET /cases | Authorized matters with open_tasks and done_tasks counts. |
| GET /cases/search | Filter by q and status (empty, open or closed). Use limit 1–100 and offset 0–100000. Returns items and total with paging fields. |
| POST /cases | Send CaseIn with client details or the matching client_id. Refetch the created id and refresh the returned client_id. |
| GET /cases/{cid} | Read the authorized matter and nested collections. Fees are visible to admins and leads. Gate file actions on original_available and refresh after transfer. |

Use same-origin browser requests. The server manages lc_firm and lc_session. Cancel pending requests and discard responses for a prior firm on switch. Require server authorization on every operation even when an action is hidden. Re-read versioned resources on conflict before offering another edit. Keep exports, previews and recovery codes out of offline caches. Persist sidebar_expanded through schedule preferences. Distinguish account recovery from local office recovery.

## Freeze acceptance

For the final backend correction, generate phase2-openapi.json from this checkout. Expect 113 operations on 88 paths and SHA-256 ae0fcc11ef57eb6af0d9d698ee309c3d3142d339d0df19fb3676487854576f18. The following baseline applies only to the original freeze.

Generate phase2-openapi.json with the command above. Expect 113 operations on 88 paths and SHA-256 fbd6f4dd8dbefb62098edee049468fb51c6deac523709fe96ce9207a6b36a394 in the locked environment. Use the existing Arabic RTL layout, typography and navigation. Keep the managed HTTPS and standalone experiences separate. Preserve the agreed design.

Use the fictional contract, correspondence and judgment under `tests/fixtures/demo_firm/` (also in the handoff archive). Never import them into the shared corpus. The [acceptance runbook](PHASE2_ACCEPTANCE.md) specifies the user journeys. Verify loading, empty, success, denied, conflict and retry behavior without leaking prior-firm state. Compare against the following executable examples in `tests/test_litigation_workflow.py`.

| Journey | Fixture test |
| --- | --- |
| Session, matter, logout and response shapes | test_handoff_live_responses |
| Hearing history | test_adjournment_keeps_previous_hearing_and_records_history |
| Private export, preferences and visibility | test_complete_private_schedule_export, test_schedule_filters_preferences_views_and_preparation_privacy |
| Preview, transfer and recovery | test_sidebar_and_sandboxed_previews, test_transfer_existing_original, test_library_original_move_and_backup |
| Scoped Arabic reuse and human review | test_arabic_scoped_research_scenarios, test_review_queue_and_matter_reuse |
| Consent, masking and roles | test_provider_consent_quota_and_credentials, test_provider_rotation_and_nonadmin_denial |

## R11 Users & Access handoff

Use the R11 exporter from this branch. Its 123 operations on 97 paths supersede the earlier freeze counts. SHA-256 is a23c64c82f55640c521abb7b5d1c300057463a5c6c715b237e459d79c0ea2a1c. The browser must fetch fresh permissions on sign-in, firm change and after access changes. Clear private state on denial, cancel stale requests, never cache access decisions offline.

| Method and path | Contract |
| --- | --- |
| GET /access/me | Current role, module actions and accessible case IDs. Hidden selections are omitted. |
| GET /admin/access/catalog | Available actions, scopes, reserved capabilities and handler requirements. All requirements on a handler must hold. |
| GET /admin/access/{uid} | Current firm member, policy version, selections, case roles and effective case IDs. |
| POST /admin/access/{uid}/preview | Evaluate the proposed replacement using the PUT body, without persisting it. Use the original version when saving. |
| PUT /admin/access/{uid}/limits | Full administrators can limit another active administrator. Send expected_version, administration and confidential. Restoring either capability requires confirm_broad. |
| PUT /admin/access/{uid} | Replace permitted actions and selections. Stale versions return 409. |
| GET /admin/access/{uid}/history | Latest 50 changes, limit 1–100. Actor, target, firm, timestamp and JSON snapshots with IDs only. |
| GET /clients/search | Search by q, optional limit up to 20. |
| POST /cases/{cid}/members | Admin assigns user_id and role (lead, associate or junior). |
| DELETE /cases/{cid}/members/{uid} | Admin removes assignment and clears affected task assignees. |

Use existing invitation, revoke, enable, disable and firm-role APIs. Never collect a password on another user's behalf. Existing memberships inherit role rules until managed. New invitation acceptances start without module access. Administration and confidential-library access are reserved for administrators. The separate limits endpoint can reduce either capability. Neither limit reduces other case or finance access. Only an unrestricted administrator can change administrator limits or firm roles. Those powers cannot be delegated by editing actions. Changing a firm role to admin is a separate privileged operation. Do not allow self-edit. Keep the last active administrator.

Send expected_version, scope, actions, case_ids, client_ids, include_future and confirm_broad. An empty action set denies modules while preserving sign-in, account security and personal preferences. Require cases.view for any grant and the relevant module view for each action. Effective actions remain subject to case membership, lead status, storage, platform role and AI consent. Preview before saving and explicitly confirm all, assigned or future-client access. On a conflict, reload and ask the administrator to review the new state.

All means every role-authorized matter. Assigned follows current and future explicit memberships. For non-admins those sets coincide because the role cannot access unrelated cases. Selected intersects membership with the listed cases and clients. By default client selection snapshots today's case IDs. With include_future true the live client relationship is used. Neither mode creates memberships. A client selection never opens confidential records. To revoke all module access, submit an empty selection and empty actions. Inherited access cannot be restored by omitting a field.

For the Arabic RTL and English LTR page, use searchable people and case lists, labeled keyboard-accessible checkboxes, a visible summary of inherited roles and a confirmation dialog showing the preview. Hide unavailable actions including export, AI, assignment and original-file actions. Some aggregate screens require multiple modules. The backend filters or denies data independently of the UI. Verify on desktop and mobile before acceptance.
