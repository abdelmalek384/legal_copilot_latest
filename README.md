# Legal Copilot MVP (Egyptian law, Arabic-first)
Case folders with Egyptian case metadata, internal notes, legal deadlines separate from court sessions, fee tracking, team management, session tracking, hybrid law search (SQLite FTS5 + Arabic-normalized trigram similarity + exact article lookup),
and answers that must cite numbered sources. If nothing relevant is found, or the model's citations fail the check, it shows sources only.

## Quick start (local development)

Use Python **3.12**. The supported runtime has three separate database domains: a control-plane database, one database per firm under a tenant root, and a shared legal-corpus database. Keep all three paths distinct.

> **Dependency-lock implementation:** the checked-in Python 3.12 hash lock now pins Boto3/Botocore 1.43.123 and satisfies the direct requirement. The direct-pin consistency regression is committed; full Python 3.12 lock regeneration, clean installation, vulnerability audit and release checks remain unexecuted. See [release status](docs/STATUS.md).

**Mac:** run `./start_mac.command` (or double-click it in Finder).  
**Windows 10/11:** install Python 3.12 with the Python Launcher, then run `start_windows.bat`.

Both local launchers require Python 3.12, install the hash-locked dependencies, run the fictional-fixture guard, initialize the separate local databases, and bootstrap the first firm when needed. The Windows launcher accepts `COPILOT_PORT` (default `8000`) to avoid port conflicts; in Command Prompt, set it before running `start_windows.bat` (for example, `set COPILOT_PORT=8001`). Both launchers bind only to `127.0.0.1` and refuse production mode.

**Manual setup (Mac/Linux):**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements-py312.lock

mkdir -p data/tenants
export COPILOT_CONTROL_DB="$PWD/data/control_plane.sqlite3"
export COPILOT_TENANT_DB_ROOT="$PWD/data/tenants"
export COPILOT_CORPUS_DB="$PWD/data/legal_corpus.sqlite3"

