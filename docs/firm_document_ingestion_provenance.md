# Firm-Supplied Document Ingestion and Provenance (DATA-06)

## What is recorded

Each successful matter document upload or text-document creation receives a stable database document ID and a SHA-256 digest. The document record includes the matter ID, firm ID, uploader user ID, safe display filename, content type, byte size, creation timestamp, extraction status, and OCR-used flag. Every extracted paragraph chunk is linked to the document ID.

- Binary uploads hash the original uploaded bytes. Text-only documents hash their UTF-8 text.
- A normal PDF/DOCX extraction is marked `text_extracted`; OCR-derived text is marked `ocr_unverified` and retains the `ocr_used` flag.
- Hashes support identity and integrity checks; they do not prove authorship, authenticity, legality, or correctness.
- In the supported profile-separated runtime, PDF/DOCX binary uploads are staged in the configured private object store and finalized before their firm-bound metadata is committed as `ready`. The development default is the local private object store at the sibling `objects` directory beside `COPILOT_TENANT_DB_ROOT`; `COPILOT_OBJECT_STORAGE_ROOT` can override that path, or the S3 backend can be configured for an accepted deployment. Downloads require matter authorization and re-check the stored byte size and SHA-256 digest before release. Production storage fails closed unless the database acceptance manifest and S3/KMS configuration meet the required gates.
- The older in-memory-only behavior applies when the separate-database runtime is not active; text-only document creation stores derived text and its digest, not a recoverable original binary. Do not infer original retention from a `docs` row alone: inspect the corresponding `original_file_objects` state and successful integrity-checked download path.
- The upload request's multipart `Content-Type` is ignored. After the PDF or DOCX parser accepts the bytes, the server records the canonical media type for that format in both the document and retained-original metadata. The sanitized filename extension selects the parser; the parser and resource limits must still accept the bytes. The stored media type is not a malware-scan result or a guarantee of broader file safety.
- Identical files uploaded twice intentionally create separate document records. No cross-matter or cross-firm deduplication is performed.
- Existing document rows are migrated with nullable provenance fields where historic uploader/hash/type/size cannot be reconstructed. Do not infer historic metadata.
- Matter access remains guarded by the existing case authorization check. In the profile-separated runtime, case deletion is blocked while any original-file audit records exist, preserving retention, hold, and storage lifecycle evidence. When no original-file records remain, the deletion workflow removes the matter's document rows and derived chunks; the case-deletion audit stores aggregate counts and case/event snapshots, not uploaded binary bytes.

## Limits and follow-up

This workflow does not establish an approved retention schedule, malware-scanning service, OCR confidence scoring, page-level image previews, extraction correction, or a reviewer audit trail. Those require explicit policy and separate acceptance. Local object storage is a development convenience, not a production storage approval. The S3/KMS path remains gated on deployment-specific acceptance evidence. OCR output is not authoritative evidence until checked against the original pages; a successful extraction status is not proof of legal authenticity, accuracy, or admissibility.

## Validation

Use the focused upload/extraction regressions registered in `.github/workflows/tests.yml` and the manual fictional-data pilot checklist. Source-level tests cover metadata/hash persistence, chunk linkage, duplicate-upload behavior, OCR status, storage lifecycle and cross-firm authorization; they must be executed on the supported Python 3.12 environment before recording a pass. Manual browser acceptance must additionally verify actual PDF/DOCX upload, original download integrity, and OCR output against the source image.
