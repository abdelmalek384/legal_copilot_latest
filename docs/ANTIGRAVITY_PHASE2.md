# Antigravity integration notes

Use the signed-in session and active firm cookies. Copy lc_csrf into X-CSRF-Token on mutations. Clear cached results on firm changes. Treat 403 as forbidden, 404 as unavailable, and 422 as invalid input. Never log prompts, credentials, private notes or document contents.

## Research

- GET /admin/research-config returns provider, model, endpoint, external_processing_approved, monthly_limit, monthly_used and api_key_masked. The mask is a presence boolean. No secret is returned. Usage resets on the first provider reservation of a new Cairo month.
- PUT the same path as admin with provider, model, endpoint, external_processing_approved (default false), monthly_limit (0 means unlimited), optional api_key or remove_key. Omit the key to retain it for the same provider. Changing providers clears it unless replaced. A missing encryption key prevents saving a credential (503). Offline requires an empty endpoint and no consent.
- Claude accepts https://api.anthropic.com/v1/messages and Gemini accepts https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent. Local accepts HTTP on 127.0.0.1 ports 11434 and 1234 at /v1/chat/completions. POST /admin/research-config/test sends synthetic text. Expect 409 for unavailable configuration and 502 for provider failure.
- POST /research/conversations then POST /research/conversations/{id}/messages with message and optional scope, case_id and as_of. Only context-free verified_corpus queries without an explicit date attempt reuse. A hit includes reused=true, knowledge_id, answer, sources, approved_by and provider_independent=true. Handle abstentions and sources-only responses separately.
- Explicit review uses POST /research/knowledge with question, answer, optional case_id and sources (1–50 objects with id). A lawyer or admin needs lead access for a case. Only verified versioned corpus hits qualify. A 201 response includes id, status and sources. Resubmitting the same normalized question in that scope replaces the answer and clears votes. Never post automatically. Approval does not confer legal verification.
- GET /research/knowledge/reuse with question and optional case_id returns reused=false on a miss. POST /research/knowledge/{id}/feedback?helpful=true or false replaces the caller's vote. POST /research/knowledge/{id}/revoke withdraws approval. There is no pending review queue. Migration 0032 invalidates older approvals without evidence hashes.

## Documents

GET /documents/search supports q, case_id, file_type, extraction_status and classification. GET /documents/search-text accepts q and client_id. Both support limit up to 100 and offset. Under /cases/{cid}/docs/{document_id}, GET /classification before a lead PUT /classification with expected_version, optional note and category (unclassified, court_judgment, contract, pleading, correspondence or evidence_or_receipt). GET /original/preview opens PDF or escaped DOCX text in a separate authenticated tab. Framing is denied. Do not cache the response.

## Scheduling

GET /api/schedule takes start and end dates, repeated client_ids, case_ids and activity_types, offset and limit (maximum 500). GET /api/schedule/export.csv uses the dates and repeated filters and currently exports only the first 500 rows. Private notes are excluded from the column list.

GET and PUT /api/schedule/preferences use preferred_view (calendar, cards or list), density (comfortable or compact), font_size (12–24) and sidebar_expanded (boolean, default true). Send all four on each save to avoid resetting omitted values. GET and PUT /reminder-preferences use eight booleans defaulting to true. Send email_enabled, deadline_7_days, deadline_3_days, deadline_1_day, deadline_day_of, deadline_overdue, session_day_of and task_reminders.

## Onboarding

Authenticated admins use GET /setup/health and GET /setup/first-run. The latter starts timing and returns firm_id, is_demo, checklist, completed, total, firm_profile, first_case_id, health and timing fields. GET /users lists users. GET and POST /invitations list and create invitations. POST /invitations/{invitation_id}/revoke withdraws one. These routes assume an initialized installation and existing identity.