python -c "from database_runtime import DatabaseRuntime; DatabaseRuntime.from_env().initialize()"
python manage.py init-tenancy --firm-name "Example Firm" --owner-name "First Owner" --owner-email owner@example.com
python -m uvicorn app:app --host 127.0.0.1 --port "${COPILOT_PORT:-8000}"
```

### Local verification and pilot rehearsal

When hosted CI is unavailable, run the same one-line Python test invocations locally with the workflow environment assignments preserved:

```bash
python tools/run_local_test_suite.py
bash scripts/local_release_check.sh
bash scripts/security_regression_check.sh
```

The release check reports missing optional local tools as **BLOCKED**. Strict deployment preflight reports incomplete or invalid production configuration as **FAIL** until the operator supplies and validates it; neither status is treated as a pass. For a witnessed encrypted backup/restore rehearsal, use [the test-firm runbook](docs/test_firm_runbook.md) and [the staging credential-gap checklist](docs/staging_preflight_credential_gaps.md). Do not run the recovery drill against live production data without an approved maintenance window and independent operator witness.

Open http://127.0.0.1:8000 on the same machine. The launchers and commands initialize local development databases; they are not production deployment or migration instructions. See [Setup and security](#setup-and-security) before using real client data.

The repository includes case-management workflows, profile-separated storage, Arabic lexical retrieval, citation checks, and fail-closed source-only behavior. These are software capabilities with automated tests; they do not establish the correctness of legal content.

## Fictional demo firm (isolated local testing)

Use this workflow only with the local development database paths shown above. It creates a separate tenant marked `is_demo=1`, with ten fictional Arabic case records, draft-only sample deadlines and fees, and one explicitly non-collectible demo invoice. It does not import client records or legal-source content.

After installing the hash-locked dependencies in the Python 3.12 environment, create the demo firm from the repository root with the guarded helper:

```bash
python scripts/create_local_demo_firm.py
```

The helper supplies the launchers' local control-plane, tenant-root, and corpus defaults when variables are not set; it preserves explicit overrides but refuses production mode, legacy `COPILOT_DB`, overlapping database paths, unsafe fixture state, and owner emails outside the reserved `.test` domain. The default owner is `demo-owner@example.test`. Use `--owner-name`, `--firm-name`, or `--owner-email another-owner@example.test` to customize it. The existing management CLI asks for the password through a hidden prompt; never pass a password on the command line. Run this helper before starting the app, then launch normally with `./start_mac.command` or `start_windows.bat`.

Start the local server with `./start_mac.command` (Mac) or the Windows launcher, then sign in using the demo-owner email and the password entered at creation. Use only fictional names and documents during the rehearsal. The demo tenant is excluded from ordinary pilot metrics. Three synthetic source-text samples are provided in [tests/fixtures/demo_firm](tests/fixtures/demo_firm): a contract, correspondence, and a simulated judgment. They are `.txt` reference files; prepare their upload-ready DOCX copies and a separate one-page text PDF with `python scripts/prepare_fictional_upload_fixtures.py`. The script writes three upload-ready DOCX files plus a one-page text PDF to the Git-ignored `runtime-data/fictional-upload-fixtures` directory, adds explicit fictional-data warnings, and refuses to overwrite existing files. Upload the DOCX files and PDF in the Documents workspace to exercise both parsers; the PDF is a text-based extraction sample, not a scanned OCR sample. A separate scanned-PDF/OCR rehearsal still requires a locally prepared scanned fixture and installed Arabic/English Tesseract language data. Each source remains fictional and must never be cited as law or a real court record.

To remove a demo tenant after the rehearsal, first remove any retained original-file objects through the approved document-deletion workflow. Then use the reported numeric `firm_id`:

```bash
python manage.py demo-firm remove --firm-id 123 --confirm-remove
```

Removal refuses ordinary firms and demo tenants that still have original-file objects. It disables the demo firm, revokes its memberships, and removes its tenant database. Replace `123` with the actual ID; never run the command against a non-demo firm. This is a local test-data lifecycle, not a production cleanup procedure.

## Lawyer answer ratings

Every assistant answer displays a trust-tier badge. Firm users can save or update a private quality assessment (overall answer verdict, cited-article accuracy, expected article IDs, answerability and optional notes) directly beneath the answer in Legal Research. Firm administrators can list current firm ratings and export the structured CSV. Ratings are provisional quality feedback, not legal-source verification, counsel approval, model-training consent, or permission to reuse firm data outside that firm. See [the rating/export contract](docs/answer_rating_export_contract.md).

## Known limits

- **No verified Egyptian law is currently available in the product.** The repository contains candidate/source metadata and fictional fixtures, not a lawyer-verified legal corpus. `tests/fixtures/legal/sample_law.jsonl` is fictional test data and must never be treated as law.
- **Legal correctness is not established.** Retrieval, citation validation, and abstention checks are software safeguards, not proof that a legal proposition is accurate, current, complete, or supported by an official Gazette source.
- **Deadline calculations use draft rules.** Coverage of court holidays and exceptions is incomplete; independently check the applicable rule, triggering event, and calendar before relying on a calculated date.
- **Email-dependent features require SMTP configuration and staging.** Account/invitation/recovery email uses `COPILOT_EMAIL_SMTP_*` and `COPILOT_EMAIL_FROM`; reminder delivery has a separate `REMINDER_SMTP_*` configuration. SMTP acceptance does not prove inbox delivery.
- **Production origin checks require a public HTTPS origin** configured as `COPILOT_PUBLIC_ORIGIN`; it must be the origin only, without a path or query.
- **MFA encryption requires a dedicated secret.** Generate `MFA_ENCRYPTION_KEY` with `python manage.py gen-mfa-key` and store it in the deployment secret manager. Losing it makes enrolled TOTP secrets unrecoverable.
- WhatsApp/SMS delivery, embedding-based semantic search, and a complete end-to-end amendment/consolidation workflow are not included.

### Mac pilot first-run checklist

1. Confirm Python 3.12 is installed; the launcher will preserve an existing virtual environment rather than replacing it.
2. Run `./start_mac.command` from Finder or Terminal and wait for the local server URL.
3. Complete the first-firm setup prompts; keep the database paths local and distinct as described above.
4. Sign in using the owner account you created. Use only fictional records during this rehearsal.
5. In a demo matter, upload a converted fictional PDF or DOCX, search a distinctive phrase, and inspect the displayed excerpt and provenance.
6. If launch fails, retain the terminal output and stop there; do not switch to production settings or real client data to troubleshoot.

This checklist is an operator aid, not evidence that launch, upload, extraction, or search has been validated on your Mac.

### Fictional-data pilot rehearsal

Before launching on macOS, run the fixture-only integrity guard from the repository root:

```bash
python scripts/fictional_demo_check.py
```

Both Mac and Windows launchers run this guard automatically before initializing the local databases. The guard checks only fixture files; it does not contact the application, inspect a database, run tests, or establish upload/search behavior. For actual upload samples, run `python scripts/prepare_fictional_upload_fixtures.py` to create three DOCX files containing the fictional contract, correspondence and simulated judgment, plus a one-page text PDF. Upload the DOCX files and `fictional_pdf_sample.pdf` in the selected demo matter, search distinctive phrases, inspect the matching excerpts and PDF page provenance, and verify that no result is presented as verified law. The generated PDF is not a scanned OCR sample; OCR requires a separate scanned file and installed Arabic/English Tesseract language data. Keep this pilot entirely fictional.

## Matter document intelligence

The **Documents** workspace is matter-scoped. Select a matter you are authorized to access, then upload PDF or DOCX files (15 MB maximum per file). The library shows actual file metadata, extraction state, saved classification, OCR flags, and original-file availability. Search and filters operate within the selected matter; the product does not claim firm-wide document search.

Use **Upload and index files** to add documents. After upload, use the document-intelligence analysis controls to search extracted Arabic/English text, inspect page/chunk provenance, review date/case-reference/amount/party/legal-reference/event candidates, compare extracted text, and inspect possible duplicates. Original-file download is offered only when the private-storage record is ready and not purged.

Important review boundaries:
- Keyword-based document classifications are suggestions until an authorized firm administrator or matter lead saves a category. Saves use version checks and create an audit history.
- Extracted entities, legal references, event mentions, dates, and duplicate signals are candidates, not verified facts or legal conclusions.
- OCR text must be checked against the original. Some scanned files may not yield searchable text.
- Original-file retention depends on the configured private storage backend. Uploading extracted text does not by itself prove that the original binary was retained.
- The document workspace preserves matter authorization; do not treat its counts or filters as firm-wide statistics.

See [the Document Intelligence workspace contract](docs/document_intelligence_workspace.md) and [the implementation/validation plan](docs/legal_research_document_intelligence.md).

Model: set LLM_URL (OpenAI-compatible /chat/completions, e.g. vLLM, Ollama, or a hosted provider), LLM_MODEL, and LLM_KEY. The app does not choose or bundle a model. LLM_URL alone is not enough to send prompts: explicitly set LLM_DATA_PROCESSING_APPROVED=1 only after reviewing the endpoint, data-processing terms, retention, and whether matter data may be sent. Case-scoped research, follow-up conversation context, and matter-file passages additionally require `LLM_FIRM_DATA_PROCESSING_APPROVED=1`; otherwise those requests return sources only. These are deployment attestations, not consent or privacy guarantees. See [LLM data-processing policy](docs/llm_data_processing_policy.md).

Container deployment template: see [the hardened Docker/Compose deployment guide](docs/container_deployment.md). It uses the checked-in Python 3.12 hash lock, a non-root read-only container, separate persistent database paths, S3/KMS configuration, and explicit database-acceptance evidence. It is a deployment template, not a completed production deployment; staging, recovery, security, and lawyer acceptance gates remain mandatory.

Reminder operations remain dry-run by default pending provider staging, external scheduling/alerting, and operator reconciliation; see [the scheduler contract](docs/reminder_scheduler_contract.md) and [the monitoring runbook](docs/reminder_outbox_monitoring_runbook.md).

## Egyptian legal corpus bootstrap

The repository currently contains source registers and candidate metadata, not a complete verified Egyptian legal corpus. `tests/fixtures/legal/sample_law.jsonl` contains fictional test material and must not be used as real law.

Validate the initial candidate catalogue (dry run):

```bash
python tools/seed_legal_candidates.py
```

To seed source and document-candidate metadata into the local SQLite registry (no legal text is downloaded and no law is marked verified):

```bash
python tools/seed_legal_candidates.py --apply
```

Before any authorized acquisition, review [the acquisition-readiness audit](docs/acquisition_readiness_audit.md) and run its read-only preflight against the candidate manifest and source permission register. For the narrow distinction between copyright in official legal documents and rights in a portal/database/collection, also read [the legal-text reuse framework](docs/legal_text_reuse_framework.md); it does not itself grant permission or override the acquisition gate. A manifest entry marked pending is not permission to download, and collection readiness is not commercial reuse permission. Any permission marked allowed must link to inspectable HTTPS rights evidence; commercial reuse needs separate evidence and a separate review date.

For a read-only snapshot of the source registers, acquisition queue, candidate counts, and cross-register inconsistencies, run `python tools/report_legal_corpus_inventory.py` (see [inventory report guide](docs/legal_corpus_artifact_inventory.md)). This counts planning metadata only; it does not count candidate entries as collected or verified legal documents.

See [the bootstrap guide](docs/legal_corpus_bootstrap.md), [candidate instrument catalogue](docs/legal_document_candidates.json), and [source permission register](docs/source_permission_register.json). Do not collect or commercially reuse a source unless the applicable permission has been established and documented.

## Reminder operations and monitoring

The deadline reminder scheduler is dry-run by default. Do not enable SMTP delivery until provider staging, authorization/concurrency tests, and operator ownership are complete. Run the read-only outbox monitor with `PYTHONPATH=. python tools/reminder_healthcheck.py`; it returns exit code 1 when operator attention is needed and 2 when it cannot safely complete. See [reminder outbox monitoring and reconciliation](docs/reminder_outbox_monitoring.md). SMTP acceptance is not proof of inbox delivery.

## Arabic handling
Normalizes diacritics, tatweel, alef/hamza forms, ya/alef maqsura, ta marbuta, and Arabic-Indic digits (so "المادة ٥" finds article 5);
light prefix/suffix stemming and stopword removal at both index and query time; exact article-number lookup; RTL UI with Arabic fonts.
Known limits: only a small curated set of Egyptian colloquial forms is expanded for selected wage, dismissal, cheque, rent, and family-support queries; this is not broad dialect understanding and needs evaluation on real lawyer-reviewed queries. Broken-plural handling and semantic embeddings are not implemented yet (a future Arabic-capable multilingual embedding model such as bge-m3 or multilingual-e5 would also require an approved vector-storage design). MIN_SCORE (default 0.3) must remain unchanged until a lawyer-reviewed article benchmark and baseline run exist; do not tune it on unlabeled seeds.

## Install on a phone or desktop

The web app includes an installable PWA shell for compatible browsers. Serve it over HTTPS, then use the browser's **Install app** or **Add to Home Screen** action. The service worker caches only a static offline notice; case data, uploaded files, account/session data, and research responses are never cached. See [PWA installation and privacy limits](docs/pwa_installation.md) and the [manual device/browser acceptance runbook](docs/device_browser_acceptance_runbook.md). For a temporary, email-restricted, fictional-data preview from a Mac without paid hosting, see [Temporary Mac preview](docs/temporary_mac_preview.md); it is not production hosting.

## Deployment

For a concise production operator guide, see [Deploy Legal Copilot](docs/DEPLOY.md). The longer [production deployment checklist](docs/production_deployment_checklist.md) and [container deployment template](docs/container_deployment.md) remain mandatory release references.

## Setup and security

For the pilot security review, use the [independent reviewer handoff](docs/security/INDEPENDENT_REVIEW_HANDOFF.md). It is a test/evidence plan, not a completed penetration test or release approval.

For a fresh installation, use the separate-database architecture described in the deployment guide.

For the first local rehearsal, follow the [fictional-data pilot acceptance checklist](docs/fictional_pilot_acceptance_checklist.md) to capture consistent manual acceptance evidence without using client data.

### Mac quick start

Install Python **3.12 exactly**, then run `./start_mac.command` from the repository folder (or double-click it in Finder). The script creates a virtual environment, verifies that both the host Python and any existing `.venv` meet the version requirement, installs dependencies, initializes separate control-plane, per-firm, and shared-legal-corpus databases, and uses the shared bilingual first-firm bootstrap helper when no active membership exists. It will not delete an existing `.venv` if its Python version is too old.

### Windows quick start

On Windows 10/11, install **Python 3.12** with the Python Launcher enabled, then double-click `start_windows.bat` from the repository folder. The launcher creates a local virtual environment, installs the requirements, initializes the separate control-plane/firm/corpus database profiles, and safely prompts for the first firm owner when needed. It binds the development server to `127.0.0.1` only; keep the terminal window open while using the app.

The launchers do not reset or delete existing data. For an existing installation, keep the three profile paths pointed at the same persistent directories used previously. This is a local development launcher, not a production deployment procedure.


### Manual local setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements-py312.lock

mkdir -p data/tenants
export COPILOT_CONTROL_DB="$PWD/data/control_plane.sqlite3"
export COPILOT_TENANT_DB_ROOT="$PWD/data/tenants"
export COPILOT_CORPUS_DB="$PWD/data/legal_corpus.sqlite3"

python -c "from database_runtime import DatabaseRuntime; DatabaseRuntime.from_env().initialize()"
python manage.py init-tenancy --firm-name "Example Firm" --owner-name "First Owner" --owner-email owner@example.com
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open the local URL printed by the launcher (default `http://127.0.0.1:8000`) on the same machine. On Mac, if port 8000 is occupied by another local checkout, stop that server or start this launcher with `COPILOT_PORT=8001 ./start_mac.command`; the launcher validates the port and remains bound to `127.0.0.1`. The three database paths must remain distinct. Do not expose the development server directly to the internet.

