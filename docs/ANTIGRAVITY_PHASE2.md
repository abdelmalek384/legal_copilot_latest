# Antigravity integration notes

Use the signed-in session and active firm cookies. Copy lc_csrf into X-CSRF-Token on mutations. Clear cached results on firm changes. Treat 403 as forbidden, 404 as unavailable, and 422 as invalid input. Never log prompts, credentials, private notes or document contents.

## Research

- GET /admin/research-config returns provider, model, endpoint, external_processing_approved, monthly_limit, monthly_used and api_key_masked. The mask is a presence boolean. No secret is returned. Usage resets on the first provider reservation of a new Cairo month.
- PUT the same path as admin with provider, model, endpoint, external_processing_approved (default false), monthly_limit (0 means unlimited), optional api_key or remove_key. Omit the key to retain it for the same provider. Changing providers clears it unless replaced. A missing encryption key prevents saving a credential (503). Offline requires an empty endpoint and no consent.
- Claude accepts https://api.anthropic.com/v1/messages and Gemini accepts https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent. Local accepts HTTP on 127.0.0.1 ports 11434 and 1234 at /v1/chat/completions. POST /admin/research-config/test sends synthetic text. Expect 409 for unavailable configuration and 502 for provider failure.
- POST /research/conversations then POST /research/conversations/{id}/messages with message and optional scope, case_id and as_of. New verified_corpus and firm_documents questions without an explicit date attempt reuse. In a continuing conversation, only explicit repeat requests such as كرر الإجابة can reuse the preceding approved turn in the same scope and matter. A hit includes reused=true, knowledge_id, answer, sources, approved_by and provider_independent=true. Handle abstentions and sources-only responses separately.
- Explicit review uses POST /research/knowledge with question, answer, optional case_id and sources (1–50 objects with id). A lawyer or admin needs lead access for a case. The default scope requires verified versioned corpus hits. For firm_documents supply case_id and reviewed chunk IDs. A 201 response includes id, status and sources. Resubmitting the same normalized question in that scope replaces the answer and clears votes. Never post automatically. Approval does not confer legal verification.
- GET /research/knowledge/reuse with question and optional case_id returns reused=false on a miss. POST /research/knowledge/{id}/feedback?helpful=true or false replaces the caller's vote. POST /research/knowledge/{id}/revoke withdraws approval. The separate pending queue is documented below. Migration 0032 invalidates older approvals without evidence hashes.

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

To rotate a provider key, send the full settings PUT with a replacement api_key. Use printable ASCII without spaces. A blank key is invalid. Send remove_key=true without api_key for removal. Key events are recorded without credential values. Only administrators may read, change or test settings. A synthetic connection test is separate from the monthly answer counter.

| Method and path | Request and result |
|---|---|
| POST /research/reviews | question (3–2000), answer (1–20000), sources (1–50 objects with id), optional case_id and scope. Returns 201 with id and pending status. |
| GET /research/reviews | Optional case_id selects that exact matter. Omit for firm-wide proposals. Returns a list of pending snapshots with id, submitted_by, created_at and proposal fields. Lawyer or admin required, plus lead access for a matter. |
| POST /research/reviews/{review_id}/decision | action is approve or reject. Approval may include a corrected answer. Rejection requires reason (up to 2000). Approval returns knowledge id, approved status and sources. Rejection returns rejected status. A repeated decision returns 409. |
| GET /research/knowledge/reuse | question and optional case_id. Corpus only. For matter evidence use the message endpoint. |
| POST /research/knowledge/{knowledge_id}/feedback | Required query parameter helpful. Returns ok. A correction clears existing votes. |
| POST /research/knowledge/{knowledge_id}/revoke | Reviewer withdrawal. Returns ok. |
| GET /research/conversations | Current user's conversations. |
| GET /research/conversations/{conversation_id} | Returns conversation and messages with parsed sources and result. Inaccessible case context can return 404. |
| PATCH /research/conversations/{conversation_id} | title, up to 120 characters. |
| DELETE /research/conversations/{conversation_id} | Remove an owned conversation. |
| POST /research/conversations/{conversation_id}/messages | message up to 2000 characters. Scopes are verified_corpus (default), firm_documents (requires case_id) and all_permitted. Response includes question, answer and answer_id. Do not assume every response has reused. |
| POST /research/conversations/{conversation_id}/save-to-matter | case_id and message_id. Returns 201. |
| POST /research/discover | q (2–200) and optional as_of. Metadata discovery only. |
| GET /research/answers/{answer_id}/rating | Read the caller's rating. |
| PUT /research/answers/{answer_id}/rating | rating (correct, partially_correct or wrong), cited_article_accuracy (right, wrong or not_applicable), optional expected_article_ids, answerable and notes. This does not approve knowledge. |

A matter source carries id, document_id, case_id, citation, page, verified=false, sha256, original_sha256 and review_id. Its latest extraction decision must be accepted or corrected and match the current text. Recheck or missing evidence blocks reuse. A corpus source includes document_version_id, source_id, ref and provenance_sha256. Evidence changes can return 409 during approval, or 422 when a source no longer qualifies. Refresh the queue and request a new submission. Do not render a proposal as an approved answer.

## Library and original files

Library records are text documents with their own IDs. They do not share IDs with retained original files. Use include_library=true on GET /documents/search-text to receive a separate library_items list with the same limit and offset. The total counts matter hits only. Never use a library ID in a matter attachment or extraction-review request.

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

## Desktop preview boundary

DesktopPreview.command and DesktopPreview.bat require Python 3.12 with Tk and install the locked dependencies in .desktop-env. The local graphical manager creates an isolated fictional firm and starts the loopback application after unlock. Backup requires all writers stopped. Keep the encrypted recovery.lck file and its separate passphrase safe outside the backup. Restore requires both plus the encrypted bundle and a new destination. Windows restore publication is unsupported. These operations expose no HTTP endpoints. No production provisioning, OS sign-in startup or native installer is implied.