### Production and model-processing gates

Before any real-client deployment, follow the [production deployment checklist](docs/production_deployment_checklist.md), run `python tools/deployment_preflight.py --strict`, and review the [aggregate production release gate](docs/production_release_gate.md). The aggregate gate requires `COPILOT_RELEASE_COMMIT` to identify the exact 40-character release SHA and `COPILOT_DEVICE_ACCEPTANCE_FILE` to point to restricted manual desktop/phone evidence for both Arabic and English. Missing or mismatched evidence blocks release. These checks are necessary but not a substitute for independent security review, witnessed recovery testing, or legal validation.

A model endpoint must not receive prompts until its data-processing terms, retention, access controls, and matter-data suitability have been reviewed and `LLM_DATA_PROCESSING_APPROVED=1` is set. Case-scoped prompts, prior-question follow-up context, and matter-file passages additionally require `LLM_FIRM_DATA_PROCESSING_APPROVED=1`. These flags are deployment attestations, not client consent or a guarantee of provider compliance. See [LLM data-processing policy](docs/llm_data_processing_policy.md).

The [pilot privacy notice fact sheet](docs/pilot_privacy_notice_fact_sheet.md) is an internal fact-gathering worksheet pending deployment facts and qualified Egyptian privacy-counsel review; it is not a publishable notice. The [pilot security incident response runbook](docs/pilot_security_incident_response_runbook.md) requires named responders and a witnessed tabletop before production.

### Automated security scanning

The repository's CodeQL workflow analyzes Python and frontend JavaScript, and Bandit scans the backend/security tooling. Review code-scanning alerts and CI finding summaries; a successful scan is not proof of a vulnerability-free application. See [static security analysis and finding triage](docs/static_security_analysis.md). Independent security assessment remains a production release gate.

### Backup and restore

Use encrypted tenancy bundles so the control plane, per-firm databases, and legal corpus are captured and restored together.

```bash
python manage.py genkey
# Store the generated key in a protected secret store, not in the repository.
read -rsp "BACKUP_KEY: " BACKUP_KEY; echo
export BACKUP_KEY
python manage.py backup-tenancy /safe/backup/path --quiesced --keep 14
python manage.py verify-backup-tenancy /safe/backup/path/backup-file.enc
python manage.py restore-tenancy /safe/backup/path/backup-file.enc --target-root /new/restore/directory
unset BACKUP_KEY
```

Keep application writes paused for the full backup snapshot window. Verify a bundle before recovery, restore only to a new target directory, and complete a witnessed restore/rollback drill before production. Restore publication requires Linux `renameat2(RENAME_NOREPLACE)` support (provided by the supported Debian Bookworm production container); other platforms fail closed rather than replacing a destination created during restore. For non-interactive deployments, inject the key from the deployment's protected secret manager. Never place real keys in tickets, chat, or source control. The commands above are operator examples; replace paths and the key placeholder with values from your deployment's protected secret store.

### Account and privilege operations

The first firm owner is created with `init-tenancy` during fresh setup. Platform roles are distinct from firm roles. Use the reviewed account-lifecycle and privileged-role procedures; do not treat a firm administrator as a platform administrator, and do not use an ad-hoc SQL edit to recover an account. See the current CLI help (`python manage.py --help`) and production checklist before operator actions.

## Firm matter import

Firm administrators can import up to 500 matters from a UTF-8 CSV file (1 MB maximum) on the Cases page. Imports support Arabic/English headers, multiple matters per client, and duplicate detection. See the [matter CSV import guide](docs/matter_csv_import.md) for the column map and example. Native XLSX uploads are not currently supported; save Excel worksheets as CSV UTF-8 first.

The Cases page uses [firm-scoped server-side search and pagination](docs/case_search_pagination.md), so it does not need to load every matter into the browser. Large-firm performance still requires measurement against representative datasets.

## Loading law data

There is no general Official Gazette downloader in this repository. The PDF importer processes files that you have already acquired and have a lawful basis to store and process; public visibility alone does not establish reuse permission. Prepare matching PDF/JSON sidecar pairs, install the optional dependencies from requirements-ocr.txt, and follow the [legal PDF import and provenance runbook](docs/legal_pdf_import_runbook.md).

Run `python tools/import_laws.py source_dir output_dir` to produce `law_rows.jsonl` and `import_report.md`. The importer checks the sidecar/PDF pairing, source language (`ar`, `en`, or `ar-en`), PDF signature, an HTTPS source URL without embedded credentials, fragments, or signed/credential query parameters, retrieval date, and exact SHA-256 before extraction. It segments Arabic article headings and Arabic-Indic digits, and defaults scanned-document OCR to Arabic+English. It does not verify source authenticity, reuse rights, extraction accuracy, current legal status, or completeness.

Database staging with `python manage.py importlaws <law_rows.jsonl>` is a separate shared-corpus write operation. Do not run it until the database/storage owner approves the profile-separated target and timing; it stages rows for review and does not activate them as verified law.

Every generated row defaults to `in_force: 0` and `verified: 0`. Keep imported records unavailable to current-law retrieval until a qualified reviewer verifies both the text and legal status. A source URL, retrieval date, and file hash help trace the material but do not prove authenticity, permission, or current force.

## Arabic law text (Labour Law 14/2025)
Do not use `tools/fetch_arabic_law.py` as the source of an authoritative Law 14/2025 corpus: it relies on an unofficial republication and cannot establish Gazette identity, source rights or currentness. The current review path is the lawyer-supplied UTF-8 Gazette transcription described in [the one-sitting import runbook](docs/gazette_text_import_runbook.md). Keep any legacy downloader output quarantined as an unverified lead; do not stage it as authoritative text.


## Arabic law dataset (not bundled)

The repository does not bundle the original Gazette PDF or the complete candidate JSONL. For a lawyer-supplied UTF-8 Arabic Gazette transcription, use:

```bash
python tools/import_gazette_text.py /secure/input/gazette.txt /secure/input/gazette.json /secure/output/law14-review
```

The metadata sidecar must include the exact text SHA-256, Gazette issue/publication date, source URL/reference, supplier identity and role, capture method and permission status; an `allowed` permission claim also requires a `permission_evidence_reference`. The supplier role must identify an Egyptian lawyer or qualified Egyptian counsel. The importer segments articles and writes `law_rows.jsonl` plus `import_report.md`, including numbering-gap, duplicate-number and empty-body checks. Every row is forced to `verified=0`, `in_force=0`, and `as_of=null`. This does not authenticate the Gazette, grant reuse rights, establish current force, or activate retrieval.

Controlled database staging is a separate operation: `python manage.py importlaws /secure/output/law14-review/law_rows.jsonl`. Run it only after checking the import report and obtaining approval from the database/storage owner for the profile-separated target and timing. Staging does not mark rows verified or in force.

## Legal Research chat behavior

The Legal Research tab stores conversations per user and firm and uses earlier **user questions** to interpret short follow-ups. Prior assistant answers are not reused as legal evidence. Each answer is grounded in the currently retrieved passages, with numbered citations checked against the returned source set; if retrieval finds no sufficiently relevant source, the API returns a no-source response rather than inventing an answer. Arabic and English questions are supported by the response instructions, but answer quality depends on the language and quality of the indexed source material and configured model.

Source status labels are intentionally conservative: material not marked verified is shown as **Unverified source**, not automatically as repealed or not in force. Only verified material explicitly marked not in force receives the **Not in force** label. This is not a substitute for checking the official publication and amendment history. Uploaded material does not retrain the model; it must be ingested into the searchable corpus and reviewed under the legal-data workflow before being relied on.

## Optional scanned-PDF OCR

The case-file upload endpoint can attempt local OCR when a PDF has no extractable text. Install the optional Python packages from `requirements-ocr.txt` and install the Tesseract executable plus Arabic and English language data on the host. Set `OCR_LANG` if your installed language codes differ (default: `ara+eng`). OCR is limited to 30 pages per upload and 30 seconds per page. Before rasterization, each page is capped at 40 million pixels and 20,000 pixels per dimension by default; operators may lower these limits with `OCR_MAX_PIXELS` and `OCR_MAX_DIMENSION`. The legal-PDF importer uses `LEGAL_OCR_LANG` (default: `ara+eng`), a 30-second per-page Tesseract timeout, and hard defaults of 40 million pixels and 12,000 pixels per dimension. Operators may lower the importer limits with `LEGAL_IMPORT_MAX_OCR_PIXELS` and `LEGAL_IMPORT_MAX_OCR_DIMENSION`; attempts to raise the hard ceilings are rejected. Missing dependencies, missing language packs, timeouts, or OCR failures produce an explicit error instead of silently storing an empty document.

A successful OCR upload returns `ocr_used: true` and `text_status: "ocr_unverified"`. This indicates only that text was recognized; it does not establish authenticity, completeness, or legal status. Review OCR against the original page images before relying on it, and do not mark legal materials verified solely because OCR succeeded.

For a repeatable page-level quality measurement workflow, see [Arabic OCR evaluation](docs/arabic_ocr_evaluation.md). The evaluator is tooling only; no representative real-scan benchmark has passed yet.

## Amendment-history audit

Run `python tools/audit_legal_corpus.py --db path/to/legal.db --out-dir reports/legal-audit` to generate a read-only metadata audit. The audit flags versions marked in force and verified without an amendment-history review, amendment-history flags that lack a passing review event with an evidence URL, and version relations whose endpoints have unreviewed histories. It reports findings; it never changes review flags or legal status. A passing metadata audit is not proof that the legal instrument is authentic, consolidated, or currently in force. A qualified reviewer must compare the official source and the applicable amendment/repeal instruments.

## Version-aware research citations

Research search results include a `provenance` object for each citation. When a passage is linked to the legal-version registry, this includes the registered title and version, source URL, publication/effective/repeal dates, gazette metadata, recorded legal/review status, content hash when available, review events and their evidence URLs, and linked amendment/repeal/consolidation relations. The research UI displays the metadata that exists; absent values remain absent rather than being inferred.

Legacy passages without a `document_version_id` are explicitly returned as `legacy_unlinked`; they do not gain provenance by inference. This is a migration warning, not proof that a passage is false. Before relying on a citation for a legal opinion, reviewers should link the passage to the exact reviewed version and verify the cited official publication and applicable amendments. Registry metadata and an evidence URL alone do not establish legal correctness.


## Phase 2 amendment relationship register

Before using the discovery-level amendment graph, run `python tools/validate_amendment_relationships.py`. It checks structural integrity and reports unresolved evidence, provision-mapping, and review-status gaps without changing the register. See [the audit guide](docs/amendment_relationship_validator.md). Structural validation is not legal confirmation; only evidence-backed review by qualified Egyptian counsel can support current-law conclusions.

## Legal source review queue

Run `python tools/legal_source_review_queue.py --db path/to/legal.db --out reports/legal-source-review-queue.json` to generate a read-only reviewer queue for missing source/version provenance, legal-status and amendment-history checks, review-event evidence, and source collection/commercial-reuse permissions. See [`docs/legal_source_review_queue.md`](docs/legal_source_review_queue.md) for report fields and limitations. The queue prioritizes follow-up; it does not verify legal correctness or change review statuses.

## Evidence-backed legal review events

Administrators can append and inspect legal-source review events through `POST /legal-review/versions/{version_id}/events` and `GET /legal-review/versions/{version_id}/events`. Events require scoped review types and passing events require an HTTPS evidence URL. Recording an event never changes verification flags or legal status. See [`docs/evidence_backed_legal_review_events.md`](docs/evidence_backed_legal_review_events.md) for access controls and limitations.

## Legal source review workbench

Administrators can inspect registered legal document versions and review-event history from the **Legal Source Review** page, and append evidence-backed review events. Events never automatically change verification flags or legal status. See [`docs/legal_source_review_workbench.md`](docs/legal_source_review_workbench.md) and [`docs/evidence_backed_legal_review_events.md`](docs/evidence_backed_legal_review_events.md).

## Safe legacy law imports

The legacy bulk import endpoint forces imported passages to remain unverified and not in force until reviewed; caller-supplied flags cannot make an unlinked passage searchable as verified law. See [`docs/safe_legacy_law_imports.md`](docs/safe_legacy_law_imports.md). This does not retroactively repair existing unlinked records.
