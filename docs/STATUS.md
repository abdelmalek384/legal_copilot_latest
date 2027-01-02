**Additional CI triage — 2026-12-24.** On prior PR head `e63add080ab151b89c46e61e3b249d7637fac9ee`, run `51284979708`: focused job `158421589599` passed the first three modules (48, 35, 13) but candidate retrieval failed only because the synthetic conflicting-source row was blocked by the schema's write-time integrity trigger; this fixture is corrected in commit `d2b80d69200aa69bcbbe752eb6fb6af549b55380`, with exact-head CI pending. Aggregate job `158421588855` failed responsive workspace layout step 14. Dependency audit job `158421587840` found `pypdf==7.1.0`, `CVE-2026-150312`, fixed in `7.2.0` (audit exit 1). Non-database job `158421587581` failed deployment-preflight test because its fixture omitted `COPILOT_IDENTITY_RATE_LIMIT_KEY` (required non-placeholder secret >=32 bytes). Browser job `158421588032` failed: 21 tests, 5 failures, 10 errors. CodeQL run `51284979675` passed. Corrected head's workflows are running under runs `51548973989`, `51548973863`, `51548974042`, `51548973890`, and `51548973880`; no outcome yet. Local `git ls-remote` exit 128 due DNS failure. No local tests.

---

**2026-12-24 follow-up:** The first hosted run for the new regression, run `51548783886`, focused job `159315386794`, passed the first three modules (48 + 35 + 13) but candidate retrieval errored in `test_latest_mismatched_source_revision_supersedes_older_packet`: SQLite's source/version integrity trigger rejected the intentionally conflicting fixture (`IntegrityError: source-match evidence does not match exact source/version`). The regression setup is now corrected to drop only the write-time evidence-table triggers in its isolated in-memory synthetic database, simulating an imported legacy corpus; no production schema or runtime trigger is changed. Test correction commit: `d2b80d69200aa69bcbbe752eb6fb6af549b55380`. Adapter change commit: `0b7d4ebf3a583a17f91933296a7b6bf31a651215`. **Corrected regression has not yet been executed.** Current branch head after this test correction is expected to be verified from GitHub before reporting. The previous run's responsive workspace layout step 14 also failed; CodeQL passed, while dependency audit, non-database and browser workflows failed/cancelled. Do not treat those as resolved.

---

**Live checkpoint — 2026-12-24.** PR #2068 head before this documentation series contains application/test commits `0b7d4ebf3a583a17f91933296a7b6bf31a651215` (adapter) and `c8e8d65a48f2ad5c8495822d4bb6cd4c98ea7f90` (synthetic regression). New regression: latest evidence revision for a version claims a different source ID; the adapter must select that latest version-wide row and fail closed rather than fall back to an older source-matching packet. **No tests executed for these commits yet.** Prior exact-head run `51284979708`, focused job `158421589599`, had all four focused test steps succeed; aggregate job `158421588855` failed at responsive workspace layout step 14. Dependency audit `51284979733` failed; CodeQL `51284979675` passed; non-database `51284979935` and browser `51284979868` failed. Main SHA `d94222bd7e2bb3de8d0d030ba47554926771b628`; PR compare: 130 ahead / 12 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Local `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` failed exit 128: DNS resolution for github.com unavailable. PR remains draft/unmerged; production and `verified_corpus` gates unchanged; pilot NOT READY.

---

## Manual engineering checkpoint — upload media-type trust and bootstrap readiness — 2026-12-01

- The matter upload route no longer stores the uploader-controlled multipart `Content-Type`. Once the selected PDF/DOCX parser accepts the bytes, the application records the canonical media type for that parsed format in both `docs` and `original_file_objects`. This keeps the Documents workspace format filters and retained-original metadata from being spoofed by a mismatched request header (`c8b49fe`).
- Extended the generated-PDF application integration regression to deliberately upload the valid PDF with a misleading `text/html` multipart type and assert that both document metadata and retained-original metadata store `application/pdf`. The same regression checks searchable extracted text, page-one provenance, and byte-identical original download (`86fd9df`). The modified integration-test module is already registered in the main Tests workflow.
- Updated firm-document provenance documentation: multipart MIME is ignored, parser-selected canonical type is recorded, and the stored media type is explicitly not described as malware-scan evidence (`b982b21`).
- The Mac launcher now validates `COPILOT_PORT` with explicit decimal parsing and the same 1–65535 bounds as Windows; this avoids Bash interpreting a valid leading-zero port such as `08000` as octal (`4d50321`). Added a launcher-contract regression for the decimal validation (`d7513ff`).
- Corrected the numbered fictional fixture quick-start so demo tenant creation happens before the platform launcher, with sign-in and matter creation only after the server starts (`11c2a2d`).
- Combined with the launcher/bootstrap work immediately below, this checkpoint also includes early Mac refusal of legacy shared-database mode, normalized Mac production-mode rejection, and first-run verification that an existing admin's catalog is provisioned and its tenant DB can actually be opened before bootstrap skips setup. An unhealthy existing tenant now stops with read-only preflight guidance instead of prompting for another firm.
- Direct-main commits for the launcher/bootstrap changes: Mac legacy DB guard `3a6c473`; normalized production-mode guard `f0ada44`; launcher regressions `17f472d`, `e834445`; tenant-aware bootstrap `a2ba59c`; regression coverage `867b852`, `5884a45`, `3764aff`; preflight guidance `f0f125b`; runbook update `8f17361`.
- GitHub source read-back confirmed the canonical MIME assignment, intentionally mismatched integration fixture, both metadata assertions, documentation, tenant-aware bootstrap logic, and launcher-module coverage. **No repository tests, GitHub Actions, database initialization, Mac/Windows startup, or browser session were executed.**
- Estimated fictional-pilot engineering progress: **62%** (61% at the preceding checkpoint; +1 percentage point). This is implementation progress only; actual browser upload/download and end-to-end tenant isolation remain acceptance work.

## Manual engineering checkpoint — launcher refusal and tenant-aware first-run bootstrap — 2026-12-01

- Mac local startup now rejects legacy `COPILOT_DB` before creating/activating a virtual environment or installing dependencies, matching the Windows launcher's fail-fast behavior (`3a6c473`). The Mac production-mode guard now lowercases and trims the configured value before matching `prod`/`production`, avoiding a case/whitespace bypass of the local-only launcher (`f0ada44`).
- Expanded `tests/test_windows_launcher_contract.py` with source-contract checks for the early Mac legacy-database refusal and normalized production-mode refusal (`17f472d`, `e834445`).
- Hardened `tools/bootstrap_first_firm.py`: it no longer treats an active admin membership alone as sufficient to skip first-run setup. It now examines the catalog status and database filename, resolves the admin's firm context, and attempts to open the provisioned tenant database. If no active admin exists, first-owner setup can proceed. If an active admin exists but the tenant catalog/database is unhealthy, bootstrap stops with a repair instruction rather than prompting for a second firm. Thread-local connections are closed on all normal/health-check paths (`a2ba59c`).
- Added launcher-contract regressions for a healthy provisioned admin tenant, failed catalog state, a provisioned-but-unopenable tenant file, the genuine no-owner case, and ensuring the unhealthy-existing-admin path does not prompt or invoke the CLI (`867b852`, mock correction `5884a45`, unreadable-tenant coverage `3764aff`). The launcher test module is already registered in the main Tests workflow.
- The failure message now names the read-only `scripts/tenant_database_preflight.py` and its two required path arguments; the test-firm runbook explains not to create a duplicate firm or delete tenant files when this gate refuses startup (`f0f125b`, `8f17361`).
- GitHub source read-back confirmed the launcher guards, bootstrap SQL/connection checks, added test methods, and workflow registration. **No repository tests, GitHub Actions, database initialization, local Mac/Windows launch, or browser sessions were executed in this checkpoint.** These changes are authored and source-reviewed, not runtime acceptance.
- Estimated fictional-pilot engineering progress: **61%** (60% at the preceding checkpoint; +1 percentage point). This remains an implementation estimate. First-launch/login, actual PDF/DOCX browser upload/search/download, OCR quality, and two-firm isolation still require execution and recorded acceptance.

## Manual engineering checkpoint — upload-ready fictional PDF and original-file provenance — 2026-12-01

- Extended `scripts/prepare_fictional_upload_fixtures.py` to create a fourth, upload-ready artifact: a deterministic one-page text PDF alongside the three DOCX files. The writer uses only the Python standard library, emits ASCII text with explicit fictional/no-legal-force/not-legal-advice warnings, writes exclusive/no-overwrite output, and removes its own partial file if a write fails. No additional runtime dependency is needed.
- Expanded `tests/test_fictional_upload_fixture_builder.py` to verify strict PDF parsing, one-page structure, extraction of every required fictional disclaimer line, output naming, and refusal to overwrite an operator-owned PDF.
- Added `test_generated_fictional_pdf_upload_is_searchable_and_original_is_integrity_checked` to `tests/test_app_separate_database_runtime.py`. It sends the generated PDF through the authenticated matter upload route, checks normal text extraction (not OCR), matter-scoped retrieval and page-1 provenance, then downloads the retained original and compares exact bytes. The test module is already registered in the main workflow; the builder test is also registered.
- Updated README, fixture guide, runbook and pilot checklist so the operator can exercise three DOCX documents and the generated text PDF. The docs explicitly distinguish this parser exercise from scanned-PDF OCR acceptance, which still requires a separate scan and local Arabic/English Tesseract data.
- Corrected `docs/firm_document_ingestion_provenance.md` to describe the actual profile-separated private original-file lifecycle (stage/finalize, firm-bound metadata, integrity-checked downloads), explain that request MIME metadata is not proof of file format, and state that case deletion is blocked while original-file audit records remain. Local filesystem storage remains development-only; production S3/KMS stays blocked pending its independent acceptance evidence.
- Direct-main commits: PDF generator `5d1123a`; partial-write cleanup `ab2ec36`; generator description `4ea34b7`; PDF unit coverage `07e73dd`, DOCX-only assertion correction `eac37a9`, PDF no-overwrite coverage `d5fd7b4`; upload/search/download integration `a72d767`, page-field correction `7a99c05`; README/checklist/fixture guide/runbook `8acdcea`, `2e344ac`, `f7e084a`, `bd2afa8`, `5290c44`, `a5bf4d0`, `a22adb4`; provenance correction `6e94e0a` and matter-deletion clarification `059fa1e`.
- Workflow source read-back confirms both modified test modules are already registered, along with the fixture guard and local-demo helper tests. A separate isolated smoke check of the PDF writer logic was run with local pypdf 5.9.0 in strict mode: the generated artifact parsed as one page and all ten content/disclaimer lines extracted. This is not execution of the committed script under the locked Python 3.12 environment and does not validate the application upload route. No repository test modules, GitHub Actions, database initialization, or browser sessions were executed in this checkpoint.
- Estimated fictional-pilot engineering progress: **60%** (59% at the preceding checkpoint; +1 percentage point). This is implementation progress only. Local Mac/Windows startup, real browser upload/search/download, OCR quality, and two-firm isolation still need execution and recorded acceptance.

## Manual engineering checkpoint — first-run admin detection — 2026-12-01

- Corrected `tools/bootstrap_first_firm.py`: the launcher previously considered any active membership sufficient to skip first-owner setup. It now requires an active user, active membership, active firm, and `firm_role='admin'`, matching the role assigned by `DatabaseRuntime.create_initial_firm_owner()`. An active lawyer/junior membership can no longer suppress creation of the first firm administrator.
- Added a regression assertion to `tests/test_windows_launcher_contract.py` for all four SQL predicates. That module was already registered in the main Tests workflow.
- Direct-main commits: implementation `e013c60`; regression `4b36ede`.
- Corrected the README to state that both local launchers execute the fixture guard (`77c01c8`).
- GitHub source read-back only. No tests or Actions were executed; runtime first-run behavior remains unverified.
- Estimated fictional-pilot engineering progress: **59%** (58% at the preceding checkpoint; +1 percentage point). This closes a startup-logic defect but does not prove Mac/Windows first-run acceptance.

## Manual engineering checkpoint — one-command local fictional demo setup — 2026-12-01

- Added `scripts/create_local_demo_firm.py` so a local pilot operator can create a clearly marked demo tenant without manually re-exporting the three database paths. Missing values default to the same `data/control_plane.sqlite3`, `data/tenants`, and `data/legal_corpus.sqlite3` locations used by both platform launchers; explicit local overrides are preserved.
- The helper is fail-closed outside `COPILOT_ENV=development`, refuses legacy `COPILOT_DB`, rejects overlapping or nested database-profile paths, resolves relative path overrides from the repository root before handing them to the CLI, runs the five-file fictional-fixture guard before invoking the management CLI, and requires a syntactically valid reserved `.test` owner email. Password entry remains inside the existing hidden interactive prompt; no password argument was added.
- Added `tests/test_create_local_demo_firm.py` coverage for path defaults and relative-path normalization, legacy/production refusal, path separation, malformed owner emails, shell-free command construction, fixture-guard ordering, and refusal to invoke the management CLI after invalid input or fixture failure. Registered the test in `.github/workflows/tests.yml`.
- Added explicit symlinked-file and symlinked-directory refusal regressions to the existing fictional fixture guard test module. These tests are already covered by its registered workflow step; they skip only when the host OS cannot create the relevant symlink type.
- Updated the README, test-firm runbook, fictional pilot acceptance checklist, fixture README, and demo lifecycle guide so operators have one consistent local demo command and the upload rehearsal consistently uses the generated DOCX fixtures rather than the obsolete Markdown workaround. The two-firm runbook and checklist now include the exact repeatable Firm B creation command with a distinct `.test` identity. The locked dependencies must be installed before running the helper, which runs before server launch.
- Direct-main commits: helper `a3ad4c1`; profile validation `4dfe62c`; email-pattern correction `a9f43c9`; regression tests `d1cf8ab`, `c04fac0`, path-error assertion correction `7790d0a`, and relative-path coverage `4721070`; path normalization `10ef8cf`; orchestration regressions `c0f0dff`; workflow `b6e1554`; runbook `4b62a14`; README `2edaccd` and DOCX-flow correction `2de532b`; checklist `1bfdd24`; fixture README `2e8bd3d`; demo lifecycle guide `6bdc953`; fixture symlink regressions `c204292`; two-firm checklist `8a46c12`, runbook `f8a7ac8`, and duplicate-Firm-A correction `13fa357`.
- GitHub source read-back is the verification performed here. **No tests, GitHub Actions, database initialization, browser session, or local runtime were executed.** Do not interpret the authored tests or source checks as a pass.
- Estimated fictional-pilot engineering progress: **58%** (57% at the preceding checkpoint; +1 percentage point). This is an implementation estimate only; Mac first-run, login, actual PDF/DOCX extraction, OCR quality, and two-firm isolation still require local acceptance.

## Manual engineering checkpoint — complete fictional fixture guard — 2026-12-01

- Extended the launch-time fictional fixture guard beyond the two generic rehearsal files to also validate all three source documents used by the upload-ready DOCX generator: fictional contract, correspondence and simulated judgment.
- Each upload source has document-specific disclaimer checks; the guard rejects missing files, final-component symlinks and symlinked fixture directories. It runs before local database initialization in both launchers, so missing or unsafe upload samples are detected during first-run preparation rather than later at the upload step.
- Matched the fictional contract guard to the exact disclaimer wording in the checked-in source (the source says it is not legal advice or evidence of Egyptian law; it does not contain the literal phrase "not evidence"). This avoids a false rejection during normal launcher startup.
- Refactored the checker into `validate_fixtures(root)` plus a small CLI entry point so the guard can be covered without touching a user's database.
- Added three focused regressions: all five source fixtures validate, a missing upload sample is rejected, and a simulated judgment missing its non-authority disclaimer is rejected. Registered the test in the main workflow.
- Direct-main commits: `ec2e231` (guard implementation), `085029e` (regression coverage), `e2c32f0` (workflow registration), `51592fd` (exact disclaimer wording correction).
- GitHub read-back confirmed all source names and document-specific disclaimer checks, symlink rejection, regression cases, workflow registration and corrected contract phrase. No tests or Actions were executed.
- Estimated fictional-pilot engineering progress: **57%** (56% at the preceding checkpoint; +1 percentage point). This is implementation progress only and does not claim first-run or upload acceptance on the target Mac.

## Manual engineering checkpoint — complete fictional fixture guard — 2026-12-01

- Extended the launch-time fictional fixture guard beyond the two generic rehearsal files to also validate all three source documents used by the upload-ready DOCX generator: fictional contract, correspondence and simulated judgment.
- Each upload source now has document-specific required disclaimers checked; the guard rejects missing files, final-component symlinks and symlinked fixture directories. It runs before local database initialization in both launchers, so missing/unsafe upload samples are detected during first-run preparation rather than later at the upload step.
- Refactored the checker into `validate_fixtures(root)` plus a small CLI entry point so the guard can be covered without touching a user's database.
- Added three focused regressions: all five source fixtures validate, a missing upload sample is rejected, and a simulated judgment missing its non-authority disclaimer is rejected. Registered the test in the main workflow.
- Direct-main commits: `ec2e231` (guard implementation), `085029e` (regression coverage), `e2c32f0` (workflow registration).
- GitHub read-back confirms all source names and document-specific disclaimer checks, symlink rejection, regression cases and workflow registration. No tests or Actions were executed.
- Estimated fictional-pilot engineering progress: **57%** (56% at the preceding checkpoint; +1 percentage point). This is implementation progress only and does not claim first-run or upload acceptance on the target Mac.

## Manual engineering checkpoint — local upload fixtures and test-job ordering — 2026-12-01

- Added `scripts/prepare_fictional_upload_fixtures.py`: it validates the three checked-in synthetic source documents, creates upload-ready DOCX copies with prominent fictional/no-legal-force/not-legal-advice warnings, writes under the Git-ignored `runtime-data/fictional-upload-fixtures` directory by default, and refuses to overwrite existing outputs.
- Added `tests/test_fictional_upload_fixture_builder.py` for output structure, disclaimer preservation and no-overwrite behavior; registered it as a focused step in `.github/workflows/tests.yml`.
- Updated README and the fictional pilot checklist with the one-command path to create DOCX files that can actually be uploaded. This removes the prior friction where the checked-in demo samples were plain-text references that the Documents page could not accept.
- Fixed a workflow-ordering defect: the main GitHub test job previously installed the Python 3.12 hash-locked dependencies only after many test commands. The install now runs immediately after Python setup, before the job's first test; the later duplicate installation was removed. This is a source review correction; the workflow was not executed.
- Direct-main commits: `1266de8` (fixture generator), `cd51bde` (builder regressions), `e5dcb0a` (README), `93fbe24` (pilot checklist), `689faa3` (dependency step ordering and test registration).
- GitHub read-back confirmed script/test registration, README/checklist instructions, and dependency installation before the main job's first test. No tests or Actions were run.
- Estimated fictional-pilot engineering progress: **56%** (54% at the previous checkpoint; +2 percentage points). This measures implementation progress only; it does not claim generated files have been created on the user's Mac or that local upload/browser acceptance has passed.

## Manual engineering checkpoint — document-upload feedback — 2026-12-01

- Improved the document upload queue so each successful file reports its indexed chunk count and flags OCR-derived text as unverified, partial indexing when OCR was unavailable, and original-file non-retention.
- Corrected HTTP 503 messaging: OCR-capacity exhaustion, original-file-storage unavailability, and generic upload-service failures now receive distinct explanations instead of every 503 being mislabeled as a storage outage.
- Added a focused frontend UX contract regression for these success/error states.
- Direct-main commits: `0c13e87` (upload feedback), `5a38169` (UX contract), `928b1a9` (retain warnings in per-file accessible status queue).
- GitHub read-back confirms bilingual statuses, per-file outcome handling, distinct 503 branches and regression assertions. No tests or GitHub Actions were run.
- Estimated fictional-pilot engineering progress: **54%** (53% at the previous checkpoint; +1 percentage point). Source/UI implementation only; runtime upload acceptance remains outstanding.

## Manual engineering checkpoint — OCR resource lifecycle — 2026-12-01

- Fixed a concrete repeated-upload resource leak in the scanned-PDF OCR path: the PyMuPDF document is now closed in a `finally` path after successful OCR, page-limit/raster-limit rejection, or OCR failure; Pillow image objects are closed immediately after Tesseract returns or raises. The OCR semaphore release remains in its own `finally` block.
- Updated `tests/test_pdf_ocr_fallback.py` fixtures to track PDF document and image closure on the success path and PDF document closure on the OCR page-limit rejection path. These are authored regressions, **not executed**.
- Direct-main commits: `0911b8e` (resource cleanup), `6bf88c3` (PDF document cleanup regression), `1dd3d93` (rejection-path cleanup assertion), `bd9f004` (Pillow image cleanup regression).
- GitHub read-back confirms cleanup paths and regression assertions are present. No tests or GitHub Actions were run.
- Estimated fictional-pilot engineering progress: **53%** (52% at the previous checkpoint; +1 percentage point). This is a source implementation estimate, not runtime/OCR accuracy acceptance. Scanned-PDF processing still requires actual local Tesseract/language-pack acceptance.

## Manual engineering checkpoint — 2026-12-01

- Applied the supplied CSV/route-audit/validator patch directly to `main`.
- CSV export hardening: invoice CSV and firm export helpers now share one formula-prefix guard covering leading Unicode whitespace, BOM, tab, CR/LF and spreadsheet formula starters. Added invoice-helper regressions for actual tab, CR/LF and BOM characters; existing answer-rating coverage exercises the shared export helper.
- Route inventory: explicitly allowlisted the four fixed public static assets (app icon, design-token CSS, Arabic font and font licence) by exact handler, documented them in the tenant-isolation inventory, and added them to public-route coverage. Mapped `GET /clients/search` to the existing client-search tests; manual source readback confirms coverage for membership scope, blank/oversized queries, phone/email and Arabic normalization.
- Test-harness fixes: imported FastAPI `TestClient` in the invoice payment route tests; corrected the amendment-validator regression to use the test module's `os.open`.
- Validator CLI: place the repository root on `sys.path` before importing `tools.*`, and allow `main(argv)` so callers can pass arguments directly.
- Direct-main implementation commits: `5c478fe`, `3bd4fa4`, `645ae58`, `2942630`, `29693ee`, `0048479`, `ce33149`, `79bdf47`, `dc83d23`, `fbdb8ee`.
- GitHub readback confirmed all modified files and the corrected control-character fixtures. **No tests or GitHub Actions were run**; this checkpoint records source and test-harness changes only, not a test pass or release approval.
- Current estimated fictional-pilot engineering progress: **52%** (up from 50% at the preceding checkpoint; +2 percentage points). Runtime upload/browser/two-firm acceptance remains outstanding; legal-source and production release gates remain separate.

## Arabic long-clause negation retrieval guard — 2026-11-28

- Extended the bounded negator-to-target window from 8 to 12 intervening tokens for formal Arabic queries. Clause/discourse boundary segmentation remains in place, and original query tokens are retained.
- Added regressions for longer formal clauses (including `لا يجوز قانونا لصاحب العمل منع العامل من الحصول على الإجازة السنوية` and `ليس من المقبول بأي حال حرمان الموظف من الإجازة السنوية`) to ensure positive retrieval aliases are not appended.
- Direct-main commits: implementation `e2d7910`; tests `1e03266`.
- Replicated PR #2047 directly on main, read back both files, then closed it unmerged to avoid a pending PR.
- Static GitHub read-back only; tests not executed. This is retrieval-hint scope hardening, not an increase in retrieval-quality or pilot-readiness percentages.

## MFA recovery-hash parser strictness — 2026-11-28

- Hardened the standalone recovery-code verifier to reject invalid URL-safe Base64 characters and non-canonical encodings in stored scrypt salt/hash fields. Previously the permissive URL-safe decoder could ignore invalid characters, allowing malformed stored hash strings to be accepted as equivalent to valid encodings.
- Added focused regressions for invalid characters and padding.
- Direct-main commits: implementation `88e0d6f`; regression `7edaa11`.
- GitHub read-back only; tests were not executed. MFA remains standalone primitives and is not represented as integrated/active app MFA.

## Existing original-file recovery and reconciliation integrity improvements — 2026-11-28

Two previously drafted AI-2 security fixes were reviewed and implemented directly on `main` (draft PRs #2045 and #2046 closed after replication; no pending PRs left from them):

1. Staged original-file recovery now re-verifies the finalized object digest and byte size after finalization, before committing metadata as `ready`. Failed verification raises and rolls back the state transition. Regression injects corruption immediately after finalization.
   - Source commit: `d38d29f`
   - Regression commit: `3fec231`

2. Read-only local original-file reconciliation now pins expected device/inode from inventory, verifies the opened descriptor identity, and checks the no-follow directory entry identity after hashing. Race regressions swap the file name before open and after open/hash start and expect an `unreadable_object` finding.
   - Source commit: `dc59e1d`
   - Regression commit: `db03704`

Source and regression files were read back from GitHub after committing. Exact repository tests remain unexecuted; GitHub Actions unavailable. These changes are focused integrity improvements, not proof of full race freedom or pilot readiness.

## Trusted-proxy identity fallback hardening — 2026-11-28

- Addressed a rate-limit identity edge case: if a trusted proxy sends a forwarded chain containing only configured trusted hops, the application previously selected the leftmost forwarded value despite never finding an untrusted client hop.
- The resolver now falls back to the direct peer in that all-trusted-chain case; normal chains with an untrusted client still select the rightmost untrusted address.
- Added a regression test for a fully trusted forwarded chain.
- Direct-main commits: implementation `cebe30f`; regression `da0058c`.
- GitHub read-back verification only; tests not executed. This is security/rate-limit hardening, not a legal-readiness percentage increase.

## Claim-support numeric parsing — Arabic numeric separators — 2026-11-28

- Fixed an actual false-negative risk: Arabic thousands separator `٬` and decimal separator `٫` were not normalized by the claim-support numeric parser, so formatted Arabic numerals could be split/misread instead of compared accurately.
- The parser now maps Arabic thousands separator to comma grouping and Arabic decimal separator to decimal point before extracting values.
- Added regressions for rejecting `١٬٠٠٠` when cited evidence only says one year, matching Arabic grouped thousands against `1000`, and matching `١٫٥` against `1.5`.
- Direct-main commits: implementation `c1730f2`; regression `37c26f4`.
- GitHub file read-back confirms the implementation and tests are present. Tests were not executed; no CI. This improves numeric contradiction screening but does not increase legal readiness or constitute legal review.

## AI-1 Arabic retrieval lexicon alias-list strictness — 2026-11-28

- Tightened schema validation to reject empty alias lists (which silently contribute no retrieval hints) and repeated alias strings (redundant expansion).
- Added synthetic malformed lexicon regression cases for both conditions. Current checked-in lexicon manually inspected: 144 phrase entries and 38 token entries; zero empty lists or duplicate alias strings found.
- Direct-main commits: validator `92f4020`, regression `abe42b0`.
- GitHub read-back only; tests are authored but not executed. This is input-shape validation, not legal-content validation or retrieval-quality improvement. No readiness percentage increase assigned.

## AI-1 Arabic lexicon schema version type guard — 2026-11-28

- Tightened `tools/arabic_legal_matching.py` schema check to require an actual integer version `1`; JSON boolean `true` and floating-point `1.0` are now rejected rather than accepted by Python's equality semantics.
- Added synthetic malformed-version regression cases for `true` and `1.0` to `tests/test_arabic_matching.py`.
- Direct-main commits: implementation `6be3389`, test `a12100d`.
- GitHub read-back only; no local tests or Actions run. This is schema validation hardening only and does not improve legal accuracy or readiness. No percentage change assigned.

## AI-1 Arabic retrieval lexicon schema fail-closed fix — 2026-11-28

- Reviewed and squash-merged PR #2043 as `06e70ee25272083b96db4e0e0e124a6a41c11e58`.
- The lexicon loader now rejects missing/unsupported schema version and absent required alias sections instead of silently treating them as empty. The existing current lexicon declares version 1 and both sections.
- Synthetic regressions cover absent each section, absent version, and unsupported version. No retrieval quality or legal content change is claimed.
- Merge verified via GitHub merge response. Python tests were not executed (GitHub Actions unavailable; local environment untouched by this work). No readiness percentage increase; pilot remains NOT READY pending runtime, full regression, browser/two-firm acceptance, and lawyer review.

## AI-2 Mac local-launcher port override — 2026-11-27

- Added a validated `COPILOT_PORT` override to `start_mac.command` (default 8000, allowed range 1–65535), while preserving the loopback-only bind at `127.0.0.1`. This lets the test checkout run on a second port if another checkout is already listening.
- Added `tests/test_mac_launcher_port_contract.py` to check the default, validation, URL printout, and loopback binding. Registered this platform-specific test in `.github/known_unrun_tests.txt` so CI test-file coverage bookkeeping does not flag it as an untracked test; manual Mac runtime validation remains required.
- Documented `COPILOT_PORT=8001 ./start_mac.command` in README.
- Direct-main commits: `641240c` (launcher), `f719e2b` (test), `d741f20` (README), `509a162` (test registration).
- GitHub read-back only; no Python test, shell execution, Uvicorn startup, or browser acceptance was performed here. No readiness percentage increase is assigned. Local app and pilot remain not ready until runtime and workflow acceptance are complete.


- Fixture maintenance after URL hardening: synthetic packets used by the non-string-use, unknown/duplicate-use, and boolean-flag tests now carry a valid neutral HTTPS rights-evidence locator. This preserves the intended test boundary rather than having those cases fail earlier on missing URL metadata. Tests remain unexecuted.

## AI-1 rights-evidence locator safety — 2026-11-26

- The source-match adapter now rejects rights-evidence URLs that are not stable HTTPS locators or that contain credentials, fragments, malformed ports, control/whitespace characters, or known signed/session/token query parameters. The migration's simple `https://` prefix CHECK is not treated as sufficient protection at the read boundary.
- Added malformed-locator cases to the synthetic packet regression matrix. This is URL-shape validation only: a safe URL does not establish that its contents are authentic, current, legally sufficient, or permission-granting. Tests remain **not executed**.

## AI-1 evidence-row identity validation — 2026-11-26

- The source-match adapter now validates the evidence row's primary key as a positive integer (explicitly rejecting booleans and string coercion) before using it to query approved-use scope rows. This keeps malformed legacy/alternate-adapter row identities from reaching the second database lookup.
- Added synthetic regressions for zero, boolean, and string evidence IDs. The repository test module remains **not executed**; this is source review and manual GitHub read-back only.

- Added explicit orphan/mismatched independent-source registry join cases to the malformed-packet regression matrix, including absent and wrong join identities. These are source-authored regressions only; they have not been executed.

- Regression-fixture alignment follow-up: all synthetic evidence packets that proceed to approved-use or boolean-flag checks now explicitly model the independent-source registry join result. This prevents the new orphan-source guard from causing unrelated tests to pass for the wrong reason. Tests remain unexecuted.

## AI-1 independent-copy registry binding — 2026-11-26

- Tightened the exact-version evidence query to require the independent-copy source identity to resolve to an actual `legal_sources` registry row. A syntactically valid but orphaned independent-source ID now yields no evidence packet rather than relying only on a foreign-key declaration that may not have been enforced by a legacy/imported database.
- Aligned the source-ID guard to the shared compiled identifier pattern and repaired the hash-mismatch regression fixture so it supplies the newly required independent-copy identity, digest, and revision. The test now reaches the intended primary-hash mismatch condition.
- Manual GitHub read-back only; tests and GitHub Actions remain **not run**. This proves registry-row presence only, not independent-source authenticity or independence.

## AI-1 exact-version provenance packet integrity — 2026-11-26

- Strengthened the source-match evidence read adapter beyond version/hash equality: it now requires canonical ISO calendar dates, 64-character hexadecimal SHA-256 values for both the primary capture and independent copy, a valid bounded independent-source identifier distinct from the primary source, and a positive integer evidence revision (excluding booleans).
- Added synthetic regressions for malformed digests, impossible/non-canonical dates, invalid or self-referential independent-source IDs, and invalid revision values. Tests are authored but **not executed**.
- This validates packet shape only; it does not authenticate either source, establish that the independent copy is truly independent, grant rights, or certify legal accuracy. No source records or permission states changed.

## AI-1 exact-version evidence adapter identifier boundary — 2026-11-26

- Applied the same bounded ASCII source-ID grammar at the source-match evidence read boundary, before any database query. This prevents malformed identifiers from reaching SQL lookups and keeps the evidence adapter consistent with the candidate seeder and permission-register validator.
- Added a focused no-database-access regression for malformed identifiers plus a valid identifier control. Test is authored but **not executed**; this is manual source review/read-back only.
- Existing evidence packet semantics, rights flags, trust tiers, and verified-corpus retrieval are unchanged. No evidence is synthesized and no candidate source is enabled.

## AI-1 permission-register identifier validation — 2026-11-26

- Extended the canonical permission-register validator to enforce the same bounded ASCII source-ID grammar as the candidate seeder (`[A-Za-z0-9][A-Za-z0-9._-]{0,127}`). This closes a validator asymmetry where whitespace, delimiters, non-ASCII identifiers, or overlong IDs could be accepted by the register validator even though the seeder rejects them.
- Added regression cases for invalid identifiers and a valid mixed-punctuation identifier. Tests are authored but **not executed**; this is a source-level/manual integration only.
- No source rights, permissions, legal content, or candidate status changed.
## AI-1 manual candidate-registry hardening checkpoint — 2026-11-26

- Reconciled 21 missing candidate source identities into the canonical permission register. Candidate-to-register parity now covers all 43 candidate sources; all 548 candidate documents retain `discovery_only`.
- Added strict bounded identifier syntax to the candidate seeder and explicit related-host handling for source URLs listed in the canonical register. Corrected the MKSEgypt candidate permission fields to `unknown`: the observed CC BY 4.0 footer is not treated as blanket permission for bulk extraction, ingestion, embedded Gazette scans, or unrestricted commercial reuse.
- Manual GitHub read-back checks: 43/43 candidate source IDs found in the 220-row canonical register; zero duplicate source IDs in either file; zero candidate/register permission-state or registered-host mismatches; all candidate permission values conform to the seeder's accepted enum. This is static inspection, not execution of the Python validator or test suite.
- Engineering progress estimate: legal research reliability **61%** (from 60%); review/integration **73%** (from 72%); overall AI-1 **61%** (from 60%). Other workstreams unchanged: Arabic retrieval 54%, citation/trust safeguards 75%, evaluation/regression 49%.
- Validation limits: no Python tests, application, browser, or GitHub Actions were run. Regression tests are authored but unexecuted. No legal source was promoted, no operative text was imported, and no collection/commercial reuse permission was granted.

## AI-1 candidate identity and permission-register parity — 2026-11-26

- Manual static comparison found 21 source IDs present in `docs/legal_document_candidates.json` but absent from the canonical `docs/source_permission_register.json`. The candidate seeder's parity check would fail closed for those records, and the existing catalog regression requiring every candidate ID to be registered would fail.
- Added the 21 source-family records to the canonical permission register using the already-recorded authority, source-page locator, and access-status metadata. Collection and commercial reuse remain `unknown` for every added record; no licence, legal status, currentness, or bulk/API permission is inferred.
- Tightened `tools/seed_legal_candidates.py` to require source/document IDs to be trimmed 1–128 character ASCII identifiers (`[A-Za-z0-9][A-Za-z0-9._-]*`), preventing whitespace and delimiter variants from bypassing stable identity checks. Added regression cases in `tests/test_legal_candidate_catalog.py`.
- Manual static read-back verified 43 candidate source IDs, 548 document candidates, no malformed IDs, no duplicate IDs, and complete candidate-to-register ID coverage after the metadata repair. The Python validator and tests were **not executed**; no test pass is claimed.

## Arabic evaluation scorer default-area alignment — 2026-11-25

- Found a mismatch between the lawyer-review evaluator's unspecified practice-area default and the Arabic retrieval scorer: scorer rejected reviewed questions that omit `practice_area`, even when the approved reviewer registry authorizes `unspecified`.
- Updated `tools/score_arabic_retrieval.py` to apply the same `unspecified` default during reviewer practice-area authorization.
- Added `test_omitted_practice_area_uses_unspecified_default` in `tests/test_score_arabic_retrieval.py`.
- Changes were committed directly to `main` as `db9b715` and `c9a397e`; GitHub read-back verified the production expression and regression test.
- Python tests were **not executed** (runner/billing issue). This is a source-level integration only; it does not establish scorer correctness or legal accuracy.

## AI-2 Cairo-local frontend date correction — 2026-11-25

- Found a cross-time-zone consistency defect in the application shell: task overdue labels and deadline comparisons, browser reminder summaries, and the calendar's current-day marker derived dates from the browser's local timezone, while the application workflow and backend defaults are Cairo-local.
- Added one `cairoDateKey` helper using the IANA `Africa/Cairo` timezone. The helper applies day offsets using UTC calendar arithmetic after resolving the Cairo date, avoiding reliance on the browser timezone and avoiding 23/25-hour local-day arithmetic for the next-day reminder key.
- Updated the shared frontend `today` key, local reminder today/tomorrow calculation, calendar current-day calculation, and both research-memo fallback `requested_as_of` dates to use the Cairo date. No backend deadline values, persisted dates, database rows, or legal calculations were changed.
- Added `test_frontend_deadline_and_reminder_dates_use_cairo_calendar_day` to `tests/test_frontend_ux_contract.py`.
- Manually exercised the exact date helper in the available JavaScript runtime against instants immediately before and at Cairo midnight, plus an April date case. All five expected Cairo-day and next-day outputs matched, covering the Cairo-midnight boundary, the spring DST transition, year rollover, and leap day.
- Commits integrated into `main`: `8e49f5e` (frontend date correction), `4440fbf` (initial source-contract regression), `2a41f9d` (research-memo fallback date correction), and `86a3df7` (fallback-date regression assertion). GitHub read-back verified the current frontend/test blobs, both Cairo-local fallback values, and absence of the former UTC fallback expression.
- Evidence limits: the repository Python test suite, browser, device, and full app were not executed. The isolated helper checks validate the date-key function only, not the whole UI lifecycle.

## Strict source-evidence flag validation — 2026-11-25

- The source-match evidence adapter now accepts persisted boolean flags only as SQLite integer values 0 or 1. Truthy malformed values such as 2, -1, strings, nulls, and booleans from alternate adapters fail closed instead of being coerced with `bool()` into affirmative evidence.
- Added synthetic regressions across all five validation/permission flags and updated adapter fakes so existing use-scope tests still reach their intended boundary.
- This does not grant permissions or change legal status. Repository tests remain unexecuted; no test pass is claimed.

## Approved-use allowlist hardening — 2026-11-25

- Tightened the persisted-evidence adapter and answer trust classifier to reject unknown approved-use labels and duplicate entries, including malformed legacy or alternate-backend records.
- Added synthetic regressions at both boundaries. Database CHECK/primary-key constraints remain the persistence guard; these checks add read/classification defense in depth.
- No permissions, legal content, trust tiers, or lawyer-review states were changed. Repository tests are authored but not executed in the supported Python 3.12 environment.

## Source-match adapter read-boundary hardening — 2026-11-25

- Added a second fail-closed check in `load_source_match_evidence`: if an evidence packet has any approved-use rows while `reuse_rights_allowed` is false or missing, the adapter now returns no packet rather than exposing contradictory scope metadata.
- Added a synthetic regression simulating a legacy/manually altered database containing a `collection` use on a non-permissive packet. This complements migration 0006's insert trigger; it does not assume every database has already applied that migration.
- Source and test changes are integrated directly into `main`. The repository Python test remains unexecuted in this environment; no test-suite pass is claimed. No legal source, corpus text, permission, or lawyer-review status changed.

## Source-match approved-use guard manual check — 2026-11-25

- Executed an isolated in-memory SQLite check of the new trigger: inserting an approved use against `reuse_rights_allowed=0` was rejected; inserting a scoped use against a separate `reuse_rights_allowed=1` evidence row succeeded.
- This validates the trigger condition in isolation only. It does **not** execute the repository migration runner or the full `tests/test_source_match_evidence_storage.py` suite.
- AI-1 progress percentages remain unchanged pending execution of the repository regression tests and broader validation.

## Source-match approved-use rights guard — 2026-11-25

- Found an inconsistency in the evidence store: an approved-use row could be inserted even when its parent evidence packet explicitly set `reuse_rights_allowed=0`. The adapter then returned that use alongside a negative rights flag, creating a risk that downstream code could consume contradictory scope metadata.
- Added migration `0006_source_match_evidence_use_rights_guard.sql` to reject approved-use inserts unless the referenced immutable evidence revision affirmatively records reuse rights as allowed.
- Updated the synthetic SQLite regression test: a non-permissive packet rejects `collection`; a separate permissive revision accepts its scoped use. Migration expectation updated to version 6.
- The Python test has **not** been executed in this environment. No real source, legal text, permission, or trust status was added or changed.

## AI-1 stabilization progress checkpoint — 2026-11-25

These are engineering estimates, not test pass rates, legal-quality measurements, or pilot-readiness certification.

| Workstream | Previous | Current | Change |
|---|---:|---:|---:|
| Legal research reliability | 59% | 60% | +1 pp |
| Arabic retrieval and matching | 54% | 54% | 0 pp |
| Citation and trust safeguards | 74% | 75% | +1 pp |
| Evaluation and regression tests | 48% | 49% | +1 pp |
| Review and integration | 69% | 72% | +3 pp |
| **Overall AI-1** | **59%** | **60%** | **+1 pp** |

Evidence for this checkpoint: qualifier hardening, migration-version correction, evidence-store regression coverage, direct integration into `main`, and repository read-back verification. The added Python tests have not been executed; runtime validation, full regression, browser/two-firm acceptance, and qualified Egyptian lawyer review remain outstanding. The application remains **NOT READY** for a real firm pilot.

## Source-match evidence storage regression coverage — 2026-11-25

- Added a synthetic SQLite integration test that applies the legal-corpus profile migrations, inserts a fictional source/version evidence packet, reads it through the adapter, and checks exact-version binding plus append-only protections for evidence and approved-use rows.
- The test explicitly uses non-permissive evidence flags; it does not create legal approval, a real source record, or reuse permission.
- The test is added but has **not** been executed locally in this environment.

## AI-2 application-layer validation attempt — 2026-11-25

- Next unblocked priority reviewed: executable validation of existing application workflows and security/auth/SQL-route inventories on the exact current main revision.
- Environment blocker: attempted a shallow clone of this public repository into an isolated local directory to run the checked-in test/security/release scripts; clone failed because this execution environment cannot resolve `github.com` (network/DNS unavailable). GitHub Actions remain unavailable due to billing as previously documented.
- Read-only remote inspection confirmed the repository documents the current app/test gate and synthetic two-firm acceptance runbook. This does **not** execute tests, audits, the app, database migrations, or browser/device acceptance. No code, database, or legal retrieval/evidence logic was modified.
- AI-2 application-layer progress: no comparable prior percentage is documented for this workstream, so a percentage-point change is **not assigned**. No executable validation evidence was added. Authentication/tenant security verification and workflow runtime acceptance remain unverified; application remains NOT READY for pilot.

## Legal-corpus migration sequence correction — 2026-11-25

- Found a duplicate migration version: both the immutable migration-history trigger migration and source-match evidence migration were numbered `0004`. The migration runner rejects duplicate versions, preventing the legal-corpus profile from migrating.
- Renamed the source-match evidence migration to `0005_source_match_evidence.sql` and updated its storage test to expect migration version 5.
- GitHub tree read-back confirms unique migration version numbers in `migrations/legal_corpus/`. The Python migration test has **not** been executed in this environment.
- No database contents, legal corpus records, source evidence records, or legal trust labels were changed.

## Manual claim-support qualifier correction — 2026-11-25

- Hardened the existing fail-closed claim-support qualifier check: English scope/finality terms are now matched case-insensitively, and Arabic diacritics/tatweel are normalized before qualifier comparison. This closes simple bypasses such as uppercase `ONLY` and vocalized `دائماً` / `حَصْرًا` when the cited passage does not support that stronger wording.
- Added focused synthetic regression tests for unsupported and faithfully evidenced forms. These tests are **added but not executed**; this is source-level correction, not a semantic-entailment guarantee.
- No corpus, legal source, trust tier, or product feature was added or changed.

# Legal Copilot — release-candidate status

## Manual correction — 2026-11-25 (AI-2 PR #2030 follow-up)

- Post-merge inspection found literal backslash-n sequences in the billing validation JavaScript and in the newly added frontend contract methods. The JavaScript sequences were invalid source separators; the test section also contained escaped line breaks/quotes instead of Python statements.
- Corrected `static/index.html` and repaired the billing, task-filter, task/calendar-search, and document-upload frontend contract section in `tests/test_frontend_ux_contract.py`.
- Commits: `21bb7d4` (JavaScript correction), `418ec6f` (test-source repair).
- Verified through GitHub read-back that the billing JavaScript now contains real line breaks and that the four frontend contract methods are normal Python source. This is static verification only; JavaScript parsing, Python tests, browser acceptance, and full regression tests were not executed.
- The correction does not change legal-source status, retrieval behavior, or pilot readiness. Application remains NOT READY pending executable local regression and browser/two-firm acceptance.

## Manual integration checkpoint — 2026-11-25 (PR #2030)

- **PR #2030 (a83239c) merged:** billing payment amount and transfer-reference fields now have explicit accessible names; invalid submission sets aria-invalid, focuses the relevant control, and correction clears invalid state. Added frontend source-contract regression coverage.
- Static review only. Python/browser tests remain unexecuted; GitHub Actions billing is unavailable.

# Legal Copilot — release-candidate status

**Updated:** 2026-11-25  
**Decision:** **NOT READY** for lawyer pilot or production. This is an engineering checkpoint, not legal, security or operational certification. Historical tracker detail is archived at [STATUS history](archive/STATUS_history_through_2026-11-13.md).

## Manual integration checkpoint — 2026-11-25

The following existing-functionality corrections were manually integrated onto main after source review. These are implementation merges, not runtime acceptance:

- PR #2010 (2d32fc7): require explicit statute number/year and registry-title match for exact-article retrieval; Arabic/Persian digit normalization; corpus-only exact boost.
- PR #2012 (bc9caad): reject invisible/control characters in direct text-document titles while preserving Arabic shaping joiners.
- PR #2001 (4904b2a): strict LLM/public-origin URL authority parsing, including empty user-information delimiters.
- PR #2016 (d5bf8a8): reject malformed reminder date suffixes and duplicate JSON keys at every nesting depth.
- PR #2018 (e3ff516): remove unsafe conflict-name substring matching, compare full normalized case-number sequences, reject invalid deadline unit types and conflicting holiday labels.
- PR #2019 (f693429): use one Cairo-local date for dashboard, calendar, finance, invoice and legal-research defaults; freeze one as_of date per answer.
- PR #2020 (f622016): add regression coverage for session fixation, MFA recovery, private-download headers, forwarded-protocol trust, firm-switch CSRF/Origin and CSV formula injection.
- PR #2021 (ca26ae1): reject hard-linked tenant databases and SQLite sidecars; revalidate after SQLite opens and revoke connections on unsafe metadata.
- PR #2022 (e0554de): make read-only tenant preflight report/reject hard-linked catalog DBs, tenant DBs and SQLite sidecars before opening unsafe files.
- PR #2023 (0c4b4cb): preserve extraction-time page provenance, keep reviewer page references in review events only, and correct destination-firm MFA assurance reporting.
- PR #2026 (cb7f880): align legal source-status defaults and permission-register freshness checks with the Africa/Cairo calendar date.
- PR #2027 (24a8e33): split mixed English/Arabic obligation clauses before comparing polarity, reducing false refusals without weakening same-clause reversal checks.

- Evaluator bug fix (2026-11-25): lawyer-approved benchmark questions that omit `practice_area` correctly validate against the evaluator’s existing `unspecified` default. Previously the report defaulted the area to `unspecified`, but reviewer-area authorization checked the missing raw field (`None`), rejecting the valid omitted-field case. Regression added; **not executed**.

- Claim-support numeric correction (2026-11-25): grouped thousands such as `1,000` are now parsed as one thousand rather than decimal one, preventing a material numerical mismatch from being normalized away. Added fictional-source regressions for mismatched and matching grouped values. **Not executed**; implementation is source-reviewed only.

- Review-queue timestamp correction (2026-11-25): latest review events are now ordered by parsed UTC instants rather than lexicographic timestamp text, so mixed-offset ISO-8601 records cannot cause the reviewer queue to select a stale outcome. Added a regression for an older `+03:00` failure followed by a newer `Z` counsel approval. **Not executed**; source-reviewed only.

- Test-firm trust-tier gate correction (2026-11-25): the non-production source-matched allowlist now requires canonical decimal firm IDs, rejecting leading-zero aliases such as `042` for configured firm `42` instead of relying on integer coercion. Added regressions for both the request ID and configured ID. **Not executed**; source-reviewed only.

## AI-1 implementation estimates

- Added focused Arabic legal retrieval-hint regressions (`tests/test_arabic_legal_matching_hints.py`) for positive/negated aliases, positive-occurrence handling, preservation of original terms under hint limits, and narrow orthographic variants. These tests are committed but **not executed** in this environment.

| Workstream | Previous | Current | Change |
|---|---:|---:|---:|
| Legal Research reliability | 56% | 56% | — |
| Arabic retrieval and matching | 51% | 52% | +1 pp |
| Citation and trust safeguards | 71% | 72% | +1 pp |
| Existing evaluation and tests | 43% | 44% | +1 pp |
| PR review and integration | 62% | 62% | — |
| **Overall AI-1 assignment** | **54%** | **55%** | **+1 pp** |

These are engineering implementation estimates, not test pass rates or legal-quality measurements. The repository's Python 3.12 test modules, browser acceptance, and full release checker remain unexecuted in this environment. No GitHub Actions runs were used because runner billing is unavailable. The local runtime does not currently provide a repository checkout or Python 3.12.

**Legal and pilot boundaries remain unchanged:** no Egyptian legal source is newly lawyer-verified; source-matched content remains "source-matched, not lawyer-reviewed"; Labour Law 14/2025 candidate rows retain verified=0; no legal corpus or new source data was added. The application remains **NOT READY** for a real lawyer pilot until supported local regression execution, two-firm acceptance, operational recovery evidence, and qualified Egyptian-lawyer review are complete.



## Manual checkpoint — 2026-11-24
- Follow-up test strengthening: the identity-page regression now checks each page captures the fragment token before clearing browser history, and that invitation/recovery POST payloads still carry the in-memory token. Commit `4a02125`. Source assertion update only; test remains unexecuted because manual runtime environment is unavailable.
- Identity-link browser-history hardening: invitation acceptance and password-recovery pages now read the one-time token from the URL fragment and immediately remove the fragment from the visible URL/current history entry with `history.replaceState`, while retaining the token only in the page's in-memory variable for the POST. Added a focused source regression in `tests/test_identity_lifecycle.py`. This reduces accidental exposure through copied URLs, later screenshots, and ordinary history navigation; it does not erase browser sync, extensions, memory snapshots, or previously captured URLs. Commits: `48030ca` (router), `12496f6` (regression). Test is added but not executed; no browser/runtime pass is claimed.
- Upload/export source review: confirmed 15 MB upload read cap, DOCX archive entry/expanded-size/per-entry/compression-ratio limits, PDF encryption/page-count limits, 1 MB extracted-text cap, firm-admin export gate, tenant-local export queries, CSV formula neutralization, and omission of invitation/recovery token hashes. Source inspection only; no runtime upload/export tests executed in this environment.
- Legacy login throttle privacy fix: the legacy-runtime `/login` path now uses dedicated purpose-separated HMAC digests for email/IP identifiers, matching separate-runtime privacy behavior; production fails closed if the HMAC secret is missing, while development retains compatibility fallback. Commit `a2ec1f9`. Regression execution remains outstanding.
- Tenant storage review: catalog path validation rejects symlink roots/files and enforces firm-ID filenames; residual race between path checks and file access is documented as not tested against a local directory-writer attacker. Commit `f797b59`.
- Tenant-context regression: added `test_rejects_noncanonical_membership_status_values` for case/whitespace/type-invalid status values (ACTIVE, padded active, bool, numeric, null). Commit `ce579b4`. Tests are added but not executed in this environment; no security PASS claim.


- Release-readiness coverage-matrix input is now read via stable no-follow regular-file reader, capped at 2 MiB, UTF-8 decoded, and rejected for duplicate headers or ragged CSV rows; regressions added but remain unexecuted. This only hardens planning-metadata reporting, not legal source readiness.
- Static JSON audit of `docs/source_permission_register.json` (199 source records): all records have non-empty unique `source_id` values; all inspected `source_page`, `terms_url`, and `related_source_pages` entries passed a simple HTTPS/whitespace check. This was a content-level audit only; no repository test was executed.
- Legal Research UI trust-boundary correction: the workspace names Egyptian law; the compact source inspector now says `Verified operative text` / `نص ساري متحقق منه`; the `Lawyer-verified` badge now requires a `verified_operative_text` source status and the qualified-counsel attestation marker, while legacy generic `verified` tiers fail closed to `Unverified`. Frontend regression tests were added. The research memo save path now stores an explicit assistant-to-question message ID and resolves it within the same conversation; legacy messages without the field retain the old fallback, while malformed/new linked IDs do not fall back to a potentially different question. Non-object JSON metadata is normalized to an empty record rather than crashing the save route. Interleaving and malformed-metadata regressions were added. Static source assertions passed, but Python tests and browser acceptance remain unexecuted.
- No GitHub Actions runs were returned for the direct requirements rollback commit. Dependency upgrade PRs remain pending and are not merged because the Python 3.12 hash lock was not regenerated or tested. Billing-related CI unavailable is not treated as pass.
- Two AI-2 drafts (#1911, #1912) are closed unmerged; runtime, migration and browser acceptance remain outstanding.



- 2026-11-25 legal-answer provenance trace added at `docs/legal_answer_provenance_trace_2026-11-25.md`: registry-backed source/version and permission/review evidence is traced through citation provenance; the actual corpus adapter does not populate the full `source_match_evidence` package, so the dedicated source-matched test retrieval path remains intentionally fail-closed. Synthetic stubs only test the response-tier label. No new percentage claimed; no tests executed.

## AI-1 delivery

| Workstream | Current state |
|---|---|
| Answer rating contract | **Complete.** [Contract](answer_rating_contract.md) defines answer ID, rating, cited-article rating, notes, rater, timestamp, trust tier and UTF-8 CSV export for AI-2. The firm export now includes message-time `trust_tier` with a conservative fail-closed mapping; `tools/adapt_answer_rating_export.py` implements the canonical interchange and `docs/answer_rating_contract.md` documents its usage. A route regression passes actual export rows through the adapter; execution remains pending. Adapter tests are committed and registered in `.github/workflows/tests.yml`, but unexecuted. `tools/validate_answer_ratings.py` validates exported CSV structure, enums and timezone-aware timestamps; tests are committed but unexecuted. Evidence-URL validation parity was extended across `research_inspector`, `evaluate_legal_answers`, `app.validate_review_evidence_url`, the deadline-rule verifier, and the legal-document collector/manifest, manual-capture, deadline-rule attestation, source-match rights, legal-draft source and bulk-law-import URL checks (DEL, raw backslashes, query/fragment ambiguity where evidence URLs are used); regression tests remain unexecuted. The evaluation API runner now rejects DEL and raw-backslash base URLs; the reviewed-question/result JSONL parser and reviewer-registry JSON loader now reject duplicate object keys at every nesting depth; the legal-candidate seeder validates HTTPS source-page, terms, official-PDF and secondary-metadata URLs and rechecks source hosts against the permission register. New candidate-version registration also forces under_review/pending_source_review and zero authenticity/status/amendment verification flags, ignoring candidate-supplied trust claims; the metadata-only candidate registrar rejects self-granted collection or commercial-reuse permissions, validates stable HTTPS source/version/review-evidence URLs, binds version URLs to their declared source host, and directs grants to the canonical source-permission workflow. The read-only legal-source review queue now applies the same signed-query/fragment rejection to review-event evidence URLs; this is locator hygiene, not evidence-authenticity validation. The Gazette importer CLI now has a direct-execution import fallback; its CLI regression explicitly clears `PYTHONPATH`. |
| Negation guard | **Implemented; tests unexecuted.** The always-on guard remains in `app.ask()`. AI-1 claim-support coverage now handles English contracted/negated obligations (including curly apostrophes and do-not-have-to non-obligation forms), Arabic diacritics and tatweel, Egyptian ma-verb-sh negation, masculine/feminine obligation forms, denial of entitlement, and permission/prohibition reversals, including Egyptian `ما...ش` forms such as `ماينفعش`, `مايحقش` and `مايسمحش`. Arabic query expansion distinguishes interrogative `ما` from negation and resets scope at punctuation/contrast clauses. Focused regressions are registered; no test pass is claimed. |
| Firm-test source-matched mode | **Fail-closed response gate implemented; real retrieval unavailable.** Exact firm-ID + non-production environment flag, source-only fallback and explicit `source-matched, not lawyer-verified` API label are on main (`ce2ebc8`, `7c5e09d`, `5ec22a1`, `b377af0`, `311287d`, `2009b9f`, `29e4a13`). The dedicated scope currently returns no candidates; tests use synthetic hits and are unexecuted. Never enable in production. |
| Reviewer spreadsheets | **Templates complete.** [Gazette review CSV](legal_evidence/law_14_2025_gazette_comparison_template.csv) has 311 rows, machine comparison labels, similarity, page locators and prior page-review notes. Text and lawyer decision fields remain blank pending authorized source text. [Deadline CSV](legal_evidence/deadline_rules_lawyer_review.csv) has five draft rules. [Review guide](legal_evidence/lawyer_review_quick_guide.md) gives steps and time estimates. |
| Evaluation | **116 unapproved curated candidate questions complete; these are not observed user questions or lawyer-approved ground truth.** The structural validator checks Arabic question text, question ID/text uniqueness, one formal/one Egyptian-colloquial variant per article pin, expected-article pin consistency and no premature lawyer approval/release flags. Static audit found 116 rows (58 formal/58 colloquial), 58 proposed article pins, zero duplicate IDs/texts, zero approved answers and zero release-eligible rows. Stable bounded JSONL readers and scorer identifier checks are implemented. Metrics remain unavailable. Structural-validator, negation reproducer, firm-test gate, rating-validator and adapter tests are now explicitly registered in `.github/workflows/tests.yml`; they remain unexecuted. Dataset contains 58 formal + 58 colloquial questions with machine-proposed article IDs. [Unreviewed inventory](legal_evidence/law14_2025_retrieval_baseline_unreviewed.json) records 116 unique questions, zero approved answer keys and zero run records. Top-3 hit rate, wrong-article rate and abstention rate are null—not zero. The scorer requires lawyer-approved labels and real retrieval runs. |
| Documentation | **Complete.** Detailed tracker archived; this is the concise release summary. The Phase 2 metadata inventory validator now rejects credentialed/empty-userinfo URLs, fragments, literal backslashes, invalid ports, whitespace/control characters and signed-query parameters; regression cases are committed but unexecuted. |
| Gazette importer owner handoff | **Prepared.** Added [operator handoff](legal_evidence/law14_2025_import_operator_handoff.md) and [metadata template](legal_evidence/law14_2025_import_metadata.template.json), including exact input requirements, SHA-256 procedure, CLI command and trust safeguards. The importer accepts explicit expected promulgation/attached-law counts and reports internal gaps, missing trailing numbers, out-of-range headings, and an entirely absent expected block; retrieval timestamps must be timezone-aware when datetimes and cannot be in the future. OCR cache pages are created exclusively, read through stable no-follow descriptors, and capped at 8 MB per page. Collection metadata/original/extraction collision reads and both Law 14/OCR evaluation JSONL inputs now use stable bounded readers. Focused regression cases are committed but unexecuted. Metadata JSON now rejects duplicate keys at every nesting depth in the Gazette text importer, legacy PDF law importer, legal collection manifest, manual-capture catalog/existing provenance sidecars, the canonical source-permission register used by the collection gate, and both legal-candidate seeder inputs (candidate catalog and permission register); regression cases are committed but unexecuted. No real import run is claimed; authorized UTF-8 text and truthful supplier/source metadata are still required. |

## Dependency lock — implementation aligned; release validation open

The current `requirements-py312.lock` pins `boto3==1.43.123` and `botocore==1.43.123`, satisfying the direct Boto3 range in `requirements.txt`. FastAPI and python-multipart lock pins were also aligned with their direct requirements. A generic regression now checks every direct requirement against the lock, and the local/hosted audit commands enforce hashes. Static inspection of all eight direct requirements passed in this session. The lock has **not** been regenerated by the pinned Python 3.12 pip-tools resolver, installed in a clean Python 3.12 environment, or audited by pip-audit; do not treat static pin consistency as release validation.

## AI-2 delivery

| Workstream | Current state |
|---|---|
| Security mainline | Trusted-proxy hardening (#1495), LLM SSRF IP pinning and payment self-approval prevention (#1505), role-aware subscription recovery (#1504), and phone-login readability (#1506) are merged. Relevant security invariants still require exact-head local execution. |
| Lawyer answer rating | **Implemented on main; tests unexecuted.** Firm-scoped submit/update/read API, reviewer identity from the authenticated principal, admin-only firm list/export, append-only event ledger, CSV BOM/quoting/formula neutralization, bilingual per-answer controls, and universal assistant trust-tier fallback badge are committed. Its export now includes message-time `trust_tier` with conservative mapping: explicit `source_matched` is preserved, `verified` requires every source to be verified operative text, and all other cases become `unverified`. The AI-1 adapter maps `partially_correct` to `partial` and excludes `not_applicable` without coercion. The export also now emits a real UTF-8 BOM and RFC-style CRLF row endings and normalizes SQLite UTC timestamps to explicit `Z` timestamps. The route regression sends actual exported rows through the canonical AI-1 adapter. Export/adapter tests remain unexecuted. See [firm export contract](answer_rating_export_contract.md) and [canonical interchange contract](answer_rating_contract.md). |
| CSV import/export injection | Added an import-to-invoice-export regression using formula-like case title/client values; the export must neutralize spreadsheet formulas. Test is registered in the existing workflow and security matrix; execution remains pending. |
| Upload and prompt-injection tests | Encrypted-PDF rejection and the 500-page parser limit have focused tests; multipart route regressions now cover oversized, over-500-page, malformed, and encrypted PDF uploads and assert that rejected objects are not retained. Case-scoped retrieved-passage/provenance prompt-injection serialization has a regression. An end-to-end regression uploads a hostile DOCX and a scanned PDF through the multipart route (with only the OCR engine stubbed), retrieves both extracted/OCR text from the tenant-scoped index, checks cross-firm isolation and the matter-data LLM approval gate, and asserts hostile text plus filename metadata are serialized as untrusted JSON. Concurrent OCR/rasterization jobs are bounded to two, with a five-second capacity wait and fail-closed 503 before expensive page rendering; saturation and timeout-release regressions are committed. The per-page OCR subprocess timeout remains 30 seconds and has timeout-propagation/semaphore-release coverage. All remain unexecuted. |
| Test-firm package | Demo-firm procedure, test-mode banner and first-run wizard are documented; clean-clone-to-first-login procedure has been added. It has not been executed. |
| Staging and recovery | The local release checker now requires Python 3.12 before starting Python gates and explicitly runs the focused security matrix, isolated encrypted multi-tenant backup/restore drill with a real firm-owned original binary and tamper-rejection fixture, placeholder-only Compose configuration validation, lock regeneration/drift comparison, pip-audit, and optional workflow lint/Bandit scans when installed. The operator drill now rejects overlapping physical backup/restore directory trees; two-direction regression is committed and registered in the focused security matrix and Tests workflow. The read-only firm-offboarding preflight now converts any unexpected object-reconciliation exception into a blocking finding and reports only the exception class; an `OverflowError` regression is committed. These tests remain unexecuted. The destructive local original-file purge function now enforces the same explicit quiescence assertion as its CLI boundary, and the CLI passes that assertion through; direct-call regression is committed and registered in the focused security matrix and Tests workflow. All checks remain unexecuted. Credential-only preflight failures must be recorded separately from missing infrastructure/configuration. |
| Validation | GitHub Actions runner allocation/billing prevents hosted test execution. Latest exact-head check on `main` commit `a202cc6bee4bb6de192feaa57d0206c1c27409f4` (2026-11-16): Tests run `43948912741` and Browser acceptance `43948912737` failed before any job step; inspected jobs report `runner_id=0` and `steps=[]`. CodeQL run `43948912966` likewise has zero-step jobs (`runner_id=0`, one job not yet allocated); dependency audit run `43948912813` had no jobs returned at inspection time and remains unresolved. This confirms runner allocation/service failure, not an application test failure or pass. The preceding exact-head check on `8b8f7589277f0eca11a5fc8be5d60eb294c37549` showed the same pattern. This is runner/service allocation evidence, not a code-test failure or pass. A static GitHub directory/workflow audit finds all 186 top-level `test_*.py` modules registered in the workflow or known-unrun register; this is not execution. No newly added local tests have been executed in this work session. Direct-main commits are implementation evidence, not test passes or pilot acceptance. |

## Repository tasks closed at implementation level

The following bounded repository tasks now meet their source-change acceptance criteria. Their percentages describe implementation only; the linked runtime/release gates remain separate.

| Task | Implementation | Validation boundary |
|---|---:|---|
| Align all eight direct dependency pins with the checked-in Python 3.12 lock | **100%** | Static consistency check completed; clean resolver/install/audit still open |
| Protect applied migration-ledger rows from update/delete and reject same-name weakened guards | **100%** | SQLite immutability triggers and spoofed-trigger regression committed; test registered but unexecuted |
| Add generic direct-requirement versus lock regression | **100%** | Test committed; repository test execution pending |
| Enforce hash-required dependency audits in local and hosted workflow commands | **100%** | Workflow/script source reviewed; pip-audit execution pending |
| Remove duplicate local pip-audit execution and gate release checks on Python 3.12/toolchain | **100%** | Script implementation committed; full local release check pending |
| Reject symlinks/special files and open recovery inputs without FIFO blocking | **100%** | Focused source review/custom isolated harness; repository tests pending |
| Hash and upload the same already-open recovery source descriptor | **100%** | Focused source review/custom isolated harness; repository tests pending |
| Bind archive upload to the exact encrypted bytes returned by verification | **100%** | Focused source review/custom isolated harness; repository tests pending |
| Require and verify expected SHA-256 before any recovery object upload | **100%** | Focused source review/custom isolated harness; repository tests pending |
| Reject duplicate JSON keys, duplicate device/browser acceptance records, and reused evidence paths at release-gate integration boundary | **100%** | Strict parser, validator and unit/integration regressions committed and registered in Tests workflow; execution pending |
| Reject duplicate JSON keys in database/staging release-evidence manifests | **100%** | Strict object-pairs parser and regression committed; existing database acceptance test module is registered in Tests workflow; execution pending |
| Bound and harden release-evidence manifest parsing | **100%** | Binary bounded read (1 MB), UTF-8/JSON-depth/duplicate-key rejection, and pre-open inode binding against path replacement; valid/invalid encoding, nesting and replacement regressions committed, execution pending |
| Bound and harden device/browser evidence input parsing | **100%** | Stable regular-file descriptor, symlink/special-file rejection, 5 MB bounded read, UTF-8 validation and excessive JSON nesting rejection for JSON/JSONL; regressions committed, execution pending |
| Register backup-archive and production/device/database release-acceptance tests in focused security matrix | **100%** | Security script and workflow-contract regression committed; execution pending |
| Synchronize README, release status and blocker register with current lock/recovery implementation | **100%** | Current-main source inspection completed |
| Make fake billing-provider request creation idempotent by merchant reference and reject conflicting reuse | **100%** | Implementation and two regression cases committed; tests registered but unexecuted |
| Add client-profile required-name accessible error association and correction state | **100%** | Source and frontend contract committed; tests/browser review unexecuted |
| Add persistent bilingual labels and associated validation errors to product-feedback fields | **100%** | Source and frontend contract committed; tests/browser review unexecuted |
| Add persistent bilingual labels to account password and firm-invitation email controls | **100%** | Source and frontend contract committed; tests/browser review unexecuted |
| Return tenant-bound matter/document provenance and original-retention state on firm search hits | **100%** | Backend implementation and true/false retention regression cases committed; tests unexecuted |
| Display matter provenance in research source inspector and open the exact matching document/chunk | **100%** | Frontend implementation and navigation lifecycle contract committed; browser/tests unexecuted |
| Clear stale one-shot passage navigation on close, failed load, missing target, manual navigation and identity boundary changes | **100%** | Source and frontend contract committed; browser behavior unverified |
| State that extracted page references are provisional until checked against the original | **100%** | Bilingual warning and workflow-registered regression committed; tests unexecuted |
| Reject physically overlapping backup and restore directory trees | **100%** | Canonical-path guard and two-direction regression committed and registered; execution pending |
| Enforce explicit quiescence inside the destructive original-file purge function | **100%** | Function-level fail-closed guard, CLI pass-through and negative direct-call regression committed and registered in the security matrix and Tests workflow; execution pending |
| Fail closed when original-document download audit logging fails | **100%** | Route regression injects a SQLite audit-write failure and asserts HTTP 503 without releasing the binary; test is in the already registered separate-runtime module, execution pending |
| Preserve committed original uploads when post-commit usage metering fails | **100%** | Upload cleanup now distinguishes pre-commit rollback from post-commit failures; regression asserts ready metadata, retained bytes and successful subsequent download; execution pending |
| Block matter deletion when original-file audit records are still linked | **100%** | Deletion now returns HTTP 409 before destructive writes; regression confirms matter, document and original metadata remain intact; execution pending |
| Verify document metadata/text search and matter indexes do not disclose another firm's records | **100%** | Separate-runtime regression committed; route execution pending |
| Pin firm-data-export success-audit fail-closed behavior and exclude authentication/session/MFA secrets from exports | **100%** | Positive- and negative-path route regressions committed and registered in the existing workflow/security matrix; execution pending |
| Verify firm export includes original evidence byte-for-byte and records matching SHA-256/manifest metadata | **100%** | Route regression committed and registered through the existing workflow suite; AST syntax check passed; route execution pending |
| Verify suspending a user's membership revokes access to only that firm, including recovery from a stale firm cookie, while preserving access to another active firm | **100%** | Route regression committed; stale-context fallback and cross-firm denial are asserted; execution pending |
| Reject control-plane or legal-corpus database files nested inside the local original-file object root during offboarding preflight | **100%** | Focused filesystem containment regression committed and registered in Tests workflow; execution pending |
| Convert S3 inventory-listing outages into blocking offboarding findings without authorizing purge | **100%** | ObjectStorageError handling and synthetic provider-outage regression committed; execution pending |
| Block offboarding when the S3 provider returns an unknown bucket-versioning state | **100%** | Unknown-status finding and regression committed; execution pending |
| Prevent S3 reconciliation from looping indefinitely when the provider repeats a continuation token | **100%** | Repeated-token detection and fake-provider regression committed; test registered in Tests workflow and security matrix; execution pending |

## AI-2 implementation completion estimate

These are unweighted engineering estimates for the seven AI-2 delivery workstreams, not test-pass rates or production-readiness scores.

| Workstream | Estimated implementation completion | Remaining acceptance |
|---|---:|---|
| Local release baseline | 20% | Release-check implementation exists; exact local checker output and all Python 3.12 gates remain unavailable |
| Security integration | 83% | Production/staging login, configured API middleware, and recovery throttle identifiers are purpose-separated HMAC pseudonyms; route-authentication, case/document parent-scope, fail-closed original-file export and download-audit boundaries, post-commit original retention, and explicit matter-deletion retention conflicts are now guarded; exact-head security verification remains blocked |
| Security regression coverage | 98.0% | Backup source no-follow, same-descriptor upload, mandatory checksum and verification-to-upload byte-binding regressions, duplicate release-evidence validation, S3 cross-region KMS, recovery/login/API HMAC, route-auth, case-ID/document-ID/query-scope, corrupted original-file export, mandatory original-download audit failure, post-commit upload-metering failure, matter-deletion retention, firm-export audit-failure, authentication-secret-exclusion, byte-for-byte original-export integrity, cross-firm membership-suspension, offboarding database/object-root containment, S3 inventory-outage, and unknown S3 versioning-state regressions are committed; all repository tests remain unexecuted, real OCR-engine/image-quality acceptance still pending |
| Lawyer rating UI/export | 95% | Browser acceptance and adapter execution remain pending |
| Test-firm package | 90% | Clean-clone first-login rehearsal remains unexecuted |
| Repository cleanup/accessibility | 83% | Bilingual form labels/errors, source-inspector metadata and passage navigation are implemented; run hygiene scan and finish manual accessibility review |
| Staging/recovery | 40% | Two-bucket S3 preflight resolves original/recovery KMS keys in their own regions; backup/restore overlap guard and direct purge-quiescence guard have registered regressions; recovery drill, Compose gate, provider configuration and witnessed restore remain unexecuted |

## AI-2 S3 reconciliation CLI error handling — 2026-11-16

- The standalone read-only S3 reconciliation CLI now catches TypeError and OverflowError from malformed inventory/metadata values and exits through its controlled diagnostic path instead of emitting an unhandled traceback. Its diagnostic reports the exception type, not provider-supplied exception text, reducing the risk of leaking sensitive endpoint/request details. This complements the offboarding preflight's blocking-finding behavior; it does not convert malformed data into a clean reconciliation result.
- **Bounded source task: 100% implemented; CLI regression execution remains pending.**

## AI-2 S3 pagination and fail-closed offboarding hardening — 2026-11-16

- S3 inventory pagination now rejects empty, non-string, or repeated continuation tokens. A malformed provider response can no longer trap the reconciliation process in an unbounded loop.
- Added a fake-S3 regression that returns the same continuation token indefinitely and asserts an ObjectStorageError is raised.
- Offboarding reconciliation also converts TypeError from malformed inventory/metadata processing into a blocking object_reconciliation_failed finding; a focused synthetic TypeError regression asserts no purge authorization or mutation.
- **Bounded source tasks: 100% implemented; repository regressions remain unexecuted.** An isolated harness against the pagination guard reproduced the repeated-token failure after two provider calls, confirming the loop terminates rather than retrying indefinitely.

## AI-2 offboarding storage-boundary regression — 2026-11-16

- Added a regression proving that the read-only firm-offboarding preflight rejects both the control-plane database and the legal-corpus database when either is physically nested inside the local original-file object root. This prevents database files from being treated as object inventory and pins the existing symmetric containment boundary.
- The focused path predicate was exercised independently with temporary filesystem paths and passed. The repository test module remains unexecuted; no application test pass is claimed.
- **Bounded regression task: 100% implemented; runtime test execution: pending.**

## AI-2 S3 offboarding outage handling — 2026-11-16

- The read-only firm-offboarding preflight now converts S3 inventory-listing failures (ObjectStorageError) into a blocking object_reconciliation_failed finding instead of allowing the provider exception to escape the report path. The CLI therefore emits a controlled blocked result rather than an unhandled traceback.
- Added a regression with a synthetic S3 inventory outage; it asserts the preflight remains blocked, performs no mutation, and never authorizes production purge.
- **Bounded implementation task: 100% implemented; regression execution: pending.** No GitHub Actions run or full application test was possible.

## AI-1 Gazette provenance timestamp correction — 2026-11-16

- PR #1647 merged the explicit-timezone requirement for datetime provenance while retaining date-only metadata; duplicate PR #1646 was closed without merge.
- A manual Python check exposed a compatibility defect in the merged implementation: Python's datetime parser accepts a date-only string as a naive midnight datetime, so the new timezone check accidentally rejected the promised date-only format. Corrected the mainline validator to distinguish canonical YYYY-MM-DD dates before parsing datetimes.
- Manual isolated validation passed for date-only, UTC-offset datetime, non-UTC-offset datetime, and rejection of a naive datetime. The full Gazette importer test module remains unexecuted due unavailable GitHub runners.
- Mainline correction: 80009598e5c3601cd0b4fbc436d66fe1a171abc0.

## AI-2 S3 offboarding versioning-state validation — 2026-11-16

- Tightened the read-only offboarding gate so only an absent bucket-versioning Status is treated as the unversioned/Disabled case. Enabled and Suspended remain blocked pending retention policy; any unexpected non-empty status now produces a blocking s3_bucket_versioning_status_unavailable finding.
- Added a synthetic unknown-provider-state regression. It asserts blocked preflight, no mutation and no production-purge authorization. The offboarding test module is registered in both the Tests workflow and focused security regression matrix; execution remains pending.
- **Bounded implementation task: 100% implemented; runtime test execution: pending.**

**Unweighted AI-2 implementation estimate: 72.7%** (arithmetic mean of the seven workstream values above). The provisional whole-project engineering estimate is approximately **72%**; this is not a test-pass rate or production-readiness score. The application remains **NOT READY** for lawyer pilot or production. No test pass is inferred from committed test code.

## Legal evidence boundary

- Labour Law 14/2025 remains **source-matched, not lawyer-reviewed**; `verified=0` for all 311 candidate rows; `authoritative=false` and `retrieval_eligible=false`.
- The supplied ZIP candidate JSONL was structurally inventoried (13 promulgation provisions + 298 articles; no missing/duplicate numbers; malformed rows 0). The separately supplied 112-page Gazette PDF text layer was also inspected locally: all 13 promulgation headings and all 298 attached-law article headings appear in sequence, with no gaps/duplicates. See [inventory audit](legal_evidence/law14_2025_uploaded_candidate_inventory_audit.json) and [PDF heading audit](legal_evidence/law14_2025_uploaded_pdf_heading_audit.md). This is numbering coverage only—not article-body matching, an importer run, or legal verification.
- Collection/reuse permission remains unknown and the supplied scan reports copy/print restrictions. Do not commit or serve the candidate text, or bypass source restrictions.
- Decisions 248–252/2026 are metadata-only related-instrument candidates; full text is restricted/unavailable, permission unknown and legal review pending.
- No law becomes verified without qualified Egyptian counsel reviewing text, commencement, amendments/currentness and source rights.

## Remaining gates

1. GitHub billing/runtime access or a supported local Python 3.12 environment is needed to execute the focused tests; no CI or local test output is claimed.
2. AI-2 implementation is on main; execute rating-route/frontend tests and Arabic/English browser acceptance in a clean Python 3.12 checkout.
3. Owner must supply the UTF-8 Gazette transcription and completed truthful metadata described in [the importer handoff](legal_evidence/law14_2025_import_operator_handoff.md). The importer can create quarantined candidates while permission remains unknown, but no collection/reuse or production ingestion is permitted without evidence of permission.
4. Counsel must approve the evaluation questions/article key and answerability; then an authenticated corpus/API and before/after run exports are needed for scoring.
5. Billing/provider acceptance, tenant-isolation/recovery rehearsal, device/accessibility acceptance and pilot-firm workflow remain separate release gates.

**Last formally recalculated whole-project score:** 50.10% (2026-11-01). No newer weighted score is asserted.


## AI-2 auth-boundary navigation reset and PR #1610 review — 2026-11-14

- Cleared one-shot matter/document/chunk review navigation state when the API session expires (401) and on both ordinary and MFA firm-switch flows. This prevents a pending review target from being reused after the active identity/firm context changes.
- Added a frontend regression contract for the auth reset and both firm-switch paths. Static source assertions were reviewed after commit; the Python test was not executed.
- Direct-main commits: `d45e94ca4749dd3a39131cecad460e9c20221e19` (implementation), `a7e9ca8e21a4551692bd7070aeb67edbda3698ee` (regression contract). This does not establish runtime/browser acceptance.
- PR #1610 head `fc5e6e99716fb7fbcada8b2ac5b93a3d62ebca5f` is divergent from current main (218 ahead / 527 behind; four net changed files). Its frontend diff deletes the existing answer-rating panel and save/load controls, so do not merge or transplant it wholesale. Any desired navigation changes need a narrow current-main rebase preserving answer ratings and newer document/session safeguards.
- PR #1610's validation record shows runner-allocation failures before steps; no test or browser execution is established.


## Manual-capture provenance JSON ambiguity hardening — 2026-11-14

- The read-only manual-capture record validator now rejects duplicate JSON object keys at every nesting depth. Previously, the default decoder silently kept the last value, which could make conflicting permission or provenance fields ambiguous.
- Added a CLI regression covering duplicate top-level and nested keys. The test module is registered in `.github/workflows/tests.yml`.
- Static review only; test execution remains unavailable. No permission, authenticity, currentness, lawyer-review or retrieval-eligibility state changed.


## AI-2 fake billing-provider idempotency — 2026-11-14

- `FakeBillingProvider` now treats a trimmed merchant reference as an idempotency key. An identical retry returns the existing request; reuse with a different amount, normalized currency or metadata fails closed rather than creating a second pending request.
- Added regression contracts for identical retries and conflicting reuse. The tests are registered in the existing workflow through `tests/test_billing_provider.py`; they were not executed because GitHub runner allocation/billing is blocked.
- Direct-main commits: implementation `acdd4a1d89d423a89709ec428ff5563b69d31351`; tests `d8bd4a27638b314fb9e35619a10aa3345ea15590`.
- **Bounded task: 100% implementation.** **Live billing integration: 0%**—no selected/credentialed merchant provider, hosted checkout, signed webhook verification, provider-event idempotency, refunds/chargebacks or settlement reconciliation is implemented. Do not treat the fake provider as payment acceptance evidence. Overall AI-2 and release readiness estimates are unchanged; application remains NOT READY.

## Manual-capture evidence URL policy alignment — 2026-11-14

- The manual-capture provenance validator now rejects URL fragments (including a bare fragment delimiter), empty or non-empty user-info, malformed ports, raw backslashes, control/whitespace characters, and signed/credential query parameters across source, terms and permission-evidence URLs.
- Added focused regressions for fragments, empty user-info, cloud-signed URL parameters and access-token parameters. Static source review only; tests remain unexecuted.
- These checks validate URL shape only; they do not establish that a source grants collection or commercial-reuse rights.


## AI-2 client-profile required-field accessibility — 2026-11-14

- Added a bilingual inline required-name error to new/edit client-profile dialogs. The name input now exposes `aria-describedby` and `aria-invalid` on native/custom validation, focuses on invalid submission, and clears the error state as the user corrects the value. The alert is rendered outside the label so it does not pollute the control's accessible name.
- Added a frontend contract test; the existing Tests workflow already runs `tests/test_frontend_ux_contract.py`. Static inspection confirms the source, test assertion and workflow registration. The test/browser suite was not executed.
- Direct-main commits: UI `d816cfbd01f10f481e96f46a1c1fbb5edd934037`; regression `fceb630dece68e738e62eb5086de2d2bcfccb562`.
- **Bounded implementation task: 100%.** Broader form-error consistency and manual screen-reader/browser acceptance remain open; do not mark the entire accessibility workstream complete.


## AI-2 product-feedback form accessibility — 2026-11-14

- Added persistent bilingual labels for feedback title/details and field-associated inline validation errors for the existing minimum lengths. Invalid controls expose `aria-invalid` and `aria-describedby`; correction clears the state. The category selector retains its explicit accessible name.
- Added frontend contract coverage in the existing UX test module/workflow. Static source assertions confirm labels, error IDs, descriptions, invalid-state transitions and form wiring; no test/browser execution is claimed.
- Direct-main commits: UI `cf4d73c3222b23d2fa83e842c7107644d045ed9a`; regression `becf8009dcbaf10905fe643def90b60395e08433`.
- **Bounded implementation task: 100%.** Remaining dynamic forms, complete bilingual form review and manual accessibility acceptance remain open.


## AI-2 account and invitation form labels — 2026-11-14

- Added persistent bilingual visible labels to the current/new/confirm password controls and the firm-invitation email control. This removes placeholder-only accessible names from these settings forms; the invitation-role selector already had an explicit accessible name.
- Added frontend contract coverage in the existing UX workflow. Static source assertions confirm labels and form wiring; no Python/browser test execution is claimed.
- Direct-main commits: UI `f53e528bc422c296394142e80cad53a43e6787dd`; regression `5852ee0c471ae4f83d7920462d3a8c8518284df9`.
- **Bounded implementation task: 100%.** Broader form semantics and manual screen-reader acceptance remain open.


## AI-2 matter-search document provenance hand-off — 2026-11-14

- Separate-runtime firm-document retrieval now joins each hit to its document under the same document/case/firm keys and returns document/chunk IDs, original filename, stored SHA-256, extraction status, OCR-used state and an original-availability flag. The flag is true only for a ready, non-purged original object in the same firm scope. Corpus and legacy hits do not receive matter-document download metadata.
- Added separate-runtime regressions for the no-original case and the ready-original case, including filename and SHA-256 binding. The existing workflow runs `tests/test_app_separate_database_runtime.py`; no test execution is claimed.
- Updated the source-inspector contract to document the provenance fields and the distinction between UI traceability and server-side download authorization.
- Direct-main commits: backend `889857dffff78d1ec495a764c37178289854f52e`; false-path regression `04c301ed21418f4ca457a8ea90f8c2329e82c252`; ready-original regression `0c176283757306d0250f5826c0e50eea473f8f43`; contract doc `79f1e2eafa44f85228921ab12192855dd134764d`.
- **Bounded implementation task: 100%.** Static review confirms tenant-scoped join predicates, ready/non-purged filtering, output mapping and regression assertions. Runtime query execution, browser hand-off and exact-original download acceptance remain unexecuted. This is a safe backend-only extraction from PR #1610; no PR UI changes were merged or copied.


## AI-2 source-inspector matter hand-off — 2026-11-14

- The source inspector now displays firm-document matter/document/chunk IDs, SHA-256, extraction status, OCR-used state and the backend-reported retained-original state. With valid matter/document IDs and a chunk ID it opens the matter's Documents section, expands the matching review panel and focuses/scrolls to the exact chunk. Without a chunk ID it offers only a matter-level Documents hand-off. Missing documents/chunks, request failures, close actions and manual section/firm/session changes clear the one-shot target.
- Added a frontend contract test in the existing UX test module/workflow. Static assertions confirm metadata rendering, OCR/retention labels, matter-scope gating, action wiring and preservation of the answer-rating panel. No browser or Python test execution is claimed.
- Direct-main commits: UI `044a7f6f0da3f7592c5cbdfaee7f2cb06412bce7`; regression `ffdcd6ed8415baad345dea83f7f39df2411acf7b`; source-inspector contract `ac674467c0110c41114c411d94c4b8dc8e0b47af`.
- **Bounded implementation task: 100%.** Browser hand-off, screen-reader reading order and exact-chunk positioning remain unaccepted. No legal verification status is changed.


- Follow-up source correction: `1714b2a109400807f598cf51aaeeb46fd4cee46f` corrected the generated settings-label element object syntax after static review. This is a source correction only; the inline JavaScript syntax workflow check has not been executed.


- Exact-passage navigation commits: UI `fecfa00d0bf3c84eeb4317dcc82ed7dba3e115c3`, stale-target/failure cleanup `f29a6833d79316b182137ef45f3107a975399de6`, positive-safe-integer chunk-ID validation `d683ea9b57f9086f9dd1a4bd4bef9cd840fc5f4d`, and global-navigation target clearing `81202653f797f1511bc72caca0ba3ca7179f1423`; lifecycle regression contracts `b60f8d5ea6d32bc68bbd306018619815ad9d6369` and `49b6c05c58689c818334e56c91b732e8e2a7687d`; updated inspector contract `71fef4ca4fedbe6e3afc99396adb4f2e415f611d`. Implementation is complete at source level; browser behavior remains unverified.


## AI-2 extracted page-reference caveat — 2026-11-14

- The matter extraction review now displays the recorded extracted page number with an explicit bilingual warning that the page reference has not been independently checked against the original file. The check accepts only a present page value and does not imply page-level verification.
- Added a regression contract in `tests/test_document_classifications.py`, already registered in the existing workflow. Static inspection confirms the condition and both language strings; tests/browser review were not run.
- Direct-main commits: UI `f8aa9a4d406ca92ef19bfe7c1c084f1a74e55c31`; regression `b6afb6de0b337b7db686340c7a8ef43db6e6ba89`.
- **Bounded implementation task: 100%.** Independent page-by-page lawyer verification remains an operational/legal review requirement.


## AI-2 S3 recovery preflight cross-region KMS fix — 2026-11-15

- The separate recovery-archive preflight previously resolved the original-object KMS key using the recovery-archive region's KMS client. When the two configured buckets/keys were in different AWS regions, the original-key lookup could fail and the preflight would reject the configuration even when the keys were correctly distinct.
- The preflight now accepts a separate original-region KMS client; its CLI constructs that client from `COPILOT_S3_REGION`, while archive-key and archive-default-encryption lookups continue through `COPILOT_S3_RECOVERY_REGION`.
- The live synthetic round-trip command now passes its already-created original-region KMS client into the recovery-archive preflight.
- Added a regression with distinct original/recovery regions and canonical key ARNs. Static source inspection only; no repository tests or cloud calls were executed.
- Direct-main commits: preflight `05698a6`, regression `19db7ef`, round-trip caller `3547179`.
- **Bounded implementation task: 100%.** Runtime validation and live AWS acceptance remain open; this change does not establish production readiness.

## AI-2 S3 architecture status documentation alignment — 2026-11-15

- Updated the architecture decision, physical-purge review checklist, tenant-isolation inventory and retention proposal to state accurately that the former single-bucket versioning conflict is resolved in repository code by separate never-versioned original storage and versioned encrypted recovery-archive storage.
- Preserved the outstanding blockers: deployment-owner approval, live bucket/KMS/IAM evidence, enforced no-writer controls, counsel/security-approved retention semantics, witnessed restore/deletion drills and independent review.
- Documentation commits: `9499e03`, `d4de53c`, `c3f09a5`, `e8452a1`.
- **Bounded documentation correction: 100%.** No external acceptance is implied.

## AI-1 evaluation JSONL integrity — 2026-11-15

- Added duplicate-object-key rejection at every nesting depth to `tools/score_arabic_retrieval.py` and `tools/run_legal_eval.py`. Both JSONL loaders now fail closed instead of accepting Python JSON's last-key-wins behavior.
- Added regression coverage for top-level and nested duplicates in `tests/test_score_arabic_retrieval.py` and `tests/test_legal_eval_runner.py`. Both modules are already registered in the Tests workflow.
- Changes are on branch `ai1/reject-duplicate-jsonl-keys-mainline`; test execution remains unavailable. This is source/test implementation, not a test pass, legal review, or retrieval metric.


## AI-2 account-recovery rate-limit privacy hardening — 2026-11-15

- Replaced the unkeyed SHA-256 email/IP recovery identifiers and production login-attempt email/IP identifiers with purpose-separated HMAC-SHA-256 digests. All configured production/staging API middleware IP budgets are also HMAC-pseudonymized while preserving firm scoping; recovery request/consume middleware always HMACs client IPs. A database-only reader cannot test likely email addresses or directly read production login/recovery IP keys without the dedicated secret.
- Added `COPILOT_IDENTITY_RATE_LIMIT_KEY`; runtime login/recovery/API throttling fails closed in production and staging if it is missing, short, placeholder-like, untrimmed, or reused from ADMIN_TOKEN, BACKUP_KEY or MFA_ENCRYPTION_KEY. Production and separate-runtime preflight require an independent secret of at least 32 bytes.
- Updated the production environment template, deployment checklist and tenant-isolation inventory. Added regressions for keyed recovery and login digests, missing-key fail-closed behavior for production login/recovery, and deployment preflight requirements.
- Direct-main commits: app `79a9f3c`, `22fb5bd`, `799b9ed`, `c5d16f3`, `4434b76`, `1b9340a`, and `846a3f1`; login/API throttle tests `6f2fc1d`, `972479f`, `0b6f2e4`, `1dea873`, `a00b92b`, `675ee7b`, `7837453`, `9c4f3be`, and `477d14d`; preflight `d467b40`, `1a92a42`, `636dcff`, `69683c8`, and `ed21b80`, identity tests `d5a9f76`, `44f902b`, `ec525f2`, `a1e0460`, `a83f0e3`, preflight tests `4f08dfa`, `772fce5`, `2942416`, `01d207c`, and `108b06c`, runtime key validation `6cfb3d9`, environment/docs `fefea03`, `215df99`, `eaf70d4`, `ca1e183`, `3827c96`, `8d39c57`, `e9145b2`, `195d321`, `b8df49e`, `64cddba`, `14f1bf0`, `4bb039f`, `8c13644`.
- **Bounded implementation task: 100%.** Static source inspection only; no repository tests or live multi-host rate-limit exercise were run. Production/staging deployment must provision the new independent secret before enabling login, API throttling, or account recovery.
- The deployment preflight now requires the HMAC secret whenever any separate-runtime database profile is configured, not only for production or an explicit strict-release invocation. The default separate-runtime test fixture supplies an independent test-only secret; focused configuration regressions cover missing, weak, padded and reused keys. Commits: preflight `ed21b80`; test fixture `2942416`; regression `01d207c`.


## AI-1 legal JSONL parser coverage — 2026-11-15

- Follow-up hardening extends duplicate-key rejection to `tools/validate_law14_eval_draft.py` and `tools/evaluate_ocr_quality.py`, covering nested as well as top-level objects. The scorer and API runner guards were merged in PR #1621.
- Added corresponding tests in the already workflow-registered Law 14 draft-validator and OCR evaluation test modules. This branch is source/test implementation only; execution remains blocked and no test pass is claimed.

## AI-1 human-review input integrity — 2026-11-15

- `tools/evaluate_legal_answer_reviews.py` now rejects duplicate keys at every nesting depth in review JSONL records and in the private reviewer-registry JSON file. Added regressions for conflicting assessment fields, nested score fields and duplicate registry keys.
- The existing review-evaluation test module is already workflow-registered. Execution remains blocked; this is source implementation only and does not establish reviewer credentials or legal accuracy.

## AI-1 extended JSONL integrity coverage — 2026-11-15

- Extended strict duplicate-key handling to general retrieval-quality evaluation (including its reviewer registry), Arabic OCR evaluation, article-row auditing, and candidate/reference corpus comparison. Regression tests were added to the existing test modules.
- Duplicate-key rows are rejected by evaluation/validation paths or counted as malformed/skipped by evidence-only audit/comparison tools. Test execution remains unavailable; no test pass or legal verification is claimed.

## AI-1 release-gate and draft-input integrity — 2026-11-15

- Hardened `tools/production_release_gate.py` to reject duplicate keys in candidate source documents and reviewer registry JSON. Duplicate candidate records cannot enter the ready-source index; duplicate registry keys block evaluation.
- Hardened `tools/build_legal_draft.py` to reject duplicate keys in structured legal-draft input. Regression tests are committed but unexecuted.


## AI-2 route authentication dependency guard — 2026-11-15

- Added `tools/audit_route_auth.py`, an AST-based inventory of registered FastAPI routes. Every route in `app.py` and the two mounted platform/identity routers must declare `Depends(user)` unless it matches one of 12 exact public endpoints: the public shell, five fixed PWA assets, two token-fragment invitation/recovery pages, login, new-identity invitation acceptance, and the two account-recovery API endpoints.
- The audit fails closed for unprotected routes and for stale public allowlist entries. The focused security regression script now runs the route-auth audit test module and both strict route-to-SQL/route-auth static audits. Added focused synthetic-source tests, current-application inventory coverage, and strict CI workflow registration alongside the route-to-SQL audit.
- Direct-main commits: initial audit `c1b6268`; tests `9edc6c1`; CI `c1a0591`; tenant-isolation documentation `5851648`; mounted-router coverage `13e885c`; synthetic-test mode `c21571b`; current-app regression update `6bc0d99`; fail-closed router discovery `6ea82e6`; router-discovery regressions `c312b36`, and synthetic-import newline correction `675943d`. FastAPI `api_route` default-method correction `11d4fe1` and regression `d13a164`. Focused security matrix integration `de130d0`; deployment-contract regression `839875b`.
- **Bounded implementation task: 100%.** This is a static dependency-presence guard only. It does not establish role-level authorization, case membership, tenant SQL scoping, or route behavior. The test and strict audit commands have not been run due the GitHub billing/runner constraint.
- Follow-up case-membership guard: `tests/test_tenant_route_inventory_coverage.py` now statically requires every `{cid}` route to call `need()` or the reviewed `delete_case()` wrapper. Commit `8ffdb15`; tenant inventory note committed with this status update.
- Follow-up document binding guard: the same module now requires every `{document_id}` route to call `need()` and contain an explicit `firm_id` predicate/binding. Test commit `f34d661`; inventory note committed with this update. Query-based document search/compare predicate regression `e40088d`.
- Query-based document boundary guard: source regression now pins firm/membership predicates for extracted-text search, metadata search, and document-version comparison. Test commit `e40088d`; inventory note committed with this update.
- Firm export defense-in-depth: original-file metadata is filtered by object, document, and case firm IDs; any mis-tagged, orphaned, or cross-firm object row now fails the export with HTTP 503 before a success audit event. A corruption-fixture regression removes the normal DB trigger and verifies fail-closed behavior. Initial filter `1840ea6`; fail-closed validation `4d80fa6`; tests `06e550a`, `1a6c146`, and `276072c`; inventory note `e89ba26`. Added a parallel encrypted-backup regression proving corrupted cross-firm original-object metadata is rejected before a bundle is emitted (`5651a0e`); backup implementation already validates every original-object row against the trusted tenant ID.


## AI-1 acquisition permission input integrity — 2026-11-15

- Hardened `tools/validate_acquisition_readiness.py` to reject duplicate keys in collection manifests and source-permission register JSON. Added CLI regression tests for both input paths.
- This preserves the source-rights fail-closed boundary; it does not grant collection or commercial reuse permission. Tests remain unexecuted.

## AI-1 collection provenance integrity — 2026-11-15

- `tools/collect_legal_documents.py` now parses existing current metadata pointers with the strict duplicate-key hook and refuses to overwrite ambiguous provenance. Added a preservation regression; test unexecuted.

## AI-1 Labour Law evidence-card report integrity — 2026-11-15

- Hardened `tools/report_labour_law_evidence_cards.py` to reject duplicate keys in canonical/supplemental card JSON and manifest JSON. Added regressions for inventory and manifest ambiguity. Tests remain unexecuted.

## AI-1 legal corpus inventory input integrity — 2026-11-15

- `tools/report_legal_corpus_inventory.py` now rejects duplicate keys at every nesting depth in every JSON register it reads. Added regression tests; no corpus status or legal verification is inferred.

## AI-1 legal release-readiness input integrity — 2026-11-15

- Hardened `tools/validate_legal_release_readiness.py` to reject duplicate keys in the canonical permission register and each candidate JSON. Ambiguous candidates cannot be treated as ready; added regression coverage. Tests remain unexecuted.

## AI-1 Phase 2 inventory input integrity — 2026-11-15

- Hardened `tools/validate_phase2_document_inventory.py` with a strict JSON loader. Conflicting duplicate fields cannot override instrument permission, legal status or review-state checks. Added regression tests; unexecuted.

## AI-1 Arabic scorer registry integrity — 2026-11-15

- Completed strict duplicate-key parsing for the Arabic retrieval scorer's reviewer registry and existing metrics report. Added a CLI regression for duplicate reviewer-registry keys; test remains unexecuted.

## AI-1 existing collection sidecar integrity — 2026-11-16

- Hardened `--process-existing` metadata reads with a 1 MiB bounded regular-file read, no-follow open, file identity/change checks, UTF-8 parsing, and duplicate-key rejection. Added duplicate-key and symlink regressions. Tests remain unexecuted.

## AI-1 manual capture sidecar integrity — 2026-11-16

- Hardened `tools/record_manual_capture.py` when reusing existing metadata: bounded 1 MiB regular-file read, no-follow open, inode/change checks and duplicate-key rejection. Added duplicate-key and symlink regressions. Test execution remains blocked.

## AI-1 Labour Law candidate registration input — 2026-11-16

- Candidate registry CLI now uses a bounded 1 MiB regular-file reader with no-follow open, file identity/change checks, UTF-8 validation and duplicate-key rejection before opening the shared legal-corpus connection. Added regression coverage; tests not executed.

## AI-1 evaluation response parsing — 2026-11-16

- `tools/run_legal_eval.py` rejects ambiguous API response JSON at every object depth and returns a safe `RunnerError`; regression coverage added. Tests not executed.

## AI-1 candidate seeder input integrity — 2026-11-16

- `tools/seed_legal_candidates.py` now uses bounded stable-file reads for the candidate catalog and permission register, rejecting symlinks and oversized/changed inputs while retaining duplicate-key rejection. Added regressions; tests not executed.
## AI-2 migration-ledger integrity hardening — 2026-11-16

- Added numbered migration-history immutability migrations to all three profiles: control plane `0024`, firm `0024`, and legal corpus `0004`. Each installs SQLite `BEFORE UPDATE` and `BEFORE DELETE` abort triggers on `schema_migrations`, while allowing new migration rows to be inserted.
- This is delivered through the normal profile migration path, not unversioned startup DDL; existing deployments can roll it out through the control-plane/corpus upgrade and quiesced tenant-fleet migration process. A pre-existing same-name weakened trigger makes the migration fail atomically.
- Added regression coverage for update/delete rejection, idempotent re-entry, refusal of a pre-existing weakened guard, and application of the guards across all three repository profiles. `tests/test_db_migrations.py` and `tests/test_schema_profiles.py` are already registered in the Tests workflow.
- Tenant database preflight now independently reports missing/weakened ledger guards for both the control-plane catalog and each provisioned tenant. Corruption fixtures explicitly remove guards before simulating offline ledger tampering; the normal guarded path remains immutable. `tests/test_tenant_database_preflight.py` is workflow-registered.
- Direct-main commits: migration-runner rollback `e30b576`, regression `8f19050`, profile migrations `89db25f`, `927ac1f`, `d7db063`, documentation `0a181b8`, cross-profile regression `4f10056`, status `f5e8ae4`, blocker register `48a0831`, preflight audit `4e73805`, preflight regressions `7902df9`, preflight docs `87e0d99`. Tests remain unexecuted because GitHub runner allocation/billing is unavailable; this is source implementation, not a test pass.


## AI-2 firm data export audit fail-closed regression — 2026-11-16

- Added a route-level regression that injects a SQLite failure when the firm-data-export success audit event is written. The export must return HTTP 503, must not return an application/zip response, and must not leave a success audit row.
- The existing export implementation builds the archive before writing the success audit, then closes the temporary archive and returns an error if audit persistence fails. The new test pins that security contract.
- Test is in the already workflow-registered separate-database application suite. It is committed but unexecuted; no runtime pass is claimed.


- Added a positive-path firm-export regression as well: the ZIP must contain the firm invitation/membership business records while excluding auth-session, MFA credential and MFA recovery-code files; invitation and membership headers are checked for credential/hash fields. Both export regressions are committed but unexecuted.


- Added a positive-path firm-export integrity regression. It creates a ready original object, exports the firm ZIP, and asserts that the archive contains the exact original bytes at the expected document-scoped path and that the manifest includes the matching path, SHA-256 digest and included status. The test is committed but unexecuted; its method passed standalone AST syntax validation.


## AI-2 grouped primary navigation — 2026-11-16

- Ported the safe information-architecture improvement from draft PR #1610 onto current main without merging its divergent branch. Primary navigation is grouped into Workspace and Firm administration; mobile navigation keeps the groups horizontally scrollable and hides desktop-only group captions.
- All existing destinations remain present. Firm setup remains admin-gated, platform metrics remain platform-admin-gated, and legal corpus/source review remains behind `ME.can_review_legal`. Navigation still clears one-shot document/chunk review targets before switching pages.
- Preserved the current-main answer-rating panel and its save/list/export controls; no answer-rating code was replaced or removed.
- Added a frontend regression contract for route retention, role gates, mobile grouping and answer-rating preservation. Source and test contract are committed directly to main (`5cdf0cb`, `9c14448`).
- Static inspection confirms the expected route entries, role checks and rating panel are present. **The test was not executed** because GitHub Actions runner/billing remains unavailable; no browser, RTL/LTR, responsive or screen-reader acceptance is claimed.


## AI-2 dashboard and document-library hierarchy — 2026-11-16

- The dashboard now places an explicit overdue-work attention panel before its compact activity metrics. It counts overdue tasks and legal deadlines from the existing dashboard payload and links directly to Tasks and Calendar. Duplicate quick-access tiles and dashboard fee/outstanding-fee summary cards were removed; the Finance workspace and navigation entry remain available.
- The global document library keeps its common document-name search visible and moves file type, extraction status, classification and reset controls into a collapsed native `details` disclosure. Existing filter controls and their reset behavior are retained.
- Upload queue results now expose list/list-item semantics and polite live announcements for per-file state updates.
- Added frontend regression contracts for dashboard hierarchy, finance navigation preservation, progressive document filters and upload queue announcements. Direct-main commits: dashboard `2cb3a06`, tests `b0cf5f1`; document/upload UI `3114eff`, tests `e4a59f2`.
- Static inspection only. Tests, browser interaction, Arabic RTL/English LTR, mobile reflow, keyboard and screen-reader acceptance remain unexecuted because GitHub Actions runner/billing is unavailable.


- Added a multi-firm membership-suspension regression. It logs a member into Firm A, suspends only that membership from the Firm A administrator session, then verifies the member can recover from the stale Firm A cookie by switching to still-active Firm B, while Firm A remains inaccessible and the Firm B membership remains active. The test is committed but unexecuted.


## AI-2 matter workspace navigation and document review safeguards — 2026-11-16

- Matter detail navigation now groups all 12 existing tabs into Overview, Work, Documents & research, Finance, and Team & activity. Existing tab IDs and renderers remain intact; the selected group exposes its relevant sub-pages. Section controls use native buttons with `aria-pressed`/`aria-current`, visible focus and narrow-screen horizontal scrolling.
- The matter context strip keeps client, status, case number/year, court, circuit, stage and task progress visible while switching sections.
- Matter-document review now shows OCR and partial-page extraction cautions using the existing extraction metadata. Page display and reviewer prefill accept both `page` and `page_number`.
- The original-download control is displayed only when the case-detail API explicitly reports `original_available=true` (or serialized `1`); otherwise the UI states that the original is unavailable. The existing server endpoint remains the authorization/integrity boundary. Download filenames are sanitized in the UI.
- Added frontend regression contracts for all 12 tab destinations, grouped navigation/context, retention-aware downloads and OCR/page-reference warnings. Direct-main commits: matter UI `9c97603`, tests `020ec75`; review safeguards UI `720b2a8`, tests `1a655f8`.
- Static inspection only. Tests and browser/RTL/LTR/keyboard/screen-reader acceptance remain unexecuted under the GitHub runner/billing restriction.


## AI-2 matter Ask legal-source guidance — 2026-11-16

- Added the same verified-source scope and abstention explanation to matter-level Ask that is already shown in Legal Research. It explains that the default scope searches verified legal text only, abstains when provenance/review requirements are unmet, and distinguishes source-catalog metadata from matter-document search.
- The guidance is informational only; no retrieval scope, answer gate, legal-source trust tier or authorization behavior was changed.
- Added a frontend regression contract. Direct-main UI/test commits: `6bd9e91`, `9a1da54`. Static inspection only; tests and browser acceptance remain unexecuted.


## AI-2 purge authorization validation ordering — 2026-11-16

- Moved positive-integer validation for firm and operator IDs to the start of `purge_approved_requests`, before S3 target authorization and acceptance-manifest inspection. Malformed identifiers now fail before storage-target checks are performed.
- Direct-main implementation commit: `b10645f`. No repository test module or GitHub Actions job was executed; this is a bounded source hardening change, not independent acceptance.


## AI-2 expired-session browser cleanup — 2026-11-16

- Added a shared auth-cookie cleanup helper and invoke it when separate-runtime or legacy authentication rejects a missing, expired, or inactive session. The cleanup clears the session, CSRF, and selected-firm cookies; explicit logout uses the same helper.
- Extended the separate-database expired-session regression to assert all three browser cookies are cleared and the expired token hash is removed from the control-plane session table.
- Direct-main commits: application `c82cbb2`, regression `3ff45f5`. Regression is committed but unexecuted because GitHub Actions billing/runner availability remains blocked; no browser test is claimed.


## AI-2 execution checkpoint — 2026-11-16 15:37 +02:00

- Additional bounded implementation: purge firm/operator identifiers are validated before S3 target/acceptance inspection (`b10645f`); expired/inactive session rejection clears session, CSRF and firm-selection cookies in both runtime modes, with a committed separate-runtime regression (`c82cbb2`, `3ff45f5`).
- Current workstream estimates: tenant isolation/access control 84%; authentication/administration 85%; case management 90%; document processing/security 99%; backup/release readiness 40%. AI-2 overall remains approximately 72.7%; whole-project estimate remains approximately 72%. These are engineering estimates only and do not represent executed tests or security acceptance.
- Two bounded implementation tasks completed in this execution slice; zero repository test modules executed; zero PRs merged in this slice. Five PRs remain open at this checkpoint: four dependency updates and draft UI PR #1610. Dependency PR diffs/lock regeneration were not independently reviewed in this slice; #1610 remains unsuitable for wholesale merge. No safe merge was established.
- GitHub Actions billing/runner allocation remains an external blocker. Local repository checkout and full test execution remain unavailable. Pilot/production decision remains **NOT READY**.


## AI-2 tenant database open-race hardening and dependency maintenance — 2026-11-16

- The tenant SQLite router now revalidates the database inode, database permissions, and all SQLite sidecars after SQLite opens the file and before caching the connection. It rejects a database replacement, permission change, sidecar symlink/non-regular file, or permissive sidecar discovered in that window, and closes the just-opened connection on failure.
- Added a POSIX regression that changes the tenant database mode during the mocked SQLite open and asserts the router rejects the connection and closes the handle. Source commit: `0d9925f`; regression commit: `09a8506`.
- Updated FastAPI from 0.162.0 to 0.162.5 and boto3 lower bound from 1.43.123 to 1.44.2 in one direct-main dependency commit (`f8c8023`). Their one-line Dependabot PRs #1642 and #1643 were closed as superseded, not merged. No dependency installation or integration tests were run.
- PR #1644 (pypdf 7.0.1 major upgrade) and #1645 (Playwright 1.65.1) remain open and unmerged; their PR metadata reported non-mergeable. pypdf major compatibility and browser runtime validation remain outstanding. Draft PR #1610 remains unmerged.
- Validation: source and regression were reviewed statically only. No repository test module, dependency install, browser test, or GitHub Actions job was executed. The GitHub billing/runner issue remains a blocker for hosted checks; local checkout is still unavailable.
- Current engineering estimates: tenant isolation/access control 84.5%; authentication/administration 85%; case management 90%; document processing/security 99%; backup/release readiness 40%; AI-2 overall approximately 72.8%; whole project approximately 72%. These are estimates, not test pass rates or acceptance evidence.
- Execution-slice totals: 1 bounded tenant-router source hardening change, 1 regression added, 2 dependency pins updated, 2 superseded PRs closed, 0 PRs merged, 0 repository test modules executed. Remaining open PRs: #1610, #1644, #1645. Pilot/production remains **NOT READY**.


## Dependency lock consistency correction — 2026-11-16

- Reverted the direct FastAPI 0.162.5 and boto3 >=1.44.2 requirement edits in commit `ea88d36`: the checked-in `requirements-py312.lock` still pins FastAPI 0.162.0 and boto3/botocore 1.43.123, so the direct changes would make the lock-drift gate fail and boto3's lock pin would not satisfy the new lower bound.
- PRs #1642 and #1643 remain closed; GitHub rejected reopening them because their Dependabot branches had been deleted. They were not merged and no dependency upgrade is currently applied. A new dependency update must regenerate the hash lock with the pinned Python 3.12 pip-tools resolver before it is eligible for review.
- Corrected execution totals: tenant router source hardening 1; regression added 1; dependency upgrades retained 0; PRs merged 0; PRs closed as superseded 2; repository test modules executed 0. Open PRs remain #1610, #1644 and #1645.
- Estimates remain tenant isolation/access control 84.5%, authentication/administration 85%, case management 90%, document processing/security 99%, backup/release readiness 40%, AI-2 approximately 72.8%, whole project approximately 72%. No test pass, dependency lock validation, or pilot readiness is claimed.


## AI-2 tenant path substitution race closure — 2026-11-16

- Extended post-open tenant storage revalidation to reject the database path itself becoming a symlink during SQLite open, even when the symlink resolves to the same inode captured before open. Source commit: `510451f`.
- Added a POSIX regression that replaces the database path with a symlink during the mocked open and asserts the newly opened handle is closed and never cached. Test commit: `ccdb445`.
- Static review only; neither new tenant-router regression nor any repository test module has been executed. Tenant isolation estimate remains 84.5% pending runtime evidence; other workstream and overall estimates remain unchanged. Open PRs: #1610, #1644, #1645; 0 PRs merged.


- Additional isolated Python filesystem reproductions passed for both new race conditions: (1) replacing the open database pathname with a symlink to the same inode is detectable via `Path.is_symlink()` even though device/inode identity is unchanged; (2) changing database permissions to `0644` during the open window is visible to the post-open mode check. These were small harnesses of the filesystem conditions, **not executions of `tests/test_tenant_storage.py` or the repository test suite**.


## AI-2 backup/restore root-path safety — 2026-11-16

- The witnessed backup/restore drill now rejects filesystem root as either BACKUP_DIR or RESTORE_PARENT before creating a bundle or restore target. This closes a path-overlap edge case where the string-prefix check could miss `/` because the normalized root plus slash becomes `//`. Source commit: `a19ff62`.
- Added a regression covering both root positions in `tests/test_backup_restore_drill_paths.py`. Test commit: `5f4ddc8`.
- An isolated shell harness exercised both root cases and an ordinary non-root pair: both root cases were rejected and the ordinary pair remained eligible. This is not execution of the repository test module. Backup/release estimate remains 40% because full encrypted backup/restore, recovery and witness acceptance remain outstanding.


- Follow-up: after physical overlap validation, the drill now replaces the caller-supplied backup and restore directory variables with their canonical physical paths before invoking backup/restore commands. This prevents the write phase from switching back to a symlink-containing alias. Source commit: `97f398a`. No repository test module was executed.


## Repository PR state refresh — 2026-11-16

- PR #1651 (`Serve the missing logo asset and diagnose Legal Research 404s`) was merged on GitHub as `11c1d252720ac2b5bcb0e2ed68eaf14f33afd93b` after the earlier inspection. The change adds both icon URL routes and bounded method/status/path diagnostics for Legal Research API failures. The PR's regression contract is committed but has not been executed here; no browser or route-runtime acceptance is claimed.
- Current open PRs are #1610 (draft workspace simplification) and #1644 (pypdf 7.1.0 major upgrade). PR #1645 (Playwright 1.65.1) was subsequently merged on GitHub as `5f568522b4766ae226fc0e465d625a0934ebc3b8`; this execution did not merge it. PRs #1642/#1643 remain closed and not merged; dependency pins remain aligned with the checked-in hash lock.
- Current execution slice: tenant database open/symlink race hardening (1 source change series, 2 regression contracts), backup/restore root and canonical-path hardening (1 source change series, 1 regression), isolated filesystem/shell harnesses passed, 0 repository test modules executed. PR #1651 was merged externally; no PR was merged by this execution. Pilot/production remains **NOT READY**.


## AI-2 purge CLI authority validation — 2026-11-16

- Both local and S3 purge command-line entry points now reject non-positive firm and operator IDs immediately after argument parsing, before environment/acceptance checks, database access, offboarding inspection or AWS client creation. This complements the existing function-boundary validation.
- Added one regression covering both CLI entry points and asserting argparse exits before environment validation. Source commits: local `6f13239`, S3 `3a602fd`; regression commit: `491168f`.
- Static inspection only; the purge test module has not been executed. No purge was performed.


## AI-2 database runtime authority input validation — 2026-11-16

- `DatabaseRuntime.create_firm_membership` now rejects boolean, non-integer, zero and negative user/firm IDs, validates optional creator IDs the same way, and rejects non-string roles before opening a control-plane transaction.
- `create_initial_firm_owner` now rejects invalid firm IDs and non-string/empty password hashes before querying or writing. This prevents Python booleans being accepted as integer firm identifiers and avoids storing a non-string bootstrap credential value.
- Added runtime regressions for invalid ID shapes, creator IDs, role types, and password-hash types. Source commits: `0fe6c49`, `c50a12e`; regression commits: `3c55fae`, `96a22e4`.
- Static review only; `tests/test_database_runtime.py` remains unexecuted. No identity or membership records were created in the repository.


- An isolated Python ID-shape harness confirmed the same validation predicate rejects `0`, `-1`, `True`, a numeric string and `None`, while accepting a positive integer. This validates the predicate only; the repository runtime regression was not executed.


## Consolidated AI-2 execution checkpoint — 2026-11-16

| Workstream | Current estimate |
|---|---:|
| Tenant isolation / access control | 84.5% |
| Authentication / firm administration | 85% |
| Case management | 90% |
| Document processing / security | 99% |
| Backup / release readiness | 40% |
| AI-2 overall | 72.8% |
| Whole project | 72% |

These are engineering estimates, not acceptance rates. This slice committed tenant database post-open inode/permission/sidecar checks and symlink-race rejection, CLI and runtime validation for purge/firm authority identifiers, stricter initial-owner credential typing, and backup/restore filesystem-root and canonical-path protections. Regression contracts were added for each area. Four isolated predicate/filesystem/shell harnesses passed; **zero repository test modules were executed** and no GitHub Actions jobs ran.

- Task accounting for this slice: 6 bounded source hardening edits across 4 workstreams; 5 regression-test additions/extensions; 4 isolated harnesses passed; 0 repository test modules run; 0 PRs merged by this execution.
- PR #1651 was merged externally as `11c1d25`. Current open PRs: #1610 (draft), #1644 (pypdf 7.1.0), #1645 (Playwright 1.65.1). All three currently report non-mergeable. PRs #1642/#1643 remain closed and unmerged; their direct requirement edits were reverted because the Python 3.12 hash lock was not regenerated.
- No hosted CI, dependency installation, browser acceptance, encrypted restore drill, live S3/KMS validation, or witnessed recovery rehearsal has been completed. GitHub billing/runner allocation and lack of local checkout remain blockers. The application is **NOT READY** for a law-firm pilot or production.


## AI-2 request-time catalog write isolation — 2026-11-16

- Tenant routing now receives a dedicated read-only control-plane catalog connection (`mode=ro`, `PRAGMA query_only=ON`, foreign keys verified) instead of the writable catalog connection used by firm provisioning. The router only resolves trusted firm-to-database mappings; it has no need to mutate the control plane.
- Added a runtime regression that verifies both pragmas and proves an INSERT is rejected without creating a row. Source commit: `36579f5`; regression commit: `97b7b24`.
- An isolated SQLite harness confirmed that read-only URI plus query-only rejects writes while foreign-key enforcement remains enabled. This is not execution of `tests/test_database_runtime.py`.


## Latest AI-2 checkpoint — 2026-11-16

| Workstream | Completion estimate |
|---|---:|
| Tenant isolation / access control | 84.7% |
| Authentication / firm administration | 85.2% |
| Case management | 90% |
| Document processing / security | 99% |
| Backup / release readiness | 40.2% |
| AI-2 overall | 72.9% |
| Whole project | 72.1% |

Updated estimates reflect source implementation only; regression execution and external acceptance remain open. In this execution, five implementation files were hardened across tenant routing, runtime authority inputs, purge CLI boundaries, and backup/restore paths; six regression methods were added or extended; five isolated Python/filesystem/shell harnesses passed. No repository test module or GitHub Actions job ran. No production purge, live AWS action, or restore drill was performed.

- Remaining open PRs: #1610 (draft; divergent UI work), #1644 (pypdf 7.1.0 major version; lock regeneration/compatibility not validated), #1645 (Playwright 1.65.1; browser runtime not validated). All report non-mergeable. #1651 merged externally; no PR merged by this execution. #1642/#1643 are closed, unmerged, and their requirement changes were reverted.
- Blockers: GitHub billing/runner allocation; no local checkout; Python 3.12 hash-lock regeneration and clean dependency install; complete test suite; browser/RTL/LTR/accessibility acceptance; witnessed encrypted backup/restore and operational sign-off; live S3/KMS and independent security review. Pilot/production remains **NOT READY**.


## AI-2 shared database profile open-race hardening — 2026-11-16

- Cached control-plane and legal-corpus connections now rerun the complete profile storage validation after SQLite opens the file, before retaining the handle. This catches symlink substitution and permission/sidecar changes in the open window, in addition to the existing device/inode comparison.
- Added a POSIX control-plane regression that replaces the database path with a symlink to the same inode during the mocked open and asserts the new connection is closed rather than cached. Source commit: `4953fa5`; regression commit: `2c25160`.
- Static review only; the database runtime regression module remains unexecuted.


- Registered both `test_database_runtime.py` and `test_tenant_storage.py` in the focused security regression matrix, so the new profile/catalog and tenant-router regressions are part of the operator-run security gate. Script commit: `dfb2661`. The matrix itself has not been executed.


- The fresh writable provisioning catalog connection and the read-only request-time router catalog connection now both revalidate the control-plane file/sidecars and compare device/inode after SQLite opens it. This closes the same open-window substitution gap at both catalog entry points. Source commit: `f78e299`; added read-only router-catalog symlink-race regression: `624e9b8`.


## Latest checkpoint refresh — 2026-11-16

- Additional shared-profile work: request-time router catalog reads are read-only; both writable provisioning and read-only routing catalog connections revalidate the control-plane storage boundary after SQLite open; cached control/corpus connections now repeat profile/sidecar checks after open. Regression coverage includes a same-inode symlink substitution on the shared control-plane path.
- Current slice totals, corrected: 6 implementation files changed across tenant storage, shared database runtime, purge CLI, backup/restore, and security-matrix registration; 8 regression methods added/extended; 5 isolated harnesses passed; 0 repository test modules executed; 0 PRs merged by this execution.
- Current estimates remain tenant isolation/access control 84.7%, authentication/firm administration 85.2%, case management 90%, document processing/security 99%, backup/release readiness 40.2%, AI-2 72.9%, whole project 72.1%. These are not test or acceptance percentages.
- Current open PRs remain #1610, #1644 and #1645, all non-mergeable. #1651 merged externally. Dependency lock remains aligned to original requirements; no new dependency version was retained. GitHub billing/runner, local checkout, dependency installation/lock regeneration, repository tests, browser acceptance, S3/KMS and witnessed recovery remain blockers. Pilot/production: **NOT READY**.


## AI-2 original-document object finalization race — 2026-11-16

- Local private object finalization now checks the staged file's device/inode and regular-file type before linking, then verifies both the published destination and remaining staged path still reference that exact regular inode. If a staged path is swapped for a symlink or another file during linking, the published destination is removed and finalization fails closed.
- Added a POSIX regression that replaces the staged path with a symlink immediately before the hard-link operation and asserts no final object is published and the outside target bytes remain unchanged.
- Isolated filesystem reproduction passed: substituted symlink was not published; final path remained absent; outside bytes were unchanged. This is not execution of `tests/test_original_file_storage.py`.
- Source commit: `a2b126c`; regression commit: `1a93620`. Repository test modules executed in this slice: 0.


## AI-2 restore destination boundary hardening — 2026-11-16

- Both the public restore entry point and the internal verified-byte restore path now share one destination validator. It rejects filesystem-root parents, resolves the parent directory before use, and rechecks that the canonical destination does not already exist. This prevents the restore API from accepting a root-level target merely because the shell drill wrapper rejects it.
- Added a regression proving root-parent rejection occurs before attempting to read the supplied backup file and creates no destination.
- Isolated path-validation harness passed for a normal temporary parent and a filesystem-root parent. This is not execution of `tests/test_database_backup_bundle.py`.
- Source commit: `664008b`; regression commit: `c28e4db`. Repository test modules executed: 0.


## AI-2 recovery locator input hardening — 2026-11-16

- S3 recovery archive download now reads its locator JSON using a bounded (16 KiB), non-blocking, no-follow file descriptor; it verifies the opened descriptor is a regular file and parses only the bytes read from that descriptor. This removes the previous symlink-check/stat/read_text path race and rejects FIFOs/devices before parsing.
- Added valid-object, oversized-file, non-object JSON, and symlink regression cases in `tests/test_manage_recovery_locator.py`; registered the module in the security regression matrix.
- Source commit: `85f51e1`; test commit: `8e135cff`; matrix commit: `778555d`. No repository test module executed.


- The focused security matrix now explicitly includes `test_original_file_storage.py` (including the staged-object symlink substitution regression) and `test_backup_restore_safety.py` in addition to the bundle and recovery-locator modules. Matrix registration commit: `c1d2ff6`. No matrix execution is claimed.


- An isolated reproduction of the exact recovery-locator read contract passed the valid-object case and rejected oversized and symlink inputs. This remains a harness, not execution of the new test module.


## Consolidated execution checkpoint — 2026-11-16 (continued)

| Workstream | Completion estimate |
|---|---:|
| Tenant isolation / access control | 84.7% |
| Authentication / firm administration | 85.2% |
| Case management | 90% |
| Document processing / security | 99.1% |
| Backup / release readiness | 40.5% |
| AI-2 overall | 73.0% |
| Whole project | 72.2% |

Additional completed source work in this continuation:
- Local original-file finalization verifies the exact staged inode before and after no-follow hard-link publication; staged-path substitution cannot leave a finalized symlink.
- Both public and internal encrypted-bundle restore paths reject filesystem-root parents and canonicalize/recheck the destination parent.
- S3 recovery locator JSON is read from a bounded 16 KiB no-follow descriptor and must be a regular file and JSON object.
- Registered local original-object storage, backup/restore safety, and recovery-locator regressions in the focused security matrix.

Execution evidence: 3 source files hardened in this continuation; 3 regression groups added; 3 isolated filesystem/path/locator harnesses passed; 0 repository test modules executed; 0 CI jobs executed; 0 PRs merged by this execution. Latest source commits include `a2b126c`, `664008b`, and `85f51e1`; test commits include `1a93620`, `c28e4db`, and `8e135cff`; matrix updates `778555d` and `c1d2ff6`.

PR review: #1644 changes only `requirements.txt` to pypdf 7.1.0, but the hash lock is not regenerated and the PR is non-mergeable; leave unmerged. #1645 changes only the browser Playwright pin and is non-mergeable; browser install/runtime acceptance is absent. #1610 remains draft and non-mergeable; its patch touches retrieval/application behaviour and frontend/tests and is not safe for wholesale merge. No PR was force-merged.

Remaining blockers: GitHub billing/runner allocation, no local checkout, no actual repository test execution, no lock regeneration/install, no browser acceptance, no witnessed encrypted restore, and no live S3/KMS validation. Source implementation is continuing; acceptance remains blocked. Pilot/production: **NOT READY**.


## AI-2 recovery-download and backup-object preflight hardening — 2026-11-16

- Encrypted S3 recovery downloads now validate locator structure and the local destination (new file, existing non-symlink directory, canonical parent) before contacting S3 or KMS. The locator's configured KMS ARN is checked after the KMS key is resolved and before the exact-version object request. This avoids cloud reads for malformed manifests or unsafe local targets.
- Added regressions proving malformed locator keys and pre-existing destinations are rejected before versioning, KMS, or object-head calls; existing destination bytes must remain unchanged. Source commits: `ef47ed7`, `843fd3d`; test commit: `df4ae60`.
- Local original-object backup now opens each source once with no-follow/non-blocking flags, verifies the opened descriptor is the same regular inode inspected before open, streams bytes into an exclusive mode-0600 target while hashing, and rejects size/digest drift before accepting the backup copy. This removes the previous separate path-based stat/hash/copy sequence and its replacement window.
- Added direct regressions for verified descriptor copying and symlink substitution at open time, including preservation of outside bytes. Source commit: `bd40c3a`; test commit: `083fb3c`.
- An isolated descriptor harness passed for a regular-file read and rejected a symlink without changing the outside target. This is not execution of either repository test module.
- The focused security matrix already includes `test_database_backup_bundle.py` and `test_database_backup_archive.py`; no matrix change was needed.
- Validation accounting for this slice: 2 implementation files hardened; 2 regression modules extended with 4 new tests; 1 isolated descriptor harness passed; 0 repository test modules executed; 0 Actions jobs executed; 0 PRs merged.
- Updated engineering estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 41%; AI-2 overall 73.2%; whole project 72.3%. These are source-completion estimates, not test pass rates or operational acceptance.
- Remaining blockers are unchanged: no local checkout or runnable repository test environment, GitHub billing/runner issue, no lockfile regeneration/dependency install, no browser acceptance, no live S3/KMS verification, and no witnessed encrypted restore. Pilot/production remains **NOT READY**.


## AI-2 backup object stream and recovery preflight follow-up — 2026-11-16

- Extended local backup-object protection to S3-backed originals: metadata SHA-256 and byte size must be valid typed values before store access; the streamed copy stops immediately if it exceeds the recorded size or archive cap, hashes the bytes actually copied, and fsyncs the exclusive mode-0600 destination before acceptance. This supplements the store's presence/verification checks with an independent copy-time integrity check.
- Added a regression using a fake S3 object stream to prove overlong data is rejected and no backup copy remains, plus malformed byte-size metadata is rejected before object-store calls. Source commit: `9c8f6ef`; test commit: `980a496`.
- The local original-object descriptor-copy regressions and recovery-download preflight regressions remain committed in the focused security test modules. All are statically reviewed only; none of the repository test modules has run.
- Cumulative work in this continuation: 3 source hardening commits across 2 implementation files; 5 new regression tests across 2 test modules; 1 isolated descriptor/symlink harness passed; 0 repository test modules executed; 0 hosted Actions jobs executed; 0 PRs merged.
- Updated estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 41.5%; AI-2 overall 73.4%; whole project 72.4%. Estimates measure implementation progress only; operational validation remains outstanding.
- No safe open PR became mergeable through this work. Dependency lock and browser validation remain unresolved; no force merge or bypass was attempted. GitHub billing/runner and missing local checkout still prevent repository test execution. Live S3/KMS verification and witnessed restore remain outstanding. Pilot/production: **NOT READY**.


- Follow-up static review of the S3 object-copy failure path found a descriptor-cleanup edge case if wrapping the newly created output descriptor failed. The copy now transfers descriptor ownership explicitly, closes any descriptor not transferred, removes partial output on failure, and normalizes filesystem/type/overflow errors to the backup-domain exception. Source commit: `9b9ecb7`. This is a defensive cleanup refinement; no additional test execution is claimed.


## AI-2 backup invocation authority validation — 2026-11-16

- `create_backup_bundle()` now requires `quiesced is True` rather than accepting any truthy value. A string such as `"false"` or integer `1` can no longer accidentally assert that application writes have been paused.
- The backup retention `keep` argument now rejects booleans, floats, strings and non-positive values; only a positive integer is accepted before filesystem or database work.
- Added regression coverage for false-like and truthy non-boolean quiescence values and malformed retention counts. Source commit: `f101d24`; test commit: `f4d4d7e`.
- The regression is in the already registered `test_database_backup_bundle.py` module. Static review only; repository test execution remains blocked.


## AI-2 original-object inventory and backup assertion hardening — 2026-11-16

- Local original-object inventory now rejects dangling symlink roots before treating them as absent. On POSIX, it inventories through no-follow directory descriptors, checks each firm namespace is the same real directory opened after inspection, and uses no-follow stat calls for object entries. This closes root/namespace substitution windows in the inventory pass; the non-POSIX fallback retains explicit per-entry symlink checks.
- Added regression coverage for dangling root symlinks and symlinked firm namespaces. Source commit: c23aa42; test commit: 63b1e79.
- An isolated directory-descriptor harness passed for regular root/namespace/object traversal and rejected a dangling symlink root. It is not execution of the repository test module.
- The same continuation also made backup quiescence an exact boolean assertion and validated retention count types before work begins (source f101d24, tests f4d4d7e).
- Updated engineering estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 42.1%; AI-2 overall 73.7%; whole project 72.6%. These estimates reflect code implementation only.
- Cumulative continuation accounting: 4 source hardening commits across 2 implementation files; 7 regression cases added across 2 test modules; 2 isolated filesystem/descriptor harnesses passed; 0 repository test modules executed; 0 Actions jobs executed; 0 PRs merged. The relevant backup/recovery test modules are already registered in the security regression matrix.
- Blockers remain: hosted CI billing/runner allocation, no local checkout, no repository test execution, no dependency lock regeneration/install, no browser acceptance, no live S3/KMS verification, and no witnessed restore. Pilot/production remains NOT READY.


## AI-2 S3 backup inventory response validation — 2026-11-16

- S3 object inventory now fails closed on malformed provider responses: response and Contents must have the expected mapping/list shapes, every entry must be a mapping with a string key under the originals prefix, and IsTruncated must be an explicit boolean. Missing, malformed, or repeated continuation tokens are rejected rather than silently treating an incomplete inventory as complete.
- Added regressions for non-string keys, non-object entries, and omitted truncation state. Source commit: e89ac58; test commit: cd2142a.
- Existing repeated-token and inventory namespace tests remain in the same registered S3 storage module. Static review only; no repository test module or hosted job ran.
- Updated estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 42.4%; AI-2 overall 73.9%; whole project 72.7%. Source progress only; pilot/production acceptance remains incomplete.
- Additional work in this slice: 1 S3 inventory implementation change; 2 regression methods; 0 repository tests executed; 0 Actions jobs executed; 0 PRs merged. No safe PR is currently mergeable; #1610 remains draft and #1644/#1645 remain dependency/runtime changes without lock/browser acceptance.


## AI-2 backup destination side-effect prevention — 2026-11-16

- Backup output paths are now physically resolved and checked against tenant/object storage roots before any output directory is created. Previously, a new output directory reached through a symlinked parent could be created inside protected tenant storage and only then rejected. The overlap check now runs first; directory creation follows only after the canonical destination is accepted.
- Added a regression using a symlinked parent alias into tenant storage and asserting the rejected destination directory is never created. Source commit: 000998d; test commit: 2890bd2.
- Static review only; the registered backup bundle test module remains unexecuted. Updated estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 42.8%; AI-2 overall 74.1%; whole project 72.9%. These are implementation estimates, not test/acceptance rates.


## AI-2 local backup namespace descriptor anchoring — 2026-11-16

- Local original-object backup now opens the configured object root and firm namespace as no-follow directory descriptors, verifies the opened namespace device/inode against its no-follow directory entry, and opens each object relative to that pinned namespace descriptor. Replacing the namespace path with a symlink after it is opened cannot redirect the backup read to an outside directory.
- Retained a guarded path-based fallback for platforms without directory-relative open support; the focused POSIX regression skips only when that primitive is unavailable.
- Added a regression that renames the opened namespace and replaces its old pathname with a symlink to an outside directory, then verifies the copied bytes still come from the already-opened namespace. Source commits: 5d1ab80, c8f0541; test commits: f9d4e15, 05c7a77.
- An isolated namespace-dirfd harness passed: the path swap did not redirect the open and outside bytes remained unchanged. This is not execution of the repository test module.
- Updated estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 43.3%; AI-2 overall 74.4%; whole project 73.1%. Implementation estimates only.


## AI-2 recovery locator JSON ambiguity rejection — 2026-11-16

- Recovery locator parsing now rejects duplicate JSON object keys at every nesting depth using an object-pairs hook. Previously, the JSON parser silently retained the last duplicate value, allowing a locator file to contain conflicting bucket/version/KMS fields without an explicit parse failure.
- Added a regression for duplicate nested keys. Source commit: 8c150c8; test commit: 11e7f86. The recovery-locator module is already registered in the focused security matrix.
- Static review only; no repository test module or Actions job ran. Updated estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 43.6%; AI-2 overall 74.6%; whole project 73.3%. Implementation estimates only; recovery acceptance remains outstanding.

- A separate isolated Python parser harness accepted a valid object and rejected a nested duplicate key under the same object-pairs-hook contract. This does not count as execution of tests/test_manage_recovery_locator.py.


## AI-2 bounded S3 inventory pagination — 2026-11-16

- Added a hard page ceiling to S3 originals inventory pagination. Repeated-token detection already rejected a stuck cursor; the new bound also stops a provider that returns a fresh token forever, preventing unbounded inventory loops and memory growth. The limit is 10,000 pages and fails closed when exceeded.
- Added a regression with unique continuation tokens proving the inventory stops exactly at the configured page ceiling. Source commit: 0f5fe1f; test commit: 6ae6445.
- The S3 storage module is already registered in the focused security regression matrix. Static review only; no repository test or CI job ran. Updated estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 43.8%; AI-2 overall 74.8%; whole project 73.5%.


## AI-2 backup inventory and exact-version recovery download hardening — 2026-11-16

- Local original-object inventory now rejects dangling root symlinks before treating a missing path as an empty store. On POSIX it pins the object-root and firm namespace directories with no-follow descriptors, verifies namespace inode identity, and inventories children using descriptor-relative no-follow metadata. Added regressions for dangling root and namespace symlinks. Source commit: `c23aa42`; test commit: `63b1e79`.
- Exact-version S3 recovery downloads now pin the already-validated destination directory with a no-follow directory descriptor, verify its device/inode, create the target exclusively relative to that descriptor, and remove partial output relative to the same pinned directory on failure. A final path identity check prevents reporting success if the destination directory was renamed/replaced during streaming.
- Added a regression that swaps the destination directory for a symlink while the S3 body is being read; the operation must fail, must not write into the symlink target, and must remove the partial file from the originally opened directory. Source commits: `0247668`, `aa00c3d`; test commit: `c7930c5`.
- Both test modules are already included in the focused security matrix. Static source/test review only: 0 repository test modules executed, 0 Actions jobs executed. No CI result is implied.
- Current estimates (implementation, not acceptance): tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 44.5%; AI-2 overall 75%; whole project 73.7%.
- Remaining blockers: GitHub billing/runner issue; no local checkout or dependency environment; no repository test execution; no live S3/KMS verification; no witnessed restore or browser acceptance. I am not blocked from further source-level work, but pilot/production remains **NOT READY**.


- Portability refinement: the descriptor-relative recovery-download path is selected only when the runtime advertises `dir_fd` support for `os.open`. Other platforms retain exclusive/no-follow file creation where available and verify parent identity before reporting success. This avoids making the recovery download API unconditionally depend on POSIX directory-relative open support. Source commit: `2741b48`.


- Final static checkpoint for this continuation: verified the recovery-download source contains the stat dependency, the runtime dir_fd capability guard, final parent identity verification and descriptor-relative cleanup; verified both backup test modules remain registered in scripts/security_regression_check.sh. This is source inspection only, not a test run.
- Continuation totals since the previous status checkpoint: 4 implementation commits touching database_backup.py and database_backup_archive.py, 3 regression modules updated across the slice (backup bundle, archive transport, plus existing inventory tests), 6 regression cases added/extended, and 0 repository test modules / 0 Actions jobs executed. No PR was merged.
- Backup/release readiness estimate revised to 44.8%; AI-2 overall 75.1%; whole project 73.8%. Other workstream estimates remain tenant isolation/access control 84.7%, authentication/firm administration 85.2%, case management 90%, and document processing/security 99.1%.


## AI-2 encrypted recovery multipart upload source-size binding — 2026-11-16

- Multipart recovery uploads now count bytes read from the already-open, previously hashed source descriptor. A source that grows beyond the verified size or shrinks before multipart completion is rejected before completion; the incomplete multipart upload is aborted by the existing failure path.
- Added a regression that appends bytes to the source immediately after the initial digest/size pass, forces the multipart path, and asserts rejection plus multipart abort with no incomplete upload retained. Source commit: 1124d7e; test commit: 9f2875e.
- This closes a size-binding gap for multipart transfer. The single-put path still performs exact-version persisted-byte verification after upload, so a concurrent source mutation cannot be accepted as a valid locator.
- Static review only: 0 repository test modules executed and 0 Actions jobs executed. Recovery archive test module remains registered in the security matrix.
- Updated estimates: backup/release readiness 45%; AI-2 overall 75.2%; whole project 73.9%. Remaining external acceptance blockers are unchanged; pilot/production remains NOT READY.


## AI-2 encrypted backup manifest ambiguity rejection — 2026-11-16

- Restore manifest parsing now rejects duplicate JSON object keys at every nesting level instead of silently accepting the last value. This makes encrypted backup metadata unambiguous before profile, file inventory, tenant catalog and checksum acceptance.
- Added a regression that starts from a valid encrypted bundle, injects a duplicate format_version key into the manifest, re-encrypts it, and asserts restore fails closed. Source commit: 173ddb1; test commit: f78a441.
- The backup bundle test module is already registered in the focused security matrix. Static review only; no repository test execution or Actions run.
- Updated estimates: backup/release readiness 45.2%; AI-2 overall 75.3%; whole project 74%. Pilot/production remains NOT READY pending live and operational acceptance.


## AI-2 restore tenant manifest schema validation — 2026-11-16

- Restore now validates every tenant manifest record before comparing it with the control-plane catalog or opening tenant databases. Records must be objects with a unique positive integer firm ID, non-empty tenant/firm status strings, and a filename/archive path pair that matches the strict firm-specific tenant filename. Malformed records, duplicate firm IDs, mismatched filenames and orphan archive paths fail closed as DatabaseBundleError rather than leaking type/key exceptions deeper into restore.
- Added an encrypted-bundle regression that replaces a tenant record with a non-object value and verifies restore rejection. Source commit: 429d59c; test commit: fed98e9.
- Static review only; repository tests and Actions remain unavailable. Backup/release readiness estimate 45.5%; AI-2 overall 75.4%; whole project 74.1%. Pilot/production remains NOT READY.


## AI-2 S3/KMS recovery response schema validation — 2026-11-16

- Recovery archive KMS inspection now requires a dictionary response with a dictionary KeyMetadata before reading ARN/state fields. S3 upload/download paths now validate response and Metadata object shapes before consuming version IDs, checksums or encryption metadata; malformed body interfaces are rejected, and response bodies are closed when possible.
- Added regressions for malformed KMS metadata and malformed exact-version S3 HEAD metadata. Source commits: 698751b, 93e4fb9; test commits: 12b976d, 993d91a.
- Existing upload/download response verification and exact-version pinning remain intact. Static review only; no repository test module or Actions job ran.
- Updated estimates: backup/release readiness 45.6%; AI-2 overall 75.5%; whole project 74.2%. No safe open PR is mergeable; dependency lock/browser validation blockers remain. Pilot/production remains NOT READY.

- An isolated Python harness accepted unique JSON objects, rejected a nested duplicate key, and demonstrated that a destination-directory rename/symlink swap could not redirect a descriptor-relative write; the pinned file was removed without touching the symlink target. This is a focused primitive reproduction, not execution of the repository test modules.


- Recovery download now treats a response-body close failure as a failed operation: the destination is removed through the pinned directory handle, and best-effort cleanup does not mask the primary failure. Added a regression with a body stream whose close raises and asserted no output remains. Source commit: a2926dc; test commit: fe11f19. Static review only; test module not executed.


## AI-2 encrypted backup publication no-overwrite semantics — 2026-11-16

- Encrypted local backup publication now uses exclusive hard-link creation instead of os.replace, so a timestamp/name collision cannot silently overwrite an existing backup. The temporary file is removed after successful publication; directory metadata is fsynced where directory descriptors are supported. A sync failure is reported without deleting a possibly published backup.
- Added a regression that fixes the generated timestamp, pre-creates the exact destination name, and verifies backup creation fails while preserving the pre-existing bytes and cleaning the temporary file. Source commits: 56ef2ae, 63e3881; test commit: 929cd59.
- Static review only; no repository test module or Actions job executed. Backup/release readiness estimate 45.9%; AI-2 overall 75.6%; whole project 74.3%. Pilot/production remains NOT READY.


## AI-2 backup object-root inode binding — 2026-11-16

- Local original-object inventory now captures the root directory's lstat identity before opening it and compares the pinned descriptor's device/inode against that identity. A replacement directory at the same configured path is rejected, even if it is itself a valid directory. The portable path fallback also checks root identity again after enumeration.
- Added a race regression that swaps the configured object-root directory for a different valid directory immediately before open and asserts inventory fails closed. Source commits: f05c297, fa65ac7; test commits: 6e18137, bb0b06b.
- Static review only; repository test module and CI remain unexecuted. Backup/release readiness estimate 46.1%; AI-2 overall 75.7%; whole project 74.4%. Pilot/production remains NOT READY.

- Follow-up race review moved the local object-root existence check fully onto lstat: only FileNotFoundError is treated as an absent store, while dangling symlinks and other non-directory entries fail closed. This closes the narrow is_symlink()/exists() gap before root identity capture. Source commit: 7819ea7.


## AI-2 restore manifest/control-plane firm-state binding — 2026-11-16

- Restore now compares every manifest firm_status value with the status recorded in the restored control-plane firms table. This prevents an internally well-formed but contradictory manifest from presenting stale/altered firm lifecycle state alongside the database snapshot.
- Added an encrypted-bundle regression that alters a tenant record's firm_status while preserving the database and verifies restore rejects the mismatch. Source commit: b91e243; test commit: 903a400.
- Static review only; no repository test module or Actions job ran. Backup/release readiness estimate 46.3%; AI-2 overall 75.8%; whole project 74.5%. Pilot/production remains NOT READY.

- Refinement: firm-state equality is scoped to firms represented in the tenant catalog, matching the backup manifest's documented catalog inventory. This preserves legitimate non-active control-plane firm records that have no tenant catalog entry while still rejecting missing, extra or contradictory cataloged firm states. Source commit: 3147eba.


- Added a recovery-download preflight regression for a destination whose parent path traverses a symlinked ancestor (not merely a symlink at the final parent component). It asserts the canonical-path mismatch is rejected before bucket-versioning, KMS, HEAD or GET calls. Test commit: b3dc94a. Static review only; repository tests remain unexecuted.


## AI-2 recovery locator pre-open inode binding — 2026-11-16

- Recovery locator reads now lstat the path before opening and compare the opened descriptor's device/inode to the inspected file. On platforms without O_NOFOLLOW, a post-open lstat comparison also detects a path that became a symlink or changed identity. This closes the regular-file replacement window in addition to the existing symlink and bounded-read checks.
- Added a regression that swaps one regular JSON file for another between lstat and os.open; the replacement must not be accepted. Source commit: 22b0c36; test commit: adde810.
- The recovery-locator test module is already registered in the focused security matrix. Static review only; repository tests and Actions remain unexecuted.

- An isolated filesystem harness confirmed that replacing a regular locator file between lstat and open changes the opened descriptor inode and is detected by the new identity comparison. This is not execution of tests/test_manage_recovery_locator.py.

- Recovery download and restore destination canonicalization now normalize both filesystem OSErrors and symlink-resolution RuntimeErrors into controlled domain failures. This avoids leaking raw path-resolution exceptions for malformed or cyclic parent paths. Source commits: 2a03e96, a64b3bc.

- An isolated directory-inode harness confirmed that swapping a configured object-root for a different real directory produces a different opened device/inode and is detectable by the new backup inventory check. This is not execution of tests/test_database_backup_bundle.py.


## AI-2 continuation checkpoint — 2026-11-16

- Additional completed items since the prior checkpoint: backup object-root lstat/inode binding and replacement regression; recovery locator pre-open inode binding and replacement regression; manifest/control-plane firm-state consistency checks; symlink-ancestor destination preflight coverage; controlled path-resolution errors; and isolated primitive harnesses for locator and object-root inode substitution.
- Current engineering estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 46.7%; AI-2 overall 76%; whole project 74.7%. These remain implementation estimates, not acceptance or test pass rates.
- Validation: isolated Python harnesses passed for duplicate JSON keys, pinned-directory replacement, locator inode replacement and object-root inode replacement. Repository test modules executed: 0. GitHub Actions jobs executed: 0. Live S3/KMS and restore drill: not performed.
- Open PR review unchanged: #1644 and #1645 remain unmergeable without lockfile/browser validation; #1610 remains draft and unsafe to merge wholesale. No force merge or bypass. Pilot/production remains NOT READY.


## PR #1655 merged — Legal Research copy-helper initialization fix — 2026-11-16

- PR #1655 was merged into main as merge commit 0181cca589c8257b1e64bd9c61923883b5f9ebe4. It converts the Legal Research copy translation helper from a const arrow binding to a hoisted function declaration, fixing the temporal-dead-zone failure where earlier-created controls invoked copy() before initialization.
- Verified the merged main static/index.html contains the hoisted function and tests/test_research_copy_initialization.py exists on main. The regression contract is present but was not executed because Actions remain blocked.
- This was a small, scoped frontend bug fix; no dependency, retrieval, verification-state or permission behavior was changed. PR #1655 is merged; #1644/#1645 remain blocked by dependency lock/browser validation; #1610 remains draft and unsafe for wholesale merge.

- Follow-up on merged PR #1655: its new test_research_copy_initialization.py regression was not yet registered in either the explicit Tests workflow or focused security matrix. Added the workflow step and matrix entry. Source commits: 07676a1, 4caf0d6. Registration is complete; neither workflow nor test has executed.

- Test-registration audit also found test_manage_recovery_locator.py was present in the focused security matrix but absent from the explicit Tests workflow. Added a dedicated workflow step adjacent to recovery archive transport. Source commit: 1fcacea. Registration is complete; execution remains blocked.

- Static registration audit after the additions: all 40 modules listed in scripts/security_regression_check.sh are also explicitly referenced in .github/workflows/tests.yml; no security-matrix module is missing from the workflow. This is a source-text consistency check only, not execution of those modules.


## AI-2 test registration completeness — 2026-11-16

- Merged PR #1655's copy-helper regression and the previously added recovery-locator regression are now both registered in the explicit Tests workflow; the copy-helper test is also in the focused security matrix. A static comparison of the workflow's 190 distinct referenced test modules against the 40 focused security-matrix entries found zero matrix modules missing from the workflow.
- This closes the test-registration implementation task for the current focused security matrix: **100% registered**. It does not mean the tests passed; GitHub Actions remains unavailable due the billing/runner issue.
- Current estimates: tenant isolation/access control 84.7%; authentication/firm administration 85.2%; case management 90%; document processing/security 99.1%; backup/release readiness 46.7%; AI-2 overall 76.2%; whole project 74.8%.
- PR #1655 is merged. No other open PR is safe to merge without the missing lockfile/browser or draft-PR validation. Pilot/production remains **NOT READY**.


## AI-2 security test registration regression — 2026-11-16

- Added tests/test_security_matrix_registration.py with three checks: every focused security-matrix module has an explicit Tests workflow reference, the matrix has no duplicate module entries, and every listed module exists on disk. Registered this self-check in both the Tests workflow and focused security matrix.
- The preceding static comparison found all 40 original matrix entries already present in the workflow. The new self-check makes that invariant durable and will prevent future matrix/workflow drift. Source commits: 54ab031, b6f06a5, feed9b9, 2e8bfb4.
- Implementation and registration: **100%**. Execution: blocked by GitHub billing/runner issue; no test pass claimed.


## AI-2 route-authentication audit method parsing — 2026-11-16

- Hardened `tools/audit_route_auth.py`: `api_route(methods=...)` is now accepted only when its methods are a non-empty literal list/tuple/set of literal, supported HTTP method strings. Dynamic expressions, empty collections, non-string entries and unsupported methods produce explicit audit findings rather than silently removing the route from the audit.
- Added focused regressions for dynamic method expressions, empty method collections and non-literal entries in `tests/test_route_auth_audit.py`. The module was already registered in both the Tests workflow and focused security matrix; no registration change was required.
- Source commit: 728f1e9; regression commit: 69d72b9. An isolated AST parser harness rejected the three malformed forms and accepted a literal GET/POST declaration. This was not execution of the repository test module.
- Static implementation: **100%**. Runtime validation: pending; GitHub Actions remains unavailable due billing/runner issue. No test pass is claimed. Pilot/production remains **NOT READY**.


- Follow-up route-audit hardening: computed/non-literal route paths now produce an explicit finding instead of being omitted. Literal keyword `path="/..."` declarations remain auditable. Added regressions for both forms. Source commits: 0082827, 4101a8e; test commit: e71fc2e. An isolated AST harness rejected dynamic paths and malformed methods and accepted literal positional/keyword paths and GET/POST methods; repository tests remain unexecuted.


## AI-2 route-to-SQL inventory declaration hardening — 2026-11-16

- Hardened `tools/audit_route_sql_access.py` so route declarations with computed/non-literal paths or dynamic, empty, non-string, or unsupported `api_route(methods=...)` values are explicitly reported as uninventoried. The strict audit now fails on these declaration gaps instead of silently omitting the route or applying an inaccurate default method set. Literal keyword `path="/..."` routes remain inventoried.
- Added regressions for dynamic route paths, dynamic API methods, keyword path support, and strict CLI rejection. Existing route-SQL tests remain registered in the Tests workflow and focused security matrix.
- Source commits: d0ad7e3, 7a62bbf; regression commits: 2ed7593, 6d5c66d. An isolated AST harness rejected dynamic declarations and accepted literal path/method declarations; repository test modules and GitHub Actions remain unexecuted.
- Static implementation: **100%**. Runtime validation remains pending; pilot/production remains **NOT READY**.


- Registration follow-up: the new route-to-SQL inventory regressions were already in the Tests workflow but were absent from the focused security matrix. Added `test_route_sql_access_audit.py` to the matrix adjacent to the route-authentication audit. Matrix static check: 42 entries, 0 duplicates, 0 entries missing from the explicit Tests workflow. This is registration-only verification, not test execution. Matrix update commit: d4b27b6.


## AI-2 static route-boundary audit checkpoint — 2026-11-16

- Completed implementation hardening for both authentication-route discovery and route-to-SQL inventory: dynamic method/path declarations can no longer silently disappear from either static review. Added regression coverage for invalid and valid declarations, and registered both test modules in the explicit Tests workflow and focused security matrix.
- Source-level implementation for these two bounded audit tasks: **100%**. Static checks confirm both regression modules are workflow/matrix registered; the matrix contains 42 unique entries and all are referenced by the workflow.
- Isolated AST harnesses exercised the accepted/rejected declaration forms. Repository test modules executed in this continuation: **0**; GitHub Actions jobs executed: **0**. CI/runner billing remains the validation blocker. No repository test pass is claimed.
- AI-2 overall estimate remains **76.2%** and whole-project estimate **74.8%** pending runtime validation and broader workstream completion; these are engineering estimates, not certification. No safe open PR was identified for merge. Pilot/production remains **NOT READY**.


## AI-2 attached database identity binding — 2026-11-16

- Hardened `DatabaseRuntime._configure_firm_connection`: each read-only SQLite control-plane/legal-corpus attachment is now bound to its observed device/inode in a private TEMP identity table. Every reuse checks the current paths against those captured identities; same-path replacement is rejected, and path permissions/symlink state are revalidated after attachment.
- Any failed control-plane context revalidation or tenant connection configuration now revokes the thread's cached tenant handle, preventing a failed authorization/storage check from leaving a previously attached tenant connection reusable.
- Added `test_firm_connection_revokes_tenant_handle_when_control_file_is_replaced` and `test_firm_connection_revokes_tenant_handle_when_attached_corpus_is_replaced` to `tests/test_database_runtime.py`. The module is already registered in the explicit Tests workflow and focused security matrix.
- Source commits: `6032ecf`, `6937bd6`, `330e0b3`; regression commit: `0ae13c4`. Static source/registration review confirms both regressions are present and wired. An isolated SQLite harness confirmed a same-path corpus replacement changes the recorded identity and is detectable. This harness is not execution of the repository test module.
- Implementation: **100%**. Repository test execution: **0**; GitHub Actions: **0**. Runtime acceptance remains blocked by the CI billing/runner issue. Pilot/production remains **NOT READY**.


- Tenant-isolation estimate updated after the attached-profile identity fix: **84.9%** (previously 84.7%). AI-2 estimate: **76.3%**; whole-project estimate: **74.9%**. The increase is deliberately small because only one bounded storage-identity gap was closed; CI, multi-process/runtime, staging and independent acceptance remain outstanding.


## AI-2 voluntary MFA re-enrollment enforcement — 2026-11-16

- Fixed a policy gap where a user who voluntarily enabled MFA under `MFA_ENFORCEMENT=optional` could start authenticator replacement, move the credential to `pending`, and then have the MFA gate disappear because only `status='enabled'` counted as MFA-required.
- Added `_mfa_is_pending` and included pending enrollment in `_mfa_required_for_user`. During replacement, the session is now restricted to enrollment/verification/recovery paths until the new authenticator is confirmed; new logins are also required to complete enrollment.
- Added `test_optional_mfa_policy_does_not_bypass_voluntary_mfa_during_reenrollment` to `tests/test_mfa_account_security.py`. The test module is already registered in the explicit Tests workflow and focused security matrix.
- Source commit: `9a3c420`; regression commit: `43bbb0e`; import correction: `1f06e22`. Static source/registration inspection confirms the helper and regression are present. Repository test module and GitHub Actions execution remain unavailable due the billing/runner issue; no pass is claimed.
- Bounded implementation: **100%**. Authentication/firm-administration estimate: **85.4%** (from 85.2%); AI-2: **76.4%**; whole project: **75.0%**. Runtime staging and independent security review remain outstanding.


- MFA regression strengthened in commit `a2b3d6d`: besides proving the existing session is blocked from matter routes while voluntary authenticator replacement is pending, it now creates a second session and asserts a fresh login is marked `mfa_required` and `mfa_enrollment_required`, with `mfa_verified=false`.


## AI-2 MFA authenticator replacement session invalidation — 2026-11-16

- Hardened `/account/mfa/re-enroll`: in the same transaction that moves the credential to pending, all existing sessions for that identity now have `mfa_verified=0` and `mfa_verified_at=0`. The session completing the new enrollment is re-verified by confirmation; other devices must verify with the replacement authenticator. The append-only event records that existing sessions require re-verification without including secrets or tokens.
- Expanded `test_lost_authenticator_reenrollment_requires_recent_mfa_and_current_password` to create a second verified session, replace the authenticator, prove all prior MFA proofs were reset, confirm the replacement on the initiating session, and require the second session to verify using a fresh TOTP step before regaining matter access.
- Source commit: `bd7d364`; regression commits: `1f568c4`, `fcd2112`. Static review confirms the test module remains registered in both the Tests workflow and security matrix. An isolated SQLite transaction harness confirmed session reset/confirmation semantics; repository tests and CI remain unexecuted.
- Bounded implementation: **100%**. Authentication/firm-administration estimate: **85.7%**; AI-2: **76.5%**; whole project: **75.1%**. No test pass is claimed. Production readiness remains **NOT READY**.


## AI-2 reminder scheduler lease clock — 2026-11-16

- Fixed `tools/reminder_service.py` to separate the reminder planning/evaluation timestamp from operational delivery timestamps. Each outbox claim now receives wall-clock UTC at claim time; completion/denial outcomes record wall-clock UTC when finished. A historical or fixed `--now` planning override can no longer create immediately expired leases for later messages in a long send batch.
- Added `test_delivery_leases_use_wall_clock_not_planning_override` to `tests/test_reminder_service.py`, asserting claim and finish timestamps are later than the fixed planning timestamp. Existing tests in the reminder email/outbox/service modules were all present in the Tests workflow; added all three modules to the focused security matrix.
- Source commit: `964cb84`; regression commits: `9844261`, `d04e12e`; matrix commit: `72f343f`. Static registration audit: **70 matrix modules, zero duplicates, zero modules missing from the Tests workflow**. This does not mean any module executed.
- Bounded implementation: **100%**. Isolated database-runtime and session-state harnesses were successful in this continuation, but repository tests executed: **0**; GitHub Actions: **0**. SMTP staging and operational acceptance remain outstanding.


## AI-2 reminder preference schema fail-closed behavior — 2026-11-16

- Removed the broad SQLite-error fallback in `_reminder_preferences`. A missing/unavailable preference table now aborts scheduling before outbox enqueue or SMTP submission; a user with no preference row still receives the documented migration defaults. Database/schema failure is no longer interpreted as consent.
- Added `test_send_fails_closed_when_reminder_preferences_schema_is_missing`, which drops the preference table, asserts scheduler failure, zero SMTP calls and zero queued reminders. `test_reminder_service.py` is registered in both the Tests workflow and focused security matrix.
- Source commit: `3d29a0d`; regression commit: `91abca8`. Static review confirms the fallback is removed and the test is present. Repository tests and CI remain unexecuted.
- Reminder scheduler code hardening in this continuation: **100%** (lease-clock separation and missing-preference-schema fail-closed behavior). Live SMTP/provider and external scheduler acceptance remain outstanding.


- Conservative aggregate estimate after the reminder scheduler changes: AI-2 **76.6%**; whole project **75.2%**. The small increase reflects code-level hardening only. Live SMTP staging, scheduler service-manager installation/monitoring, operational recovery rehearsal, CI and independent review are still unaccepted.


- Operator contract updated in `docs/reminder_scheduler_contract.md` (commit `7e5433f`) to distinguish planning-time `--now` from wall-clock delivery leases and to document fail-closed behavior for unavailable preference schema versus first-run defaults.


- MFA transaction regression expanded in commit `7a8c953`: an injected append-only audit failure during authenticator replacement must roll back the pending credential transition and all-session MFA-proof invalidation, leaving the original enabled credential and current verified session intact.


- Aggregate estimate after MFA re-enrollment session invalidation and reminder delivery hardening: authentication/firm administration **85.9%**, AI-2 **76.7%**, whole project **75.3%**. The change is deliberately limited to the code-level controls completed here; repository tests, CI, live SMTP, live AWS, browser and independent acceptance are not credited as complete.

## AI-1 retrieval measurement integrity hardening — 2026-11-16

- Merged PRs #1658–#1662: scorer output symlink protection; focused regression registration for the Arabic retrieval scorer and Gazette importer; and expanded focused coverage for source review, lawyer-answer evaluation, evidence URLs, provisional Labour Law questions, source permissions/versioning, citation binding/polarity, synthetic retrieval, and evaluation-draft integrity.
- Merged PR #1663: Arabic retrieval measurement reports are written to a same-directory temporary file, flushed and fsynced, then atomically replaced. A failed replacement preserves the previous report and cleans the temporary file. An isolated filesystem harness exercised successful replacement and simulated replacement failure; the repository test module remains unexecuted.
- Merged PR #1664: the scorer now consumes the API runner's `invalid_citation_indices` and `citation_marker_count`. Any invalid visible citation marker is a safety failure even if another citation is correct. Legacy/manual reviewed runs missing either field cannot receive `targets_met`; the report exposes missing validation coverage. Added regression cases are committed but unexecuted.
- The focused security regression matrix now contains **70 unique modules**, all statically confirmed present in the main Tests workflow. This is registration coverage only; repository test execution remains **0** in this session.
- Isolated filesystem harness passed for atomic report replacement and failure preservation. GitHub Actions remains unavailable due runner billing/allocation; the repository cannot be cloned in this environment because outbound DNS/network access is unavailable. No repository test pass is claimed.
- **AI-1 bounded implementation estimate: 74%.** Retrieval measurement integrity and focused test registration improved; legal corpus readiness remains low and external lawyer/source dependencies remain open. Whole-project estimate remains the latest separately recorded **75.3% provisional engineering estimate**, not a test-pass rate or readiness score.

## AI-1 stable legal-evidence reads — 2026-11-16

- Merged PR #1670: manual-capture original-file hashing now uses a stable regular-file descriptor and rejects final-path symlink replacement and non-regular files.
- Merged PR #1671: the legal document collector applies the same stable-descriptor checks to preserved originals.
- Merged PR #1672: the release validator now reads extracted-text bytes once, hashes those bytes, and performs UTF-8 decoding/article-anchor checks on the same in-memory content. This closes a hash-then-reopen path race.
- Merged PR #1673: permission-register and candidate JSON metadata are read through the stable-descriptor reader; symlink swaps/non-regular inputs fail closed.
- Isolated local harnesses exercised stable reads, regular-file hashing, FIFO rejection and final-path symlink-swap rejection. The corresponding repository test modules remain unexecuted.
- PR #1674 adds a similar post-read path-identity check to the PDF bundle importer, but its merge was rejected because the base branch changed during the merge operation. It remains open pending a safe latest-main refresh; no claim of merge or test completion.
- These are file-integrity and race-resistance controls only. They do not authenticate a Gazette, grant reuse rights, establish currentness, or substitute for qualified Egyptian-counsel review.
- AI-1 implementation estimate: **79%**. Legal corpus readiness remains **10%** pending authorized original materials and counsel approval. Whole-project estimate remains **75.3% provisional** from the separately recorded project checkpoint; not a test-pass or release-readiness score.

- Merged PR #1674: the PDF bundle importer now checks post-read path/device/inode identity and uses nonblocking/no-follow opens where available; FIFO and symlink-swap regressions were added.
- Merged PR #1676: the collection manifest is read through a bounded 5 MiB stable descriptor; final-path symlink swaps, FIFOs, oversized files and read-time changes fail closed. Repository tests remain unexecuted due runner billing/allocation.

## AI-1 bounded evidence and evaluation input reads — 2026-11-16

- Merged PR #1678: manual-capture provenance sidecars now use bounded stable-descriptor reads, rejecting symlink replacement, non-regular/FIFO inputs and oversized records.
- Merged PR #1679: Arabic retrieval scoring now reads question/run JSONL, the approved reviewer registry and existing measurement reports from bounded stable file descriptors.
- Merged PR #1680: collection extraction now reads the preserved original once and feeds those exact bytes to PDF/DOCX parsers or HTML/plain-text decoding. Extraction no longer reopens a path after hashing/validation.
- Merged PR #1681: the canonical source-permission register loader now rejects symlink/path swaps, FIFOs, oversized input and changes during reading while preserving duplicate-key validation.
- Merged PR #1682: the API legal-evaluation runner now reads question JSONL through a bounded stable descriptor, preserving BOM handling and row validation.
- An isolated stable-read harness exercised regular-file reading and rejection of FIFO, symlink-swap and oversized inputs. It is not a substitute for the repository test modules.
- GitHub Actions/repository test execution remains unavailable because of runner billing/allocation. No full-suite pass is claimed.
- These controls protect local evidence/measurement inputs; they do not establish source authenticity, collection/commercial reuse permission, legal currentness, lawyer approval or product release readiness.
- Updated AI-1 implementation estimate: **82%**. Legal corpus readiness remains **10%** pending authorized original Gazette materials and qualified Egyptian-counsel review. Whole-project engineering estimate remains **75.3% provisional** pending a fresh cross-workstream audit; it is not a release-readiness score.
- Merged PR #1684: lawyer-review JSONL and private reviewer-registry inputs now use bounded stable descriptors; exact-byte provenance hashes are computed from the same bytes that are parsed.
- Merged PR #1685: the approved-answer evaluator now reads question/result JSONL and reviewer-registry inputs through bounded stable descriptors, preserving exact-byte provenance.
- Merged PR #1686: the production release gate now reads candidate evidence and reviewer registry through bounded stable descriptors; unreadable candidate evidence stays excluded and registry failures remain blockers.
- The stable-read harness also passed isolated regular-file, FIFO, symlink-swap and size-limit checks. Repository tests remain unexecuted; CI billing is still blocking hosted test runs.
- AI-1 engineering estimate after these additional evaluator/release-gate safeguards: **84%**. Legal corpus readiness remains **10%**; the whole-project estimate remains **75.3% provisional** pending cross-workstream re-audit.
- Merged PR #1688: Phase 2 legal-instrument inventory reads are now bounded and stable; symlink swaps, FIFOs and oversized files fail closed.
- Merged PR #1689: acquisition-readiness manifest and permission-register inputs reuse the hardened stable reader.
- Merged PR #1690: canonical and supplemental Labour Law evidence-card inventory/manifest reads now use the stable reader; provisional `search_eligible=false` safeguards remain intact.
- Merged PR #1691: manual-capture catalog and original-document reads now use stable bounded reads, eliminating the separate stat-then-read race for captured originals.
- Merged PR #1692: amendment-relationship and Phase 2 inventory inputs reuse the stable reader; structural validation does not claim legal effect or currentness.
- AI-1 engineering estimate: **86%** after these source/acquisition/evidence workflow safeguards. Legal corpus readiness remains **10%** because authorized Gazette evidence and qualified counsel approval are still missing. Whole-project estimate remains **75.3% provisional** pending cross-workstream reassessment.
- Merged PR #1694: the legal corpus inventory report now reads its JSON registers through the stable bounded reader; the report remains metadata-only and does not infer verification or reuse rights.
- Merged PR #1687 recorded the lawyer-review evaluator and production release-gate input safeguards; PR #1688–#1694 now extend those controls through the Phase 2 inventory, acquisition readiness, Labour Law evidence cards, manual capture, amendment relationships and corpus inventory report.
- AI-1 engineering implementation estimate: **87%**. Retrieval/Arabic matching remains **80%** pending approved benchmark-driven tuning; evaluation/scoring infrastructure **100% implemented** but awaits counsel-approved questions and real runs; ingestion/provenance tooling **98%**; evidence/release safeguards **97%**; Egyptian legal corpus readiness **10%**. Whole-project estimate remains **75.3% provisional**, not a release-readiness or test-pass score.


## AI-2 legal-PDF importer resource ceilings and timeout — 2026-11-16

- Legal-import OCR configuration can now lower, but cannot raise, the hard page-render ceilings (12,000 pixels per dimension and 40 million pixels per page). Tesseract OCR now receives a 30-second per-page subprocess timeout; runtime timeout/failure is converted to an explicit import rejection.
- Corrected the README to distinguish matter-upload OCR settings from legal-import settings and to document the actual importer environment variable names and hard defaults.
- Added regression contracts for attempts to raise either hard ceiling, Tesseract timeout propagation (including the actual `subprocess.TimeoutExpired` exception) in both the legal-corpus importer and matter-upload OCR path, huge finite page boxes that could overflow pixel conversion, and invalid DPI values. Pixel geometry is compared against the hard dimension cap before multiplication. Static re-fetch confirms the source, tests and documentation changes are present; repository test execution remains **0** because hosted runners are blocked and outbound DNS prevents a local clone. No test pass is claimed.
- Source commits: `26dd851`, `ea57362`, `be1b481`, `d8412f7`; regression commits: `aae5462`, `dd08f0c`, `04fdff1`, `b70f8d0`, `4c20cd1`; documentation commit: `d8771d6`; blocker record: `98b7e14`.
- Bounded importer-hardening implementation: **100%**. Exact-head test execution and runtime acceptance: **0%**. AI-2 estimate: **77.8%** (implementation-only, including the actual subprocess timeout handling and both OCR-path regression contracts). Whole-project estimate remains **75.3% provisional** pending a fresh cross-workstream audit. Pilot/production remains **NOT READY**.


## AI-2 S3 recovery-archive verification stream closure — 2026-11-16

- Upload-side exact-version verification now treats a failure to close the persisted-object response stream as a failed archive verification rather than leaking a raw provider exception. The focused archive test module already runs in the Tests workflow and is listed in the security-review handoff/matrix.
- Added a regression whose S3 response body reads the persisted bytes successfully but raises on close; the upload must fail with the backup-domain exception. Static inspection confirms the new source and test are present. Repository tests and hosted Actions remain unexecuted.
- Source commits: `26d2c96`, `7737b68`; regression commit: `c163af2`. **Bounded implementation: 100%; runtime test execution: 0%.** AI-2 engineering estimate: **76.9%**; whole-project estimate remains **75.3% provisional**. This failure can leave an already-uploaded encrypted object version without a returned locator; reconcile the recovery-archive prefix before retrying. Production remains **NOT READY**.


## AI-2 restore publication race hardening — 2026-11-16

- Replaced restore's check-then-`os.replace` publication with a directory-descriptor-anchored Linux `renameat2(RENAME_NOREPLACE)`. The validated parent directory identity is checked after opening, and both rename names are relative to that descriptor; if a target appears after preflight, publication fails without replacing it. Platforms lacking the required primitive fail closed.
- Added regressions for a destination appearing between preflight and publication, parent-directory replacement by a symlink during open, and missing `renameat2` support; they check that existing/outside data and the staged tree are preserved and that unsupported platforms fail closed.
- An isolated local harness exercised the exact helper logic: successful directory publication, EEXIST preservation of an existing target, and rejection of a parent-directory symlink swap without redirecting the restore. The lower-level OS dirfd/`RENAME_NOREPLACE` primitive also passed independently. These are local harnesses, not execution of the repository test module; the full restore drill remains unexecuted.
- Source commits: `8443834`, `71eab78`, `fd6a30d`; regression commits: `53d918f`, `5c179e7`, `b44bd08`, `e2a0b52`, `1945dd0`, `27182c4`; operator documentation: `46dcefca`, `d44040d`, `7c789b2`; status/harness record: `ab14694`. Restore publication implementation: **100%**; repository regression execution: **0%**. AI-2 estimate: **77.5%**; whole-project estimate remains **75.3% provisional**. Production remains **NOT READY**.


## AI-2 recovery-download directory capability fail-closed — 2026-11-16

- Removed the path-based fallback from encrypted S3 recovery downloads. Downloads now require no-follow directory opens and `dir_fd`-relative file creation/cleanup; unsupported platforms fail before versioning/KMS/S3 calls rather than attempting a weaker path-based write or cleanup.
- Added a regression that removes `os.open` directory-descriptor capability and verifies the download fails before cloud access and creates no target file. An isolated local dirfd harness also verified that cleanup after a parent-path replacement removes only the file under the originally opened directory, not a same-named outside path.
- Source commit: `36ce704`; regression commit: `2f0fca7`; operator documentation: `df3cf60`. Bounded implementation: **100%**; repository test execution: **0%**. AI-2 estimate: **77.8%**; whole project remains **75.3% provisional**. Linux production container supports the required primitives; production remains **NOT READY** pending live AWS and witnessed recovery acceptance.


## AI-2 matter-upload OCR hard-ceiling enforcement — 2026-11-16

- Matter-upload OCR now treats `OCR_MAX_PIXELS` and `OCR_MAX_DIMENSION` as operator-adjustable lower limits only; hard ceilings remain 40,000,000 pixels and 20,000 pixels per dimension even if environment values attempt to raise them.
- Added adversarial regression cases for both independent ceilings using environment values far above the hard maximum; each must reject before `get_pixmap` and Tesseract are called.
- Source commit: `6d72c60`; regression commits: `4b613ba`, `012f8a3`, `f139c7f` (the dimension and area ceilings are tested independently; non-finite and non-positive page geometry is rejected); security-matrix registration: `406939d`. Bounded implementation: **100%**; static source/test re-fetch: **100%**; repository test execution: **0%**. Matter-upload OCR resource hardening estimate: **100% implementation**. Both raster ceilings are now tested independently, invalid/non-finite page geometry is covered, and the legal-import OCR module is included in the focused security matrix. AI-2 overall estimate: **78.1%**; whole-project estimate remains **75.3% provisional**. Production/pilot remains **NOT READY**.

## AI-1 retrieval polarity and evidence-input follow-up — 2026-11-16

- Extended English modality checks so contracted is-not-required and do-not-have-to forms cannot also match positive obligation patterns. Added regressions for faithful non-obligation paraphrases and positive-to-negative reversals.
- Extended Arabic answer-claim polarity checks to recognize Egyptian ma-verb-sh circumfix forms; Arabic query expansion now recognizes ma + verb-ending-in-sh negation without treating interrogative ma-hiya as negation. Added regressions against known lexicon phrase aliases.
- Tightened the reviewed retrieval scorer to reject whitespace-padded question/run/article identifiers. The unapproved Law 14 draft structural test now exercises the production fail-closed JSONL reader and validator instead of reading the draft with a separate permissive parser.
- Ingestion follow-up rejects future retrieval dates/timestamps, caps cached OCR pages at 8 MiB, reads OCR cache pages through stable no-follow descriptors, and rejects symlink replacement. The legal document collector now uses stable bounded reads for existing originals, metadata-history entries and immutable extraction artifacts.
- Source/test commits are on main; affected modules are registered in .github/workflows/tests.yml. Isolated Python checks covered representative English/Arabic polarity and timestamp validation/UTC formatting; file-race regressions are committed but unexecuted, and repository test execution remains 0 because GitHub runner billing/allocation is unavailable and outbound DNS prevents a local clone. No test pass is claimed.
- Updated AI-1 implementation estimate: 94%. Retrieval/Arabic matching safeguards: 83% implementation, still awaiting lawyer-approved benchmark labels and real before/after retrieval runs. Evaluation/scoring infrastructure: 100% implemented, but evaluation acceptance is blocked by missing approved labels and real run records. Ingestion/provenance tooling: 99%; evidence/release safeguards: 98%; Egyptian legal corpus readiness: 10% pending authorized Gazette materials, reuse rights and qualified Egyptian-counsel approval. Whole-project engineering estimate remains 75.3% provisional; the project remains NOT READY for lawyer pilot or production.


## AI-2 retained-original corruption rejection regression — 2026-11-16

- Added a separate-database upload/download regression that mutates retained original bytes without changing length, truncates the object, and replaces it with an object larger than the endpoint's 15,000,000-byte ceiling. Each request must fail integrity verification with HTTP 503 before any download audit event is written; this complements the existing successful-integrity, cross-firm, wrong-case, and audit-write-failure coverage.
- Regression commits: `9f64be8`, `470c652`. Implementation change: none; this closes a focused verification gap in the original-evidence download path. Exact test, app route, status, blocker and security-matrix files were re-fetched from `main`; static checks confirmed all three tampering cases, three no-audit assertions, and registration of the containing test module in the security matrix. The added method also passed standalone Python syntax/bytecode compilation. Repository test execution remains **0%**. No runtime test pass is claimed.


## AI-2 S3 original integrity-stream size ceiling — 2026-11-16

- The S3 original-object adapter's streaming verifier now rejects an expected size above its configured `max_bytes` before calling S3, and reads no more than `max_bytes + 1` bytes when provider content exceeds its recorded metadata. The one-byte sentinel distinguishes an exact-limit object from an oversized response while keeping reconciliation/backup verification bounded; the body is closed on the early rejection path.
- Added fake-S3 regressions for oversized expected metadata (no remote read) and a provider body five times the configured limit (only limit + 1 bytes read, then closed).
- Source commit: `2668e8e`; regression commit: `a77a6f1`. Exact source, regression, status, blocker and security-matrix files were re-fetched from `main`; static checks confirmed the preflight rejection, max+1 read bound, remote-read avoidance, body-close assertion and matrix registration. The added test method passed standalone Python syntax/bytecode compilation. Repository runtime test execution remains **0%**. AI-2 estimate: **78.2%**; whole-project estimate remains **75.3% provisional**. No runtime pass is claimed.


## AI-2 local original reconciliation read ceiling — 2026-11-16

- The local original-file reconciler previously streamed an arbitrary-size regular file to EOF while hashing it. It now reads at most the hard 15,000,000-byte object ceiling plus one sentinel byte, closes the file on rejection, and emits a distinct `object_size_limit_exceeded` finding without modifying the object.
- Added a regression with a patched small ceiling to verify oversized objects are reported and preserved. Source commit: `1aa0a40`; regression commit: `23aa5af`; security-matrix registration commit: `c15d5b3`. Exact source, test, workflow, security-matrix, status and blocker files were re-fetched from `main`; static checks confirmed the max+1 read bound, distinct oversized-object finding, read-only regression assertion, and both workflow and security-matrix registration. Runtime suite remains unexecuted (0%). AI-2 estimate: **78.3%**; whole-project estimate remains **75.3% provisional**. No runtime pass is claimed.


## AI-2 restored-original upload TOCTOU hardening — 2026-11-16

- The restore-to-S3 importer previously hashed a path, then later called `Path.read_bytes()` for upload. A replacement between those operations could bypass the earlier digest check and trigger an unbounded read. It now opens the final file component with `O_NOFOLLOW` where supported, verifies the descriptor refers to a regular file, caps reads at the recorded size plus one sentinel byte, and rechecks SHA-256/size immediately before staging the upload.
- Added regressions for replacement after the initial digest and for a symlinked restore object; both must abort without staging/finalizing an S3 object or changing restored metadata.
- Source commits: `8b021f2`, `f89370f`; regression commits: `4199fc8`, `d456768`; security-matrix registration: `b75cbdf`. Exact importer source, regression, workflow, security-matrix, status and blocker files were re-fetched from `main`; static checks confirmed no remaining `source.read_bytes()` upload, no-follow descriptor opening, regular-file verification, recorded-size-plus-one read bound, digest revalidation, both adversarial regressions, no-stage assertions, and both workflow/security-matrix registration. Runtime test execution remains **0%**. AI-2 estimate: **78.4%**; whole-project estimate remains **75.3% provisional**. No runtime pass is claimed.


## AI-1 candidate provenance and colloquial polarity follow-up — 2026-11-16

- Candidate registration now preflights source/document/version/review record shapes before any database writes, validates the top-level record shape, identifiers/dates/SHA-256 and supported unique review types, rejects malformed/unhashable enum values and whitespace/case-obfuscated permission grants, and wraps all registry inserts in a savepoint so a late metadata conflict rolls back earlier inserts, commits successful registrations for independent connections, and preserves any existing review decision without adding a duplicate pending event, requires clean HTTPS source/terms/version/review-evidence URLs, binds each version URL to the declared source host, rejects signed/cloud credential query keys, and cannot self-grant collection/commercial-reuse permission or verification status. Existing restrictive source permissions survive idempotent re-registration. The Labour Law candidate's tokenized Manshurat review URL was replaced by the stable source page.
- The read-only legal-source review queue rejects URL fragments and signed/tokenized evidence URLs, including AWS/GCP signing parameters. This is locator validation only, not evidence authenticity validation.
- Arabic claim polarity now recognizes Egyptian colloquial `ما...ش` permission denials (e.g. `ماينفعش`, `مايحقش`, `مايسمحش`) as prohibition and removes those negative forms before positive-permission matching. A local Python regex harness confirmed seven representative variants, including diacritics and tatweel; the repository tests remain unexecuted.
- Law 14 evaluation draft SHA-256 is recorded and checked against the exact bounded bytes parsed by the validator; its CLI reports the same digest. Metrics remain null until lawyer-approved labels and actual retrieval runs exist.
- Relevant source/test/status commits include `ba4a569`, `7c7e090`, `5a8a109`, `ceb0b84`, `f1fd96e`, `40ceacd`, `566a657`, `5161eae`, `77b845f`, `5c11092`, and `06343ae`. Tests are registered; none of these repository test suites has been executed in this environment.
- Updated AI-1 implementation estimate: **94%**; retrieval/Arabic matching safeguards: **83%**; ingestion/provenance tooling: **98%**; evidence/release safeguards: **98%**; evaluation infrastructure: **100% implemented**; Egyptian legal corpus readiness: **10%**. Whole-project engineering estimate remains **75.3% provisional**. Release remains **NOT READY**.


## AI-2 restore namespace directory-descriptor hardening — 2026-11-16

- Closed the remaining final-directory race in restore-to-S3 original reads: the importer now opens the firm namespace with O_DIRECTORY | O_NOFOLLOW, then opens the object filename relative to that pinned directory descriptor with O_NOFOLLOW. Replacing the namespace path with a symlink after the earlier inventory check can no longer redirect the object read; platforms lacking the required primitives fail closed.
- Added a regression that swaps the firm namespace for a symlink to an outside directory and asserts the object opener rejects it while preserving both directories' contents. The existing restore-importer module is already registered in scripts/security_regression_check.sh and the CI workflow.
- Source commit: 0b7f440; regression commit: fef3d13. Static review confirms directory-descriptor-relative open, no-follow flags, regular-file validation, cleanup of both descriptors, and regression coverage. Repository runtime tests remain 0% executed; no runtime pass is claimed. AI-2 estimate: 78.5%; whole-project estimate remains 75.3% provisional.

- Follow-up transaction review caught and fixed two registrar lifecycle issues: successful registrations now commit (verified by a new independent-connection regression), while a failed late conflict rolls back the earlier source inserts through a savepoint. Re-registration now checks for any existing review event, not only pending events, so it cannot append a new pending event after a human pass/fail decision. The preservation fixture uses the schema's valid `pass` outcome. Candidate registry regression module now has 11 distinct tests, registered in the workflow; runtime execution remains unavailable.


## AI-2 encrypted backup ZIP member preflight hardening — 2026-11-16

- Tightened encrypted backup ZIP validation to reject non-canonical member paths (empty, dot, parent, repeated-separator, NUL, backslash, absolute and Windows drive-prefixed forms) and special filesystem entry types such as FIFOs/devices. This closes ambiguity between ZIP member names and paths created by extraction, before extractall is reached.
- Added regressions for repeated separators, dot components, Windows drive paths and FIFO metadata. The backup-bundle test module is already present in both the focused security matrix and GitHub workflow.
- Source commit: d3d5841; regression commit: 0775ba4. Static review confirms path canonicalization and file/directory mode allowlists. Repository runtime test execution remains 0%; no runtime pass is claimed. AI-2 estimate: 78.6%; whole-project estimate remains 75.3% provisional.


## AI-2 restore root/object directory-chain pinning — 2026-11-16

- Extended the restore-to-S3 importer beyond namespace pinning: it now opens the canonical restore root, objects directory, firm namespace and blob in sequence using directory-descriptor-relative opens and O_NOFOLLOW. A symlink substitution at either the objects directory or firm namespace cannot redirect digest or upload reads; unsupported platforms fail closed.
- Added an adversarial regression for replacing the objects directory with a symlink to an outside tree. Together with the namespace-symlink and final-file-symlink tests, each object-path component below the canonical restore root is covered. Source commit: 0a41996; regression commit: 56ce2d7. The importer test module remains registered in workflow and security matrix. Static source/test review only; runtime test execution remains 0%. AI-2 estimate: 78.7%; whole-project estimate remains 75.3% provisional.

- The legacy bulk candidate-catalog seeder was also hardened: it now checks existing source/document identity conflicts instead of silently hiding them with `INSERT OR IGNORE`, uses a savepoint with rollback on late conflicts, commits successful seeds, and leaves any previously tightened source-permission decisions untouched. Added regressions for late-conflict rollback and restrictive-permission preservation; the catalog test module remains workflow-registered. Runtime execution remains blocked by runner allocation.


## AI-2 isolated validation note — restore descriptor chain and ZIP preflight — 2026-11-16

- Executed two isolated Python harnesses against faithful copies of the new logic: the descriptor harness accepted a regular object and rejected symlink substitutions at both objects/ and firm namespace; the ZIP harness rejected repeated separators, dot components, Windows drive paths, traversal, absolute paths and FIFO metadata while accepting a normal directory/file archive. These are focused harnesses, not execution of the repository test modules.
- The restore importer now explicitly checks that os.open supports dir_fd before attempting the pinned hierarchy; otherwise it fails closed. Capability-guard commit: a092388. The importer module remains workflow/security-matrix registered. Repository test modules executed: 0%; Actions jobs executed: 0%.

- The shared legal-document collector's JSONL append primitive now opens non-blocking with no-follow semantics, verifies the opened descriptor is a regular file with exactly one hard link, and confirms the requested path still names that descriptor before writing. This closes a hardlink-alias write path and avoids blocking on a FIFO replacement. Added a hardlink regression and registered it in the existing collection-pipeline suite; the suite is not executed due to unavailable GitHub runners.


## AI-2 restore path full-chain descriptor anchoring — 2026-11-16

- Strengthened restore-original reads to walk every directory component from the filesystem root using dirfd-relative O_DIRECTORY | O_NOFOLLOW opens, then open objects/, firm namespace and blob relative to the pinned descriptors. This also rejects a restore-root symlink substitution and intermediate parent swaps, not only objects/ or namespace symlinks. Added a regression for a symlinked restore root.
- Source commit: 2e7a7e3; regression commit: 4c33f88. The isolated descriptor harness was rerun and accepted a regular object while rejecting symlink substitutions at restore root, objects/ and firm namespace. This remains an isolated harness, not repository test execution. The importer module is workflow/security-matrix registered. AI-2 estimate: 78.8%; whole-project estimate: 75.3% provisional; repository runtime tests: 0%.
- The Egyptian colloquial permission-negation regression now includes a fully vocalized/tatweel variant. An isolated Python check confirmed all seven forms are classified as prohibition and stripped before positive-permission matching; this is a focused helper check, not execution of the repository test module. Test commit: `cd999ad`.

- Manual capture URL validation now rejects the full AWS/GCP signed-link parameter family (algorithm, date, expiry, signed headers, credential/access-key identifiers and signatures), matching the candidate registrar, source review queue and capture-record validator. Added five cloud-signed URL regression cases plus a stable HTTPS control case; the fixture integration suite is registered. Runtime execution remains unavailable.

- The canonical source-permission register now applies the same signed-link rejection policy as the candidate registrar and manual capture: it rejects AWS/GCP signature, algorithm, date, expiry, signed-header and credential/access-key query keys, as well as URL fragments. Added six rejection cases and a clean HTTPS control. This closes a policy inconsistency where the canonical rights ledger accepted signed URLs that downstream capture paths rejected.


## AI-2 S3 original-object open stream ceiling — 2026-11-16

- S3 original-object open now rejects invalid/oversized ContentLength metadata before body reads and wraps accepted provider bodies in a bounded reader. Even read() without a size argument requests at most max_bytes + 1; the extra byte detects overflow and closes the provider body. The wrapper also exposes close and context-manager semantics so existing `with store.open(...)` callers retain deterministic cleanup.
- Added regressions for oversized streams with absent ContentLength and oversized ContentLength preflight. Source commit: 5e9f871; regression commit: d4f5d26. Both tests are in tests/test_s3_original_file_storage.py; the module is already registered in the workflow and security regression script. Static source/test review only; repository runtime tests remain 0% executed. AI-2 estimate: 78.9%; whole-project estimate remains 75.3% provisional.


- Follow-up: bounded S3 stream reads now also close the provider body if the underlying read raises, with a dedicated regression. Commits: implementation `204d5a8`; test `28c5d90`. This is source-level and regression review only; no repository runtime test has run.


## AI-2 S3 inventory cardinality ceiling — 2026-11-16

- Added a one-million-unique-key ceiling to the S3 original-object inventory, in addition to the existing 10,000-page and repeated-token guards. The importer now fails closed before retaining additional unique keys once the bound is reached.
- Added a regression with a patched two-key ceiling and a three-key page. Source commit: 0af3ef1; regression commit: 0122ec1. Test module is already registered in the workflow and security regression script. Static review only; repository runtime tests remain 0% executed. AI-2 estimate: 79.0%; whole-project estimate remains 75.3% provisional.

- The general lawyer-reviewed retrieval evaluator now exposes `wrong_article_rate`, `wrong_article_count`, and the exact emitted-pin-citation denominator globally and per practice area. It is explicitly the complement of pin-cite accuracy for emitted citations on questions that have reviewed expected pin-cites; missing citations remain separately visible through expected-pin-cite recall and citation coverage. The existing regression with one correct and one incorrect article citation now asserts a 50% wrong-article rate, and per-practice-area regressions assert 0%/100% for correct/incorrect locators. Commits: `399ca2a`, `9f46b20`, `aafb866`. The dedicated article-level evaluator `tools/score_arabic_retrieval.py` already reports the release-target wrong-article rate; no duplicate change was needed there.


## AI-2 backup creation expanded-size preflight — 2026-11-16

- Backup creation now totals snapshot file sizes before hashing them and rejects payloads above the restore-side expanded archive ceiling. It also includes serialized manifest bytes in the pre-ZIP size check, preventing oversized snapshots from consuming hash/ZIP work before eventual restore rejection.
- Added a regression that lowers the ceiling and asserts rejection occurs before file hashing or ZIP creation. Source commit: 155e284; regression commit: b41fb19. Static review only; repository runtime tests remain 0% executed. AI-2 estimate: 79.1%; whole-project estimate remains 75.3% provisional.


- ZIP portability follow-up: member preflight now also rejects Windows alternate-data-stream colons, reserved device components (CON/PRN/AUX/NUL/COM1–9/LPT1–9), and trailing dot/space aliases. Added seven unsafe-path variants to the preflight regression. Commits: source `45d5391`; tests `1119a10`. Runtime execution remains 0%.


## AI-2 recovery archive upload exact growth bounds — 2026-11-16

- Recovery archive hashing and multipart upload now request no more than the remaining verified size plus one sentinel byte. A file that grows after its initial stat/hash cannot cause a full extra 1 MiB/64 MiB read before the mismatch is detected; multipart upload aborts on the first extra byte.
- Added a tracking-file regression proving hash preflight reads exactly `max_bytes + 1` bytes before rejecting an oversized source. Source commit: 774670a; regression commit: 70b13a2. Runtime repository tests remain 0% executed.


- Recovery archive follow-up: persisted-upload verification and exact-version downloads now also read at most the declared size plus one sentinel byte, rather than overshooting by a full 1 MiB chunk. Added an oversized-download regression asserting exactly `declared_size + 1` bytes are consumed and the partial destination is removed. Commits: source `fb89aaf`; test `4b80528`. Repository runtime tests remain unexecuted.


## AI-2 recovery hardening checkpoint — 2026-11-16

- Current AI-2 implementation estimate: **79.2%**; whole-project engineering estimate: **75.3% provisional**. Recent restore, S3 original-object and encrypted backup archive hardening is implemented and statically checked; repository runtime tests remain **0% executed**.
- PR #1644 is now mergeable at the GitHub mergeability layer, but it changes only requirements.txt to pypdf 7.1.0 while requirements-py312.lock still pins 6.21.4. Its head has no commit statuses and the reported CodeQL check failed. It is therefore not safe to merge as-is; lock regeneration/compatibility review is still required. PR #1610 remains draft and dirty/non-mergeable.


- S3 stream contract follow-up: the bounded reader now also rejects a provider body that returns more bytes than requested, closes it, and raises rather than trusting a non-conforming stream. Added an over-returning fake-body regression. Commits: source `155eaa6`; test `f0e9283`. Runtime tests remain unexecuted.


- Recovery archive provider contract follow-up: exact-version persisted-byte verification and download now reject S3 response bodies that return more bytes than requested, while retaining the existing guaranteed close/partial-file cleanup paths. Added an over-returning-body download regression. Commits: source `b82e174`; test `2dd5590`. Repository runtime tests remain 0% executed.


- Validation follow-up: a static regex probe caught an escaping error in the Windows reserved-device extension matcher; corrected it so `CON.txt`, `PRN.log`, `COM1.foo` and `LPT9.txt` are rejected while `COM0.txt` and ordinary names remain allowed. Source correction commit: `6da44db`. The existing ZIP preflight regression includes `CON.txt`; isolated regex harness confirmed the cases above. Repository test modules remain unexecuted.


- S3 metadata hardening: HEAD responses are now type-checked before KMS-field access, and the missing-object classifier safely handles malformed `Error`/`ResponseMetadata` payloads. Added malformed-success and malformed-exception regressions. Commits: source `e1e8032`; tests `8f1752c`. Runtime tests remain unexecuted.


- S3 stream lifecycle follow-up: original-object `open()` now requires both readable and closable response bodies and closes malformed bodies when possible, preventing a provider response without a cleanup method from entering the application path. Added an unclosable-body regression. Commits: source `c26d213`; test `3d1f4fa`. Runtime tests remain unexecuted.


- S3 stream cleanup is now idempotent: after an overflow/error closes the provider body, later caller/context-manager cleanup does not close it twice. Extended the oversized-stream regression to assert one close call. Commits: source `26bec92`; test `d11ad41`. Runtime tests remain unexecuted.


- Backup ZIP compatibility follow-up: creation now rejects payload inventories that exceed the restore-side `_MAX_ENTRIES` limit (including the manifest) before hashing or ZIP creation. This prevents generating a backup bundle that the same application would later refuse to restore. Added a no-hash/no-ZIP regression. Commits: source `f3aac85`; test `80f1a14`. Runtime tests remain unexecuted.


- Latest observed main commit `e896db2` has six completed-failure check runs (`test`, `chromium`, Python/JavaScript CodeQL, Bandit and dependency audit). The workflow-job log endpoint returned GitHub `404 BlobNotFound` for the sampled jobs, so the failure cause cannot be diagnosed from logs. These failures are not counted as test passes; exact-head runtime validation remains outstanding.


## AI-2 local original-storage dirfd and hardlink hardening — 2026-11-16

- Replaced path-based local object operations with descriptor-relative operations: every component from filesystem root is opened with O_DIRECTORY | O_NOFOLLOW, then the firm namespace and staged/final object names are accessed relative to pinned descriptors. Stage/finalize/open/presence/verify/delete now use dirfd operations; FIFO opens are non-blocking and platforms without the required primitives fail closed.
- Added a race regression that swaps the firm namespace for an outside-directory symlink immediately before the namespace open; staging must fail without writing outside or losing the parked namespace. Added hardlink regressions: finalization refuses a staged object with an external hardlink, and open/verify refuse a finalized object with more than one link. Source commit: 04b463b; dirfd race test: 1bd681d; hardlink source follow-up: 86a2e07; hardlink tests: 434ad96. Static review and a focused local dirfd syscall harness passed; repository tests remain 0% executed. AI-2 estimate: 79.4%; whole-project estimate remains 75.3% provisional.


- Reconciliation follow-up: the local original-file reconciler now scans root and firm namespaces through pinned no-follow directory descriptors and opens each object relative to its pinned firm directory. It rejects hardlinked object entries and namespace symlink swaps; the previous path-based hash helper was removed. Added hardlink and namespace-swap regressions. Source commits: `26288c8`, `4e5eb61`, `41f30f6`; tests: `13c27a6`, `ab94c94`. Both reconciler tests are registered in workflow and security matrix. Focused dirfd syscall harness passed; repository tests remain 0% executed.


- Follow-up on local storage/reconciliation: both adapters now explicitly verify `os.stat` no-follow and the local writer verifies `os.link` no-follow support before any descriptor-relative operation; unsupported platforms fail closed. Descriptor cleanup paths were tightened to close both root and namespace FDs even when one close fails. Commits: local capability guard `36b972a`, reconciliation capability guard `cf179ca`, local descriptor cleanup `d4e0342`, failed-open cleanup `0e06fd0`. AI-2 estimate: **79.5%**; whole-project estimate remains **75.3% provisional**. Repository runtime tests remain **0% executed**.


- Root-directory identity pinning follow-up: the local store records the initialized object-root `(device,inode)` and refuses operations if the configured root path is replaced by another real directory; reconciliation compares the root identity observed before descriptor traversal with the opened descriptor. Added root-replacement regressions for both paths. Commits: local store `a943983`, test `0beace0`; reconciler `d9baf0f`, test `ffe1e4b`.


- Root-identity descriptor cleanup follow-up: both local store and reconciler now close the opened root FD if `fstat`/identity validation fails, avoiding descriptor leaks on rejected root swaps. Commits: local `c1fb85f`; reconciler `d2a2eca`.


- Recovery archive path handling now converts upload-source and download-destination paths to absolute paths before lstat/open or parent validation, avoiding a concurrent working-directory change redirecting a relative path between checks and use. Source commit: `7604edd`.


## AI-2 local-original backup copy hardening — 2026-11-16

- Local backup object inventory now requires no-follow directory-descriptor operations on every platform; the weaker path-based fallback was removed. Inventory rejects hardlinked object entries and remains pinned to the checked root/firm descriptors.
- Per-object backup copying now rejects hardlinks, enforces the 15,000,000-byte original-object ceiling before reading, revalidates the same no-follow descriptor, and reads at most the recorded size plus one sentinel byte. Local backup root and namespace descriptors are pinned and identity-checked before copying.
- Added regressions for hardlinked inventory entries, hardlinked source-copy rejection, and oversize metadata. Source commits: `6f52127`, `9cda365`, `50ea8a9`; tests: `f6a96f4`, `f04b707`, `021a337`. Backup-bundle tests remain workflow/security-matrix registered. Static review only; repository runtime tests remain 0% executed. AI-2 estimate: **79.6%**; whole-project estimate remains **75.3% provisional**.


- Local backup root-swap regression added: the test replaces the object-root directory with another real directory immediately before the root descriptor open; backup must detect the device/inode mismatch and copy no object bytes. Test commit: `66f78c7`. The obsolete path-based copy branch has also been removed (source cleanup `5d9a132`).


## AI-2 database-path ancestry and dependency-lock hardening — 2026-11-16

- Merged PRs #1700–#1704: strict deployment preflight rejects symlinked parent components for configured control-plane/legal-corpus paths and tenant storage roots; runtime DatabaseRuntime rejects symlink components for control-plane, tenant-root and legal-corpus paths; tenant-catalog provisioning/resolution rejects symlinked storage-root ancestors; and the tenant connection router rechecks every path component before and after SQLite open. The router race regression swaps the tenant root for a symlink during SQLite open, including an outside hardlink to the original inode, and asserts the opened connection is closed and rejected.
- Bounded implementation status: **100%** for all five path-hardening tasks. Independent harnesses exercised: database-parent helper (3 expected outcomes), runtime path helper (4), catalog-root helper (3), preflight tenant-root helper (2), and SQLite-open parent-swap behavior (3). These are targeted isolated harnesses, not execution of the repository test modules.
- Regression tests were added to the existing workflow-registered modules: tests/test_deployment_preflight.py, tests/test_database_runtime.py, tests/test_tenant_catalog.py, and tests/test_tenant_storage.py. Repository test modules executed in this continuation: **0**; GitHub Actions jobs executed: **0**.
- Merged PR #1705: the Tests workflow now installs from requirements-py312.lock with --require-hashes; a workflow-contract regression prevents reverting to an unhashed direct-requirements install. Static dependency check: all 8 direct requirements satisfy their checked-in lock pins. Clean Python 3.12 installation and pip-audit remain unexecuted.
- Merged PR #1706: pypdf is pinned to 7.1.0 in both direct requirements and the Python 3.12 hash lock. The source-distribution and wheel hashes match PyPI's published SHA-256 values; the release page records verified provenance and Python >=3.10 support. This was not a pip-tools regeneration, clean install, or compatibility test. The stale Dependabot PR #1644 was closed as superseded because its branch was 820 commits behind current main; its update was re-applied on a fresh current-main branch.
- PR #1610 remains draft and is not merged. Its browser, responsive RTL/LTR, accessibility and lawyer-usability gates remain outstanding.
- Aggregate engineering estimates remain **AI-2 79.6%** and **whole project 75.3% provisional** pending a formal cross-workstream recalculation. These are implementation estimates, not test-pass rates or pilot-readiness scores. Live S3/KMS configuration, witnessed restore, clean Python 3.12 install/audit, repository tests, browser acceptance and independent security review remain open. Pilot/production remains **NOT READY**.


## Legal Research Phase 5 UI implementation — 2026-11-16

The following focused frontend changes were merged to `main`:

- PR #1711: new conversations remain client-side drafts until the first message is sent; conversation history starts collapsed; source inspector is hidden until a citation is selected.
- PR #1712: accessible segmented scope controls for Verified law, Firm documents, and Source catalog; the matter picker is visible only for Firm documents.
- PR #1714: question composer moved ahead of the thread; four bilingual example prompts; text-only empty state shown only when there are no messages; research-assistance/not-legal-advice label beside the input.
- PR #1715: one-line research explanation with a Learn more disclosure; compact paperclip upload panel gated on Firm documents scope plus selected matter; existing PDF/DOCX validation and upload endpoint retained.
- PR #1716: Correct / Partial / Wrong answer-rating buttons wired to the existing rating payload; admin View firm ratings and Export CSV actions moved into a closed overflow menu; global Search matters hidden on Legal Research; Conversations heading protected from wrapping.
- PR #1718: verified operational document count is read from the existing `/legal-review/coverage` endpoint only for users with `can_review_legal`; ordinary firm users are told that the count is reviewer-restricted. A zero count is stated plainly with the abstention behavior. A separate test-mode label appears only when an answer actually carries backend `trust_tier=source_matched`, and explicitly says it is not lawyer-reviewed.
- PR #1720: localized the single New conversation action and made the disabled paperclip tooltip state the missing scope/matter prerequisite.
- PR #1721: corrected malformed rating overflow-menu CSS selectors found during static review and added a selector regression contract.
- PR #1722: made the compact paperclip upload panel span the full composer width.
- PR #1724: corrected source-range delimiters in the new frontend regression methods and aligned the Partial-rating test with the Arabic button label.
- PR #1725: preserved compact wrapping example-question chips at mobile widths.
- PR #1726: kept the textarea, paperclip and Send control on one row at mobile widths, with helper text and upload panel spanning the composer.
- PR #1728: hid the Open document intelligence action and matter workspace outside Firm documents scope; switching scopes clears stale workspace content.
- PR #1729: added the four-case 1440px/390px English LTR/Arabic RTL visual-acceptance checklist. All screenshot, keyboard/focus, and lawyer-usability runs remain explicitly **NOT RUN**.
- Latest static review: complete inline frontend JavaScript parses with V8; the Arabic-literal scan found 1,466 literals and zero missing catalog entries. These are source-level checks, not browser or Python test execution.
- Follow-up Arabic-catalog scan found and corrected two missing normalized literals (`جزئي` and the trimmed verified-document status label); the current static scan reports zero missing Arabic literals, with unique catalog IDs and entries.

Validation and remaining gates:
- Connector-side static assertions passed for the changed source contracts, reviewer permission guard, Arabic catalog uniqueness/count/source-line references, and regression-test presence.
- The added Python regression methods have **not** been executed as repository tests. GitHub Actions was not relied upon because of the reported billing issue.
- Browser interaction, screenshot review at 1440px and 390px, English LTR and Arabic RTL, keyboard/focus checks, and lawyer usability review remain **NOT RUN**. Do not treat the UI as visually accepted until those checks are performed.
- Phase 5 implementation is estimated at **85%**; remaining work is primarily responsive visual QA and any defects found there, plus final confirmation of the status indicator against a populated authorized test corpus.
- Aggregate engineering estimates remain **AI-2 79.6%** and **whole project 75.3% provisional** pending a formal cross-workstream recalculation. These are implementation estimates, not test-pass rates or pilot-readiness scores. Pilot/production remains **NOT READY**.


## UI accessibility follow-ups — 2026-11-17

- Merged PR #1731: Legal Research upload disclosure now exposes a stable panel ID, `aria-controls`, and synchronized `aria-expanded` state; switching away from Firm documents closes the panel and resets its disclosure state.
- Merged PR #1734: Research upload outcomes now use polite live-list/list-item semantics. The mixed warning container no longer forces assertive `role=alert` errors inside a polite live region; per-message `status` and `alert` roles retain their intended urgency.
- Merged PR #1735: password-change mismatch and password-reuse validation now mark and focus the relevant field, associate it with the existing live status message, and clear invalid state when corrected.
- Independent source validation for these changes: V8 parsed the full inline frontend script; focused static assertions passed (8/8, 5/5 and 9/9 respectively). These are source checks, not repository test or browser acceptance results.
- GitHub Actions attempts on the changed heads concluded failure with empty job-step lists. No Python repository test module or Chromium/browser acceptance was executed by those runs; they do not establish code failure or test success.
- Legal Research Phase 5 remains **85% implementation estimate** pending exact-build responsive, Arabic RTL/English LTR, keyboard/screen-reader and lawyer-usability acceptance. Aggregate estimates remain **AI-2 79.6%** and **whole project 75.3% provisional**; these are not test-pass or release-readiness percentages. Pilot/production remains **NOT READY**.


## Case overview timeline — 2026-11-17

- Merged PR #1736 (`7e1203504b697006645926e3d99a911806148470`): added a chronological case-summary timeline for dated hearings, legal deadlines and tasks. Event types remain distinct; completed tasks retain their status. The view uses only case-detail records already returned by the authorized endpoint; filing/reminder events are omitted because the current payload does not provide them.
- Added semantic list/list-item and `time` elements, a bilingual empty state, two Arabic-review catalog entries, and a frontend regression contract.
- Independent validation: full inline JavaScript parsed with V8; the actual timeline helper executed against synthetic data and passed ordering, event-kind and invalid-date checks. GitHub Actions jobs failed before any test steps, so repository Python and browser acceptance remain unexecuted.


## Legal Research default-scope preference — 2026-11-17

- Merged PR #1737 (`4e232fc3b19c815628afa13056b5419e55f05fd7`): the selected Legal Research scope now persists in browser storage under a key scoped to the active firm and user. Only the three allowlisted scopes are restored; invalid values fall back to the verified-corpus default. Matter IDs and matter content are not stored by this preference.
- Added a frontend regression contract and updated the UX gap audit. Independent runtime harness executed the actual preference setup/persist code with synthetic local-storage state and verified restore, persistence, allowlist fallback behavior, and firm-key separation. Full inline JavaScript V8 parse and focused source assertions passed.
- GitHub Actions Tests and Browser acceptance jobs again failed before executing any steps; no repository Python or browser pass is claimed.


## First-run case list empty state — 2026-11-17

- Merged PR #1738 (`9d41bc5ef622161cc1c9421c1a8442376b4ed0c9`): the case list now distinguishes an unfiltered firm with no accessible matters from a filtered search with no matches. The first-run state provides a direct New case action; filtered no-results retains its neutral message.
- Updated the UX gap audit, Arabic native-review catalog and frontend regression contract. Catalog now contains 1,554 unique entries with unique IDs and Arabic strings.
- Independent validation: full inline JavaScript parsed with V8; source/catalog assertions and the four-state empty-state condition harness passed. GitHub Actions failed before any test steps; no Python/browser pass is claimed.


## First-run client list empty state — 2026-11-17

- Merged PR #1739 (`659b6f5cfdeb718b36ba42acb4a6e01a453b8657`): the client list now distinguishes an unfiltered empty firm from filtered no-results. Firm administrators receive a contextual Create client action; non-admin users do not. API load failures suppress the empty-state claim.
- Updated the UX gap audit, Arabic catalog source-line references and frontend regression contract. Catalog remains at 1,554 unique entries.
- Independent validation: full inline JavaScript parsed with V8; focused source/catalog assertions passed. GitHub Actions did not execute test steps; no Python/browser pass is claimed.


## Global matter-search keyboard shortcut — 2026-11-17

- Merged PR #1740 (`e98f28ef9e31a33616c2d21797488bfa9261aa30`): Ctrl/Cmd+K focuses and selects the global matter-search input, with `aria-keyshortcuts` metadata. The shortcut registers once, does not steal keystrokes from form/editable fields, and remains inactive on Legal Research where the global bar is hidden.
- Updated the UX gap audit and added a frontend regression contract. Independent validation included a V8 parse and a runtime harness that verified one-time registration, focus/select behavior, input-field guard and Legal Research guard.
- The broader command palette and global client/document search remain unimplemented. GitHub Actions did not provide an executed test step; no Python/browser acceptance is claimed.


## Active firm context in navigation — 2026-11-17

- Merged PR #1741 (`d96b506664a25cbe80ddedf2445a82e3add88252`): the primary navigation now visibly identifies the active firm's name even for single-firm users. The label is resolved against the active firm ID; if a multi-firm user's active firm cannot be resolved, no potentially misleading tenant label is shown. The existing multi-firm switcher is unchanged.
- Updated the UX gap audit and added a frontend regression contract. Independent V8 parse/source checks and a runtime harness covered active firm match, single-firm fallback, unresolved multi-firm state and semantic note rendering.
- Role/permission explanations remain an open UI gap. GitHub Actions did not execute test steps; no Python/browser acceptance is claimed.


## Localized active firm role context — 2026-11-17

- Merged PR #1742 (`507b4d62e5d5bb91f2105310dee81d34ddfb3fc9`): the active firm context now displays both firm name and localized membership role. Administrator and lawyer labels were added to the role map; existing lead/associate/junior labels remain intact. Unknown future roles retain a raw fallback.
- Updated Arabic catalog source-line references, UX audit and frontend regression contract. Catalog now contains 1,555 unique entries.
- Independent validation: full inline JavaScript parsed with V8; focused source/catalog checks and a runtime role-resolution harness passed for administrator and lawyer memberships. GitHub Actions did not execute test steps; no Python/browser acceptance is claimed.


## Casework form validation accessibility — 2026-11-17

- Merged PR #1743 (`84146a915787581b17167bf2cf225e97f33c8e24`): added shared field-error helpers that set `aria-invalid`, associate the existing live toast with `aria-describedby`, focus the invalid control, and clear state after correction.
- Applied the pattern to task titles, hearing dates, deadline rule/trigger and manual deadline title/date, firm holiday date/name, case notes, fee description/amount/paid, and invoice line descriptions/quantities/unit prices. Numeric fee and invoice line values are checked before submission.
- Updated the UX gap audit and added a frontend regression contract. Independent validation included V8 syntax parsing, a runtime harness for mark/clear behavior, and quantity parser checks. GitHub Actions did not execute test steps; no Python/browser pass is claimed.


## Display density preference — 2026-11-17

- Merged PR #1744 (`05b06a355258f031c45112cfddc3996c6671c7c5`): added Comfortable/Compact display density in Settings, persisted per firm/user. Compact spacing applies to cards, grids, rows, tabs and research content while retaining 44px minimum control height. Comfortable remains the fallback/default.
- Updated the Arabic review catalog and UX gap audit; catalog now contains 1,559 unique entries. Added a frontend regression contract.
- Independent validation: full inline JavaScript parsed with V8; density preference runtime harness verified compact restore and invalid/missing fallback; CSS checks confirmed the 44px control minimum. GitHub Actions Tests, Browser acceptance, CodeQL, dependency audit and safety regression all failed with **zero executed job steps**. No repository test or visual/browser pass is claimed; compact-mode visual review remains open.


## Reduced-motion accessibility preference — 2026-11-17

- Merged PR #1745 (`060cc5ee3b9460b496659ad9df51abd1bc3af99e`): Settings now offers System setting / Reduce motion, persisted per firm/user. The explicit override disables animations, transitions and smooth scrolling; the system preference remains respected by default. The existing OS media rule now disables animations as well as transitions.
- Updated the Arabic review catalog and UX gap audit; catalog now contains 1,563 unique entries. Added a frontend regression contract.
- Independent validation: full inline JavaScript parsed with V8; runtime harness covered explicit reduce, system and invalid-value fallback; CSS checks passed. GitHub Actions did not execute test steps; no browser motion/visual acceptance is claimed.


## Dashboard document-analysis quick action — 2026-11-17

- Merged PR #1746 (`a3e75627ebfba67ad9b7394668d76f6d156ea17d`): added a direct Analyze a document action to the dashboard hero, routed to the existing authorized Documents workspace. No backend endpoint or permission path changed.
- Updated the Arabic review catalog, UX gap audit and frontend regression contract. Catalog now contains 1,564 unique entries.
- Independent validation: full inline JavaScript parsed with V8; source/catalog checks passed for action placement and route target. GitHub Actions did not execute test steps; browser/dashboard acceptance remains open.


## Document-library first-run empty state — 2026-11-17

- Merged PR #1747 (`9b500def2b458e3b6940cc5306a73931fa4cd4b9`): a selected matter with no documents now offers a Choose files action only when the existing upload control is enabled. Global-library empty state, filtered no-results and permission-disabled states do not show a misleading upload CTA.
- Updated Arabic catalog source references, UX gap audit and frontend regression contract. Catalog remains at 1,564 unique entries.
- Independent validation: full inline JavaScript parsed with V8; source/catalog checks and a four-state upload-eligibility harness passed. GitHub Actions Tests, Browser, CodeQL, dependency and safety jobs all had zero executed steps; no repository/browser pass is claimed.


## UI implementation batch summary — 2026-11-17

- **17 focused UI PRs merged:** #1731, #1734, #1735, #1736, #1737, #1738, #1739, #1740, #1741, #1742, #1743, #1744, #1745, #1746, #1747, #1748 and #1749. Stale draft #1610 was closed as superseded; its branch was not merged. No open PRs remain at this checkpoint.
- **Implementation completion:** each of the 17 scoped changes is 100% merged to `main`. Seventeen corresponding frontend regression contracts are present, plus three backend client-search contracts. The full inline frontend script parses with V8; focused runtime harnesses covered timeline ordering, scope/density/motion preferences, keyboard search shortcut, active firm/role resolution, field-error behavior, permission-aware empty states and grouped matter/client/document search navigation.
- **Arabic UI catalog:** 1,570 entries; IDs and Arabic strings are unique. Catalog source commit tracks the latest UI source/catalog change.
- **Acceptance status:** no repository Python suite, Chromium/browser suite, CodeQL, dependency audit or safety regression has been demonstrated as passing in this batch. Inspected Actions jobs repeatedly had zero executed steps. Responsive RTL/LTR, keyboard, screen-reader, zoom, contrast, lawyer-usability and compact/motion visual review remain open.
- **Latest repository-recorded engineering estimates (not independently revalidated):** whole project 75.3%; AI-2 79.6%; Legal Research Phase 5 85%. These are project estimates, not test-pass or release-readiness percentages.
- **Release position:** continue implementation, but do not onboard real client data until the separately tracked security, tenant-isolation, backup/restore and operational acceptance gates have passed.


## Permission-scoped global client search — 2026-11-17

- Merged PR #1748 (`86f1704e6ea2edab2d429b9516fdd284aba90b22`): global search now searches matters and client profiles together. Added `GET /clients/search` before the dynamic client-ID route; it uses the existing tenant/membership-filtered `_client_payloads`, searches name/phone/email with Arabic letter and digit normalization, caps results, and returns only client ID/name.
- Client results navigate to the client workspace with the matched name prefilled. Added backend tests for membership/cross-firm isolation, minimal response fields, phone/email search, Arabic normalization and query length; added frontend navigation contract. Updated UX audit and Arabic catalog; catalog now contains 1,567 unique entries.
- Independent validation: full inline frontend JavaScript parsed with V8; backend route passed Python AST syntax validation; a Python logic harness passed name, phone, email, Arabic-letter, Arabic-digit, empty-query, limit and maximum-length cases. GitHub Actions Tests, Browser, dependency, safety and CodeQL jobs had zero executed steps; no full backend/browser pass is claimed.


## Global document search — 2026-11-17

- Merged PR #1749 (`d609fdf4e9f608ab7c3b1c6a9cba2426a7311112`): global search now queries the existing permission-scoped `/documents/search` endpoint alongside matters and clients. Results are grouped by type; selecting a document opens the Documents workspace with its matter preselected.
- Updated search placeholder/accessible labels, Arabic catalog, UX audit and frontend regression contract. Catalog now contains 1570 unique entries.
- Independent validation: full inline frontend JavaScript parsed with V8; runtime harness returned all three result groups and verified document navigation/matter preselection; existing document endpoint source was checked for firm and membership scope. GitHub Actions jobs all had zero executed steps; no browser/backend suite pass is claimed.


## UI implementation continuation — 2026-11-17

The following focused UI changes were merged to `main` during this continuation:

- PR #1731: Legal Research upload disclosure now exposes and synchronizes `aria-controls` / `aria-expanded`, and resets its state when leaving Firm documents.
- PR #1734: Research upload outcomes use polite list announcements while urgent per-item errors retain assertive alert semantics.
- PR #1750: Conflict-check short-query validation now presents an inline alert associated with the query field, focuses the field and clears the error after correction.
- PR #1751: Legal-review Pass outcomes with no evidence URL now show an associated inline alert and focus the evidence field; entering evidence or changing away from Pass clears the error.
- PR #1752: AI brief generation now identifies each missing firm/client authorization checkbox, focuses the first unchecked attestation and clears the error only after both are checked. The underlying consent requirements and API payload are unchanged.
- PR #1753: Legal-review history and event submission share accessible version-selection validation.
- PR #1754 and #1755: Legal Research document-workspace opening and save-to-matter actions share one accessible matter-selection error and recovery behavior.
- PR #1756: Research answer ratings now associate missing ratings and out-of-bound expected article IDs with inline validation, focus the first invalid control and clear errors after correction.
- PR #1757: Global search now supports a `>` command mode for filtering and opening the existing permission-gated navigation destinations. Normal matter/client/document search remains unchanged.

Validation performed independently in this batch: the complete inline frontend JavaScript parsed with V8 after the final merged UI changes; focused source assertions were added to `tests/test_frontend_ux_contract.py`. GitHub Actions runner allocation continued to fail before test steps, so the Python suite and browser acceptance are not claimed as passing. No live screen-reader, zoom/reflow, device or lawyer-usability acceptance was performed.

The previously recorded estimates remain unchanged pending exact-head automated and manual evidence: whole project 75.3%; Legal Research Phase 5 85%; UI/accessibility scorecard 45.3%. These are engineering estimates, not runtime-test or production-readiness percentages.


- PR #1759 extends the global-search `>` command palette with ArrowDown entry, wrapped ArrowUp/ArrowDown focus movement and Escape-to-close/focus-return. Command results continue to come only from the current role/permission-filtered navigation collection. Inline JavaScript syntax parsing passed; the browser keyboard interaction remains unexecuted because Actions runners are unavailable.


## Bounded legal-document timeline processing — 2026-11-23

- The date-mention timeline now applies independent document, per-document candidate, and global candidate-record scan ceilings. Defaults are 1,000 documents, 5,000 candidates per document, and 100,000 candidate records; each has a validated hard maximum.
- Results expose documents/candidate records inspected and an explicit `truncated` flag. Truncated timelines are explicitly incomplete and must not be treated as exhaustive; dates remain mentions requiring human context, not inferred legal deadlines.
- Regression tests cover each ceiling and invalid limits. Exact-head CI is pending; the preceding head's focused AI-1 source-trust job passed, while the repository-wide suite failed in the separate persistent document-classification contract test.
- No corpus adapter, client-data, database, or UI ownership was changed. No legal source was promoted to verified.


- Duplicate-document grouping now rejects oversized inputs rather than silently returning partial groups: defaults cap at 5,000 documents and 100,000 hash records, with validated hard ceilings of 20,000 and 500,000. The list-returning API intentionally fails closed on overflow because it has no truncation metadata envelope. Regression tests cover both ceilings and invalid limits; exact-head CI has not yet reported.

- Structured entity/event/relationship extraction now independently caps sentence-like spans inspected (default 10,000; hard maximum 50,000), reports `sentences_inspected`, and marks output truncated when later spans are skipped. This prevents a highly fragmented extracted document from forcing unbounded per-sentence regex work. Regression tests cover truncation and invalid limits.

- Text-diff generation now fails closed when a comparison would exceed the 200-segment output ceiling. Previously it stopped after 200 segments and silently omitted later differences, which could mislead a reviewer. The existing list return shape is preserved for ordinary comparisons; overflow raises a clear `ValueError`. A regression test exercises a deliberately fragmented diff.

- Page-provenance indexing in both review-candidate and structured-candidate extraction now has a 20,000-marker ceiling. Inputs exceeding it fail closed instead of allocating an unbounded offset index or risking incomplete page attribution. Regression tests cover both public extraction paths.


## 2026-11-24 maintenance checkpoint

- Open pull-request queue checked: zero open PRs. Work in closed PR branches is not represented as merged and must be recovered deliberately before reuse.
- Fixed the OCR importer test double in `tests/test_import_laws_bundle.py`: its mocked page now supplies finite positive page geometry required by the production pre-render pixel-limit guard. Commit: `cdc415d6bf5c4d267f854ba64129d6b3076f5f44`.
- Exact-head workflow lookup for that direct-main commit returned no PR-triggered workflow runs. The fixture correction is committed, but its test is **not yet runtime-verified**.
- Release decision remains **NOT READY**. Do not infer legal verification, operational readiness, or test success from a zero-PR queue. Lawyer review, source rights/currentness, clean Python 3.12 locked-environment test execution, browser/device acceptance, and witnessed backup/restore remain separate release gates.


## 2026-11-24 task completion dashboard

Percentages below describe the named deliverable only. They are not a project-wide release-readiness score. “Implemented” does not mean runtime-tested, lawyer-approved, or production-ready.

| Assigned deliverable | Implementation | Validation / acceptance | Remaining work |
|---|---:|---:|---|
| Open PR queue cleanup | 100% | 100% (GitHub open list returned zero) | Keep changes on main or leave no PR open; do not equate closed PRs with merged work |
| Auth-cookie expiry on middleware-generated 401 responses | 100% | 0% | Regression test added and registered; execute on exact main SHA |
| OCR importer page-geometry test fixture | 100% | 0% | Test execution still unavailable |
| Client-wide extracted-text search | 100% | 0% | #1904 is merged; run exact-head tenant/membership tests and browser acceptance |
| Passage annotations | 0% on main | 0% | Closed #1905 branch contains migration/API/UI work; not copied because it is a broad, unvalidated integration. Recover in isolated slices |
| Legal evaluation question inventory | 100% structural draft (116 items) | 0% lawyer-approved labels; 0% measured retrieval metrics | Obtain reviewer-approved article/answer labels and execute real retrieval runs |
| Gazette importer/operator workflow | 100% code and handoff artifacts | 0% real authorized source import | Requires lawful source text and truthful source/permission metadata |
| Egyptian legal corpus readiness | 7% evidence-backed readiness (existing estimate) | 0% lawyer-verified release set | Acquire complete primary texts, establish rights/currentness, and obtain qualified Egyptian lawyer sign-off |
| Source-matched firm-test retrieval | 100% fail-closed gate implementation | 0% real candidates returned | Connect the authorized evidence adapter and test against a rights-cleared source; keep disabled in production |
| Backup/restore release acceptance | Implementation hardening ongoing | 0% witnessed end-to-end restore drill | Run controlled isolated backup/restore and verify recovered tenant data |
| Physical phone/desktop acceptance | 0% | 0% | Manual Arabic RTL/English LTR testing on real target devices |
| Small-firm pilot gate | 0% accepted | 0% | Complete onboarding, data-isolation, document workflow, backup, and lawyer-review gates before inviting a firm |

#### Changes made in this continuation

- Main commit `6cf203f`: mark requests whose authentication dependency clears cookies, then reapply the expiry headers to the final response created by middleware after an `HTTPException`.
- Main commit `74f0ae8`: add a focused async middleware regression proving the final 401 contains expiry cookies for `lc_session`, `lc_csrf`, and `lc_firm`.
- Main commit `f9c765f`: register that regression in `.github/workflows/tests.yml`.
- Static source verification confirms the fix, all three invalid-session paths, the regression file, and workflow registration are present on main. No PR-triggered workflow run was returned for the exact commit; **no test pass is claimed**.


### Recovered legal acquisition tranche — 24 November

Recovered and committed the document-only portions of closed acquisition PRs directly to `main`, avoiding reopening PRs or merging unrelated test/UI changes:

- 19 Egyptian decisions/instruments plus one official CPD-rules source document, covering medical liability/insurance, medical-practice renewal, building reconciliation, environment, tourism, housing and planning/heritage.
- Added complete or partial Arabic text captures where present, official source URLs where available, and explicit missing-annex/Gazette-image/currentness limitations.
- Secondary reproductions remain explicitly provisional. No `verified`, `lawyer_reviewed`, or `rights_cleared` flags were promoted. These are evidence files, not yet imported into the searchable legal corpus.
- Recovered sources include an official FRA-hosted seven-page PDF text capture for Decision 272/2025; official Amiri Press searchable text for multiple 2026 decisions; and secondary text captures where the primary Gazette scan was not obtained.
- Additional main commits: `58862fc`, `d365f43`, `db2d4ed`, `f3d5a0e`, `13d6ffe`, `aa39ad0`, `8bcf593`, `d5332c4`, `6e64b95`, `3a176a8`, plus explicit trust-flag commits `389f542`, `8c2c199`, `4e679f8`.
- PR #1901's unrelated classification/UI/test changes were not copied; only its standalone legal-evidence document was recovered. No open PR was created.

The next unblocked acquisition step is to add provenance metadata and deduplication checks for these evidence files, then move only rights-cleared, source-backed text through the existing importer. Primary Gazette page acquisition and lawyer review remain external evidence gates, not tasks to simulate.


## 2026-11-24 continuation — legal acquisition recovery and safe mainline fixes

This continuation expanded the earlier recovered tranche. Across closed, unmerged research branches, 38 new evidence/research Markdown files were recovered or created directly on `main`; existing acquisition/index files were also updated. This is a file-recovery count, **not** a count of complete laws or verified instruments. The recovered material spans labour/employment, OSH, social insurance/pensions, waste/environment, traffic, health, housing/planning, tourism and university regulation. Three research entry points were updated so the material is discoverable.

The recovered material includes:
- Labour Decisions 48–50, 74–75/2026 and Decisions 266, 272, 279, 288, 346/2025, plus the broader issue-290/291 acquisition tranche.
- OSH Decisions 249–252/2026 source and text supplements; social-insurance/pension instruments including 5218/2026, Presidential Decree 271/2026 and NOSI Decision 2900/2026.
- Waste/environment Decisions 1113–1114/2024, 120/121/151/2025 and 342/346/2025; PM Decision 2466/2024 and its Article 13 bis.
- Health instruments including Decisions 149/2026, 444/2025, 272/2025, 280/2026, PM Decision 2603/2021, and PM Decision 2856/2024.
- Traffic Law 17/2024 amendment extracts, Presidential Decision 809/1975 issuing text, and additional housing/state-ownership/planning decisions from 2026.

The main research index now extends through items 27–41; the Labour harvest index now extends through items 97–98. Source quality remains per-instrument: official searchable text, official-hosted PDF text layer, official catalogue metadata, secondary transcription, partial excerpt, and missing annex are kept distinct. Duplicate/overlapping source notes are not counted as separate verified instruments.

### Updated completion view

| Work package | Completion now | Remaining boundary |
|---|---:|---|
| Recover accessible closed-PR acquisition artifacts | 100% of the reviewed/recoverable tranche | Other closed branches still require individual review; no blanket merge |
| Add recovered evidence to main and index it | 100% for the 38-file tranche above | These files are not yet imported into the searchable legal corpus |
| Legal source trust controls | 100% for the newly recovered labour files; explicit flags added | Other domain files retain their own source-specific limitations; no rights clearance inferred |
| National Egyptian legal-content coverage | Existing estimate remains about 1.5% (denominator unknown) | National inventory is incomplete; no defensible total-universe denominator |
| Labour-domain coverage | Existing provisional estimate remains about 70% | Coverage is not proof of completeness, currentness, source rights or lawyer approval |
| Legal evidence readiness | Existing estimate remains about 7% | No verified production-ready Egyptian law is claimed |
| Authentication-cookie hardening | 100% implementation | Regression test committed/registered, execution pending |
| Client-wide document search | 100% implementation (PR #1904 merged) | Runtime tenant/membership and browser acceptance pending |
| Passage annotations | 0% integrated on main | Broad unvalidated branch work intentionally not copied wholesale |

**Validation:** The auth-cookie middleware fix, its regression file, and workflow registration were re-fetched from main and statically confirmed. Hosted workflow lookup returned no PR-triggered run for the exact commit; tests remain unexecuted. The new legal evidence files were re-fetched and checked for explicit trust flags where applicable; no lawyer-review or verified status was promoted.

**Next unblocked work:** continue recovering standalone source-text artifacts from closed research branches, deduplicate instrument IDs against the current legal-evidence corpus, and improve per-instrument provenance metadata. Do not spend cycles retrying unavailable CI, request-copy-gated Gazette PDFs, or lawyer sign-off.


### Remaining closed branches deliberately not integrated

- **#1905:** the client-wide search portion is redundant with merged #1904. Passage-annotation migration/API/UI changes remain absent from main; the branch mixes those with a broad app/UI/test/workflow delta. Do not copy wholesale without an isolated review and executable migration/API/UI regression.
- **#1908:** broad pilot-stabilization branch overlaps app, static UI, backup/restore, billing, route-auth and browser acceptance. It had conflicts and no exact-head runtime evidence; do not force-integrate it.
- **#1906:** mobile navigation work is superseded by the already-merged #1907 correction; do not duplicate.
- **#1837:** Law 14/2025 Gazette comparison remains a quantitative/provisional exercise, not lawyer verification. Do not change trust flags or import the comparison as operative law.
- Other recent closed unmerged PRs were inspected for standalone legal-evidence artifacts. Their recoverable documents were copied selectively; unrelated app/UI/tests and duplicate files were left untouched.


### Open GitHub issue acceptance map — reviewed 24 November

These are open because they require external acceptance evidence, not because their core implementation is absent. I am not retrying the blocked work in this session.

| Issue | Implementation | External acceptance | Why it remains open |
|---|---:|---:|---|
| #95 Research Results / Source Inspector | 100% | 0% | Exact-build manual bilingual/accessibility acceptance and lawyer usability study |
| #474 Deadline reminders | 100% | 0% | Real SMTP provider, staging two-firm runtime, service-manager deployment and outage rehearsal |
| #93 Corpus Coverage / Provenance dashboard | 100% | 0% | Exact-build manual accessibility review and real source/counsel evidence |
| #473 MFA and self-service recovery | 100% | 0% | Deployment secret provisioning, two-admin recovery rehearsal and independent security review |
| #475 Source-to-release legal gate | 100% governance implementation | 0% source/legal release | Lawful source bytes, source-specific reuse rights, qualified counsel review and approved benchmark |
| #886 S3/KMS/IAM purge and recovery | 100% code implementation | 0% live AWS acceptance | Real account/bucket/KMS/IAM configuration, independent no-writer test and witnessed restore/purge drill |
| #1903 Source-match evidence persistence | 0% integration | 0% | Shared-corpus/DB adapter ownership and source permission prerequisites; keep fail-closed and do not enable |

Percentages are scoped to the described implementation or acceptance phase. They do not mean the overall product or legal corpus is ready. Do not close these issues until their listed evidence is attached.


### 2026-11-24 repository navigation audit

- Checked every relative Markdown target linked from `docs/research/egypt_national_legal_research_index_2026-11-17.md`; all 68 unique local targets resolve on `main`. One in-page anchor was excluded from file-existence checks.
- Checked all 94 unique relative targets in `docs/research/README_labour_law_harvest.md`; found one broken filename for Decision 269/2025, corrected it to the existing `decision_269_2025_labour_market_central_databases.md`, and confirmed all 94 targets now resolve.
- This was a repository navigation/documentation fix only; no legal status or source-trust flags changed.


### 2026-11-24 trust-label consistency pass

- Added explicit `lawyer_reviewed: false`, `verified: false`, and `rights_cleared: false` fields to the recovered Decision 269/2025 note, the PPP Decision 3660/2026 capture, the six November 2026 housing/planning/state-ownership captures, eight October 2026 health/housing/tourism captures, and four environment/waste acquisition notes.
- This closes a metadata-consistency gap: several documents already described themselves as provisional in prose but did not expose all three machine-readable flags together.
- No source was promoted to verified, no rights clearance was inferred, and no production importer was enabled.
- The affected records were committed directly to `main`; no PRs were opened. GitHub reports zero open PRs.


### 2026-11-24 acquisition-register structural QA

- Parsed the national and labour acquisition CSV registers using quote-aware CSV checks. The 12-column initial statute register had five historical rows (EG-0401–EG-0405) missing the two trust columns; added explicit `lawyer_reviewed=false` and `rights_cleared=false` to each.
- The 11-column full-text inventory had nine malformed rows: FT-0142 lacked its full-text-status cell, and FT-0181–FT-0188 lacked the annex/forms-status cell. Restored the missing field(s) without changing their source or validation-gap statements.
- Rechecked both repaired files: all nonblank rows now match their header widths (initial statute register: 12 columns; full-text inventory: 11 columns). Other checked acquisition CSVs had consistent row widths.
- These are schema/metadata repairs only. They do not validate legal substance, currentness, Gazette authenticity or reuse rights.


### 2026-11-24 passage annotation PR disposition

- Draft PR #1910 was discovered after the earlier zero-open-PR check. It contained firm-scoped passage annotations, immutable notes, migration 0025, API/UI changes and tests, but GitHub reported `mergeable=false`; exact-head Python tests, migration rehearsal and browser acceptance had not run.
- Closed #1910 unmerged to honor the zero-pending-PR requirement and avoid force-merging an unvalidated migration/API/UI change. No part of this branch was copied into `main`.
- This is an intentionally deferred implementation, not a completed feature. It should only be reconsidered when the branch can be rebased cleanly and its exact-head two-firm/two-case tests and browser acceptance can actually be executed.


### 2026-11-24 end-of-pass completion snapshot

| Workstream | Completion / state | Next non-blocked work |
|---|---:|---|
| Open pull requests | **0 open** | Keep direct-main changes small; no unvalidated PRs left open |
| Recovered legal evidence files and index links | 100% of reviewed tranche | Continue only with distinct, accessible source text; deduplicate before adding |
| National research-index links | 68/68 unique local targets resolve | Keep new links checked at commit time |
| Labour research-index links | 94/94 unique local targets resolve after repairing Decision 269/2025 | Keep new links checked at commit time |
| Recovered evidence trust-label consistency | 20 cross-domain notes updated in this pass; labour and other earlier recovered notes carry explicit flags where added | Do not promote any record without primary-source and rights/counsel evidence |
| Initial statute register structure | 511 data rows; 0 ragged rows; 12 columns | Continue source acquisition and row-level deduplication |
| Full-text priority inventory structure | 185 data rows; 0 ragged rows; 11 columns | Fill genuine acquisition gaps, not placeholder legal text |
| Other checked acquisition CSVs | No column-width defects found | Expand QA only when new CSV data is added |
| National legal-content coverage | Existing estimate ~1.5% (denominator unknown) | Broaden source-backed full-text collection; the national universe remains unenumerated |
| Labour-domain coverage | Existing provisional estimate ~70% | Obtain missing implementing instruments/annexes and primary Gazette comparisons |
| Legal evidence readiness | Existing estimate ~7% | No verified production-ready law is claimed |
| Client-wide document search | 100% implementation; runtime acceptance pending | Needs real two-firm/two-case runtime test |
| Passage annotations | Not integrated; PR #1910 closed unmerged (mergeable=false) | Reconsider only when exact-head migration/API/UI tests and browser acceptance can run |
| Security, reminders, source-release and AWS acceptance | Implementation reported complete in earlier checkpoints; external acceptance remains 0% | Do not repeat blocked deployment/credential-dependent tasks in this pass |

**Test status:** repository-level source and data-shape checks were performed through GitHub file reads. Python suites, migration rehearsal, browser acceptance and production deployment tests were not run; no test pass is claimed. The exact #1910 head was explicitly not mergeable and remained unvalidated, so it was closed unmerged. Current open-PR count was rechecked as zero.

### 2026-11-24 follow-up — legacy labour text and UI safety fixes

- Added a complete three-article Arabic transcription of Ministerial Decision 217/2003 from a secondary Gazette reproduction. The official Ministry PDF locator is recorded but was not downloaded; the issue number differs between secondary indexes (227 vs 277), so issue 227 is retained provisionally from the page reproduction pending official-image confirmation.
- Recorded the 2014 Supreme Constitutional Court Case 21/30 effect: Article 2 of Decision 217/2003 fell; do not treat its old national service catalogue as operative. Article 1 and Article 3 were not separately shown repealed in this pass.
- Captured the three operative articles of Decision 215/2003 from secondary text. Its preamble contains an unrelated licensing-committee fragment; the official Ministry PDF retrieval timed out, so the preamble and issue metadata remain unverified.
- Captured four articles of repealed Decision 214/2003 and thirteen articles of repealed Decision 216/2003 from the same secondary compilation. Decision 16/2012 Article 14 repealed both; the 2014 Constitutional Court ruling additionally invalidated Decision 216 Article 2 item 1 and Article 7. Do not use the 2003 board/financial rules as current.
- Captured the complete 15-article text of Decision 16/2012 from Laweg (secondary legal portal), Gazette issue 43, 22 Feb 2012. Article 14 repeals Decisions 214/216; Article 2 references Decision 217 (whose Article 2 fell in 2014); Articles 8–9 state the predecessor EGP8 annual minimum and quarterly payment schedule. Currentness under Law14/2025 Article273/Article11 transition remains for counsel review.
- Registered exact DSpace Gazette item metadata for PM Decisions 3356/2026 and 3561/2026. Both original Gazette PDFs remain request-copy restricted; collection and commercial reuse remain blocked. Decision 3356 secondary text remains unverified against official bytes.
- Source permission register now has 199 unique records. A structural check found 0 duplicate IDs, missing required fields, invalid permission enums or malformed source/related-source URLs. This was a structural audit, not the repository's Python validator run.
- Tightened the Legal Research answer/source trust labels: only `source_matched` and `unreviewed` tiers are accepted as source-level badges; generic/legacy `verified` no longer implies lawyer approval. A `Lawyer-verified` badge now requires the backend's `verified_operative_text` status plus the qualified-counsel attestation marker in the latest review evidence; this supersedes the earlier UI-only alias mapping. The Python/frontend test remains unexecuted.
- Fixed the global document-library tabs so “Needs review” and “Processing” render only their filtered rows and calculate page stats from those visible rows. Added frontend contract coverage.
- Fixed an acquisition-readiness CLI test that patched `MODULE.os.open` even though the shared `os.open` belongs to the source-permission validator module.
- Closed draft PRs #1911 (passage annotations) and #1912 (fee/invoice labels) unmerged. Both branches are preserved; neither was merged. The earlier tested heads had a red frontend UX contract suite, and exact-head validation did not run after the latest branch updates. Passage annotations remain unintegrated.
- Legacy transition CSV now has 118 nonblank rows, 10 columns, and no ragged rows. National and labour acquisition registers remain 511 rows/12 columns and 59 rows/11 columns, respectively, with consistent widths.
- No law was promoted to `verified` or `lawyer_reviewed`; no rights were cleared. The legal evidence readiness estimate remains ~7%, labour collection remains ~70% provisional, and pilot acceptance remains 0%.

**Test status:** static JSON/CSV structural checks and source inspection only. No exact-head Python suite, migration rehearsal, browser acceptance or production deployment test is claimed.


## Manual follow-up — 2026-11-24

- Refreshed `docs/BLOCKERS.md` with the billing-blocked manual checkpoint and current source-permission state counts.
- Source permission register static count: **199 sources**; **199/199** have unique non-empty IDs. Collection permission: **186 unknown (93.5%)**, **9 explicitly not allowed absent exception/license (4.5%)**, **4 limited (2.0%)**. Commercial reuse: **185 unknown (93.0%)**, **7 require prior written permission per published terms (3.5%)**, **3 not allowed absent exception/license (1.5%)**, **4 limited (2.0%)**. These percentages are status distribution only, not source availability or clearance.
- No permission values, legal-review labels, or trust flags were upgraded. Validator/test execution remains unverified because no runtime was available and Actions billing remains blocked.
- Release readiness remains **NOT READY**. The practical next gate is an authorized local Python 3.12 environment to run locked install, security checks, targeted/full tests, and browser acceptance; real lawyer review and pilot-user acceptance remain separate external gates.

### 2026-11-24 follow-up — National Food Safety Authority legal framework

- Added the full 19-article Arabic text acquisition record for Law 1/2017, based on an Official Gazette reproduction hosted by FAOLEX and corroborated by the Amiri Press searchable-text record.
- Added the complete 30-article Executive Regulation under Prime Minister Decision 412/2019 from the Official Gazette PDF hosted by the Egyptian Customs Authority; the official Cabinet announcement independently confirms the regulation's eight chapters and 30 articles.
- Added national research-index sections 55–56 and linked both evidence records.
- Substantive retrieval crosswalk now connects NFSA licensing, food-trading controls, import/export inspection, rejected-food powers, grievances and enforcement with the September 2026 EEAA rejected-consignment operational report and the waste-law instrument chain.
- These are primary-text acquisition records, not consolidated current law. Gazette page-image QA, later amendments/Board technical rules, qualified lawyer review and commercial reuse clearance remain outstanding. No record was promoted to `verified`.
- No Python suite, importer or browser test was run; GitHub Actions billing remains unavailable. These changes were committed directly to `main`; no PR or CI pass is claimed.

### 2026-11-24 manual open-PR cleanup

- Rechecked the user's recent open PRs after direct-main evidence work and found four draft PRs that were not recorded in the earlier zero-open snapshot: #1913, #1918, #1921 and #1929.
- Closed all four **unmerged** to restore the no-pending-PR state without force-merging changes whose exact-head Python/frontend/browser acceptance had not run or whose branch was reported non-mergeable.
- Preserved their branches and reviewable work; closure does not mean the code is integrated:
  - #1913 — empty URL-fragment rejection in source-permission validation; narrow fix, but test and validator were not run.
  - #1918 — document-review draft navigation guard; broad frontend navigation changes, V8 syntax/static assertions only.
  - #1921 — review-history scope/truncation disclosure; frontend source assertions only.
  - #1929 — partial document-analysis recovery; frontend source assertions only.
- No AI-2 code from these branches was copied to `main`. Do not report these changes as shipped. Reconsider individually only after rebasing and running exact-head focused tests plus relevant browser/two-firm acceptance.
- GitHub Actions were not triggered. No test pass is claimed.

### 2026-11-24 follow-up — NFSA acquisition register integration and CSV structural check

- Updated existing national-register record EG-0060 for Law 1/2017 with the newly located Gazette text source, Amiri Press corroboration and explicit remaining amendment/currentness work.
- Added PM Decision 412/2019 as EG-0513, linked to Law 1/2017.
- Added full-text inventory records FT-0202 (Law 1/2017) and FT-0203 (Decision 412/2019).
- Reparsed both CSV files with quote-aware structural checks after the writes: national statute register **512 data rows / 12 columns**, priority full-text inventory **187 data rows / 11 columns**; duplicate IDs and ragged rows were checked separately. The detailed result is recorded in this session's validation output; no legal-content validation is implied.
- The new records remain unreviewed and not rights-cleared. No national coverage percentage is increased from these two instruments because the denominator and currentness universe remain incomplete.

### 2026-11-24 follow-up — NFSA Board Decision 11/2020 acquisition

- Located the full searchable text layer of NFSA Board Decision 11/2020 and its integral basic food-safety requirements annex in a PDF hosted on the NFSA official domain. The Proceedings masthead identifies issue 141 supplement (A), 24 June 2021. The PDF itself states the electronic image is not valid for circulation; this is a research copy, not a certified copy.
- Added evidence note, index section 57, national register record EG-0514 and priority full-text record FT-0204. The record covers PRPs/HACCP, traceability/recall, operator duties, hygiene, storage, packaging, water, records, transport and labelling, while preserving OCR/RTL and currentness limitations.
- Register structural recheck after adding the instrument: statute register **513 data rows / 12 columns / 0 ragged rows**; priority full-text inventory **188 data rows / 11 columns / 0 ragged rows**.
- **Newly surfaced data-integrity issue:** the statute register currently has 15 duplicated instrument IDs (15 ID values duplicated; 15 excess duplicate rows), and the priority full-text inventory has 4 duplicated inventory IDs (4 ID values duplicated; 4 excess duplicate rows). The collisions predate the new EG-0514/FT-0204 entries. No automatic re-key was attempted because existing evidence notes and crosswalks may reference the colliding IDs. Treat ID-based joins as unsafe until a controlled remapping updates every reference.
- The three new NFSA records EG-0060, EG-0513 and EG-0514 are distinct and each maps to its intended full-text record. No source trust flag or lawyer-review status was upgraded.

### 2026-11-24 manual merge — PR #1932 bounded document review query

- Reviewed PR #1932's app.py diff: the prior endpoint loaded every review event for a document/case/firm and reduced them in Python; the replacement groups by chunk and joins to MAX(id) under the same document, case and firm predicates, returning only the latest event per chunk.
- Independently executed the proposed SQL against an in-memory SQLite fixture containing two versions for one chunk, a second chunk, another document and another firm. Result was exactly [(101, 'needs_recheck'), (100, 'corrected')]; tenant/document scoping held.
- Marked the draft ready and manually squash-merged after the head was refreshed; merge commit ce017aee4e66adfdbe35d470958b95f6c1688687. Fetched main afterward and confirmed the aggregate query and regression test file are present.
- Full repository tests and app integration/browser tests remain unexecuted; GitHub Actions billing remains unavailable. This is a targeted SQL fixture validation only, not a full application test pass.
- This is AI-2-owned app.py work; no legal retrieval, corpus, DB schema or migration change was made.

### 2026-11-24 current progress snapshot after this pass

| Workstream | Current estimate | Change this pass / remaining gate |
|---|---:|---|
| Legal Research engineering | 65% | No engineering completion claimed; local Python/runtime validation still needed |
| Legal-source acquisition/evidence workflow | **33%** | Up from 32%: acquired NFSA Law 1/2017, PM Decision 412/2019 Executive Regulation, NFSA Board Decision 11/2020 text layer, and EEAA September 2026 committee currentness update |
| Retrieval evaluation | 5% | No lawyer-approved benchmark or measured quality rates yet |
| Integration/regression validation | 25% | Targeted SQLite SQL fixture run for #1932; full suites/browser/two-firm acceptance remain unrun |
| National legal-content coverage | ~1.5% (rough estimate; denominator unknown) | Unchanged; cannot infer national coverage from a small acquisition tranche |
| Legal evidence readiness | ~7% | Unchanged; no newly acquired instrument has lawyer sign-off/currentness and rights clearance |
| Small-firm pilot readiness | ~35% | Unchanged; external pilot acceptance and release gates remain open |

**Repository state:** 0 open PRs at final check. PR #1932 manually merged and verified on main; PRs #1913, #1918, #1921 and #1929 closed unmerged. GitHub Actions remain blocked by billing. Register structure is 513 statute rows / 12 columns and 188 full-text rows / 11 columns, with zero ragged rows but 15 duplicated statute IDs and 4 duplicated full-text IDs still requiring controlled remapping.

### 2026-11-24 follow-up — national research identifier and event-ledger repair

- Completed a controlled cross-file reconciliation of the national instrument register, full-text inventory, instrument classification and historical article-version events. Full mapping and limits are recorded in `docs/research/instrument_id_collision_reconciliation_2026-11-24.md`.
- Preserved EG-0395–EG-0405 for the real-estate amendment chain and EG-0406–EG-0409 for PM Decision 3660/2026 and FRA Decisions 3195/2026, 3303/2026 and 3132/2026. Restored missing register rows for EG-0407–EG-0409.
- Reassigned the five labour/worker-priority collisions to EG-0515–EG-0519 and the later state-property/public-business/water/biosafety/tax collisions to EG-0520–EG-0533. The PM Decision 3660/2026 duplicate was folded into canonical EG-0406. Updated Law 76/2026's cross-reference to EG-0531.
- Reassigned the duplicate later full-text inventory keys FT-0112–FT-0115 to FT-0205–FT-0208.
- Repaired a malformed triple-quoted FT-0109 CSV row; its acquisition key now resolves to EG-0335.
- Repaired four historical-event rows EV-0110–EV-0113 that had each been wrapped as one quoted CSV field. Normalized 203 additional event rows that lacked the `text_status` field by inserting the explicit placeholder `not separately recorded in source row` while preserving the existing notes.
- Post-write structural checks: register **516 rows / 12 columns / 0 ragged / 0 duplicate IDs**; full-text inventory **188 / 11 / 0 / 0**; classification **412 / 5 / 0 / 0**; historical-event ledger **350 / 12 / 0 ragged**. Inventory and classification have zero orphan keys; historical events have zero orphan national IDs after excluding seven intentional `EG-CASE-*` fixtures.
- These are data-integrity improvements only. No legal verification, currentness, rights clearance, lawyer sign-off or retrieval-quality improvement is claimed.

### 2026-11-24 progress delta after identifier and review-race work

| Workstream / task | Previous | Current | Delta | Basis |
|---|---:|---:|---:|---|
| Legal Research engineering | 65% | 65% | 0 pp | No new retrieval-engine code or full Python validation in this pass |
| Legal-source acquisition/evidence | 33% | 33% | 0 pp | This pass repaired identity and evidence-index integrity; it did not add a new complete legal source |
| Retrieval evaluation | 5% | 5% | 0 pp | No lawyer-approved expected answers or measured retrieval metrics added |
| Integration/regression validation | 25% | **27%** | **+2 pp** | Targeted SQLite stale-review compare-and-swap behavior checked; four CSV datasets reparsed and cross-linked after repairs; no full suite/browser acceptance |
| National legal-content coverage | ~1.5% | ~1.5% | 0 pp | No defensible national denominator; no coverage increase claimed |
| Legal evidence readiness | ~7% | ~7% | 0 pp | No lawyer sign-off/currentness/rights clearance gained |
| Small-firm pilot readiness | ~35% | ~35% | 0 pp | No live firm acceptance or pilot gate completed |

**Completed task deltas**
- Identifier collision remediation: 0% → **100% for the four targeted datasets** (register, inventory, classification, historical-event ledger); duplicate keys and ragged rows are now zero in all four.
- Inventory/classification cross-reference repair: 0% → **100% for the audited key joins**; zero orphan inventory or classification IDs.
- PR #1933 stale-review race guard: open draft → **merged on main** at `e3c1d13abd9dd0e590fef7d1d7a5095e24b890e9`; targeted SQLite fixture confirmed stale source rowcount 0 and current source update rowcount 1. Full app suite/browser acceptance remains outstanding.
- Pending PR count: 1 → **0**. No open PRs at final check.

### 2026-11-24 follow-up — NFSA food-import instrument acquisition

- Acquired full Arabic text of NFSA Board Decision 6/2020 (11 articles) from Appendix II of USDA FAS GAIN report EG2020-0044; WTO TBT notification G/TBT/N/EGY/276 also identifies the NFSA-hosted Arabic PDF.
- Acquired full Arabic 21-article text of NFSA Board Decision 7/2020 from FAOLEX's Gazette-text PDF reproduction, with USDA FAS explanatory/translation support and official Customs catalogue metadata.
- Added evidence notes, index sections 58–59, register IDs EG-0534/EG-0535, full-text records FT-0209/FT-0210 and classification rows.
- Decision 6 publication issue/date conflict is explicitly quarantined: USDA report metadata says issue161 (تابع), 16 July 2020, while the Arabic appendix text layer reads issue111 (تابع), 16 June 2020. Do not cite the date as verified until the original Gazette page is checked.
- Decision 7 Article 21 says six months after publication; USDA report gives 13 March 2021 as planned commencement. The discrepancy and any Board renewal require primary-source/currentness review.
- Neither decision is lawyer-reviewed, currentness-consolidated, rights-cleared or marked verified.

### 2026-11-24 progress delta after NFSA import-control acquisition

| Workstream | Previous | Current | Delta | Evidence / remaining gate |
|---|---:|---:|---:|---|
| Legal Research engineering | 65% | 65% | 0 pp | No retrieval-engine code change or full Python suite |
| Legal-source acquisition/evidence | 33% | **34%** | **+1 pp** | Two additional full Arabic instrument texts acquired: NFSA Decisions 6/2020 and 7/2020; still not currentness- or lawyer-reviewed |
| Retrieval evaluation | 5% | 5% | 0 pp | No approved ground truth or actual retrieval metrics |
| Integration/regression validation | 27% | 27% | 0 pp | Register/inventory/classification/event-ledger structural and key-join checks remain clean; no new app suite/browser test |
| National legal-content coverage | ~1.5% | ~1.5% | 0 pp | Denominator remains unknown; no defensible national coverage change |
| Legal evidence readiness | ~7% | ~7% | 0 pp | Source text acquisition does not satisfy currentness, rights or lawyer sign-off |
| Small-firm pilot readiness | ~35% | ~35% | 0 pp | No live firm acceptance or pilot gate |

**Current structural validation:** register 518 rows / 12 columns; full-text inventory 190 / 11; classification 414 / 5; historical event ledger 350 / 12. All four have zero ragged rows and zero duplicate IDs. Inventory, classification and historical-event joins have zero orphan national instrument keys (seven intentional EG-CASE fixture keys excluded from national-key checking). Open PRs: zero.

### 2026-11-24 follow-up — NFSA Decisions 8/2020 and 9/2020

- Acquired and page-image inspected the official Customs-hosted three-page signed Arabic scan of NFSA Board Decision 9/2020. Transcribed its administrative, port-service, sample coding/transport and laboratory fee categories; the exact Gazette issue/effective date remains to be matched.
- Acquired and page-image inspected the official Customs-hosted two-page Gazette scan of NFSA Board Decision 8/2020. It expressly sets a temporary 25% inspection framework for specified white-list raw materials and finished goods under Decision 2/2020, with an expiry date of 31 October 2020.
- Added evidence records, index sections 60–61, register IDs EG-0536/EG-0537, inventory IDs FT-0211/FT-0212 and classification rows.
- Decision 8 is historical and expired; Decision 14/2020 is a successor/extension lead, while Decisions 269/2022 and 270/2024 form later sampling/fast-release currentness leads.
- Decision 9 fee amounts are historical text only; later Decisions 4/2021 and 11/2021 and subsequent fee instruments must be reconciled before any current fee display.
- Neither instrument is lawyer-reviewed, currentness-consolidated, rights-cleared or marked verified.

### 2026-11-24 follow-up — NFSA reduced-sampling and fast-release instruments

- Acquired the complete six-page signed Arabic scan of NFSA Chair Decision 269/2022 from the Egyptian Customs Authority, including the implementation mechanism and two forms; all page images inspected.
- Acquired the complete 10-article Decision 270/2024 from the Ministry of Finance-hosted Official Gazette issue195 PDF; all seven page images inspected. MOF legal repository labels it in force. The decision is limited to qualifying white-list food manufacturers importing production inputs for their own production, not for market sale.
- Added evidence notes, index sections 62–63, register IDs EG-0538/EG-0539, inventory IDs FT-0213/FT-0214 and classification rows.
- Decision 269's exact Gazette issue/publication page is not independently verified; Decision 270's official Gazette publication is 5 September 2024, with signed decision date 11 August 2024 and commencement the following day.
- Current operational sampling rates, later amendments and NFSA circulars remain to be audited. No lawyer review, rights clearance or verified label was granted.

### 2026-11-24 follow-up — NFSA temporary release and foreign-authority recognition

- Acquired full Arabic Decision 9/2021 (nine articles) and Decision 10/2021 (12 articles plus integral Annex 1) from the Gazette issue285 supplement (A), 19 December 2021, reproduced in a single Ahram Gate-hosted issue PDF.
- Added evidence notes, index sections 64–65, register IDs EG-0540/EG-0541, full-text records FT-0215/FT-0216 and classification rows.
- Decision 9/2021 adds the detailed legal basis for temporary release, storage/custody, sampling, re-export/destruction and importer-licence enforcement; Article9's delayed Article3(c) commencement and possible Board renewals remain to be checked.
- Decision 10/2021 supplies the recognition/equivalence framework and integral exporting-authority evaluation criteria. Country/product-specific memoranda and current recognition lists remain unacquired.
- Updated the Decision 270/2024 crosswalk to reflect that Decisions 9/2021 and 10/2021 now have separate evidence records. Neither new record is lawyer-reviewed, currentness-certified, rights-cleared or verified.

### 2026-11-24 progress delta — six more NFSA instruments and bounded-workflow integrations

| Workstream | Previous | Current | Delta | Basis / remaining gate |
|---|---:|---:|---:|---|
| Legal Research engineering | 65% | 65% | 0 pp | No new retrieval-engine work or full Python test run |
| Legal-source acquisition/evidence | 34% | **36%** | **+2 pp** | Six further NFSA instruments captured: Decisions 8/2020, 9/2020, 269/2022, 270/2024, 9/2021 and 10/2021; currentness/lawyer/rights gates remain |
| Retrieval evaluation | 5% | 5% | 0 pp | No lawyer-approved benchmark or measured retrieval metrics |
| Integration/regression validation | 27% | **29%** | **+2 pp** | Bounded audit-history, lazy document-analysis cursors and lazy conflict-check scan integrated; targeted source checks and SQLite fixtures run; no full suite/browser acceptance |
| National legal-content coverage | ~1.5% | ~1.5% | 0 pp | National denominator remains unknown |
| Legal evidence readiness | ~7% | ~7% | 0 pp | No new lawyer sign-off/currentness certification/rights clearance |
| Small-firm pilot readiness | ~35% | ~35% | 0 pp | No live firm acceptance or pilot gate |

**Manual AI-2 integration details**
- PR #1934 merged at `14ea87e44a09ab8ca754f415ed5ea580e7b60a08`: paginated legal-hold/deletion history with totals and truncation indicators; nested deletion events capped at 100 and scoped to request/firm.
- PR #1935's non-conflicting changes were applied directly to `main` at `df28eeb003a420fd17975337e089cdf04da6bd28`: lazy cursor iteration for document comparison, matter timeline and entity mentions. Regression test added at `3dbf8b6680cbb1284ab403a17af02f0cf192c651`; branch test newline escaping was repaired before transplant.
- PR #1936's non-conflicting changes were applied directly to `main` at the same app commit: lazy firm-wide conflict scan continues after the first 100 visible matches so hidden possible conflicts are still detected; test added at `041c95901e7ff1edcf73596e8113f319597567a0`.
- PRs #1935 and #1936 were closed unmerged after manual transplant; no pending PR is intended. Static source-contract checks and isolated SQLite fixtures passed for all three behaviors. Full repository tests, API integration and browser/two-firm acceptance remain unrun. No Actions/CI pass is claimed.

## Manual legal-corpus inventory CLI fix — 2026-11-24

- Fixed the documented direct invocation of `tools/report_legal_corpus_inventory.py`: the repository root is now inserted into `sys.path` before importing the repository-local permission-register reader. Previously, the first `tools.*` import occurred before that path setup, so the documented command could fail when launched without `PYTHONPATH=.` and from outside the repository working directory.
- Added a subprocess regression that runs the documented CLI from a temporary working directory with `PYTHONPATH` removed and validates the JSON report contract.
- Commits: `5b1c98a970f790495499d332cea3412993baa868` (CLI fix), `a846334e3b875eecaf85e735e9912a95897c1d12` (regression).
- The regression is committed but **not executed** here. No corpus counts, source permissions, legal status, authenticity, currentness, or lawyer-review percentages changed.

## Manual legal-corpus inventory CSV hardening — 2026-11-24

- The inventory report's coverage-matrix reader now uses the same bounded, stable regular-file reader as the JSON permission register (2 MiB cap; symlinks and path swaps rejected), instead of opening the CSV directly.
- Added strict UTF-8/CSV parsing, required-column checks, duplicate-header rejection, ragged-row rejection, non-empty required-field checks, and case-insensitive duplicate practice-area detection.
- Added regressions for duplicate headers, malformed row widths, duplicate practice areas, symlink rejection, and the current 21-row coverage matrix shape. The direct-CLI regression from the preceding slice remains in the same test module.
- Commits: `36ed2e215ff9b67bb5cbae6b1f8a50f55701a118` (reader hardening), `0156661c85aad0ab5b1b21b1eb4c8bc1353acc8c` (regressions), `42c3fdeba7f1f76ea2278e384e929814777f05d9` (fixture newline correction).
- All new tests are committed but **not executed**. The report's legal corpus, permission, authenticity, currentness and lawyer-review claims remain unchanged.

## Manual legal-corpus registry collision audit — 2026-11-24

- Extended the read-only corpus inventory report to detect duplicate stable identifiers in the source manifest, central permission register, candidate source catalogue, candidate document catalogue, phase-two evidence register, and acquisition queue. Previously, set construction could silently collapse duplicate identifiers and make the cross-register summary look cleaner than the source data.
- Added a regression that injects a duplicate candidate document ID and verifies the report emits a blocking consistency issue rather than hiding the collision.
- Commits: `e7607688c1f3a1e88ab4b9f67521f10ac3868011` (duplicate-ID detection), `dcfbc7a8eabc47f6c7f0d802779ef430635c423e` (regression).
- Tests remain committed but **unexecuted**. No legal-content or trust-tier status changed.

## Manual legal-corpus registry fail-closed checks — 2026-11-24

- The inventory report now flags missing, blank, non-string, and whitespace-padded stable identifiers in all six source/evidence/acquisition registries instead of silently excluding them from set comparisons.
- It also rejects malformed acquisition-queue `document_ids` values (non-list containers or empty/non-string members) as consistency issues; this prevents a string from being iterated character-by-character and treated as a valid set of document references.
- Added regressions for missing/blank registry identifiers, malformed queue document references, and `--strict` returning exit code 1 when an integrity issue is present while still writing the diagnostic report.
- Commits: `eaee5a3324ef7c2f0114dafc7c103046494c3531` (fail-closed issue detection), `71d6c64baeae50d259ae8a36f779b7d299d26eae` (malformed identifier regression), `3ca7a163e444ddd711dbd145ee27cb4f17b6e88c` (strict-mode CLI regression).
- These tests are committed but **not executed**. The inventory is still metadata-only and makes no legal corpus, authenticity, permission, currentness, or lawyer-review certification.

- Final wording correction: the clean Markdown inventory now explicitly says it found no missing, malformed, or duplicate identifiers, rather than referring only to missing identifiers. Commit: `bc6b2b69351188afaa56e0a7959b3a039a8e1215`.


## Document-review contract correction — 2026-11-25

- Investigated the main test job's first failure: `tests/test_document_review_workflow.py::test_ui_can_accept_correct_and_flag_extraction` asserted an obsolete inline `page_reference:chunk.latest_review...` expression from the earlier review UI.
- The current compact review queue correctly initializes the reviewer page-reference input from `latest.page_reference` with explicit string conversion, then submits the trimmed value through `submitChunkReview`. The existing dedicated compact-queue contract already covers this current path.
- Updated the stale assertion to match the current rendered control: `value:latest&&latest.page_reference?String(latest.page_reference):''`. No application behavior, extracted page metadata, reviewer data, legal data, or trust labels were changed.
- Commit: `d8dd2f6b457c5eb04d4e9fe640af26658654fb87`.
- Validation: inspected the exact failing runner traceback and current frontend implementation; the corrected assertion matches the source. Local execution is not yet possible in this environment (GitHub DNS resolution failed during clone), and no claim of a local test pass is made. The next test execution must include this test file before wider regression runs.
- Release remains **not ready** pending local/runtime regression execution, browser acceptance, and the outstanding legal and firm-isolation gates.


## Obligation polarity clause-boundary hardening — 2026-11-25

- A static review found a false-abstention edge case in the existing English/Arabic negated-obligation guard: it split on English \`and\`, but not \`or\`, and did not reliably split Arabic attached conjunctions or the alternative marker \`أو\`. This could compare a negative obligation in one alternative against a faithful positive obligation in another alternative, especially when subject/action words overlap.
- Updated \`tools/claim_support.py::_obligation_clauses\` to isolate English \`and/or\` clauses, Arabic attached \`و\` clauses, and standalone \`أو/او\` alternatives before checking polarity.
- Added synthetic regression cases for English \`or\` and Arabic \`أو\` alternatives in \`tests/test_claim_support.py\`; existing attached-Arabic-conjunction coverage remains in place.
- Commits: \`acbd237a87684ba97024bf214391802644f92d39\` (initial clause-boundary extension), \`0961a3452d1fbc585ea8c1acc6dce78146ccb947\` (Arabic marker spacing), \`aaafd20d4d9c76c36e59fa12c3a1d67025f6cf3f\` (attached conjunction and alternative boundary correction), \`f6b102805776f8034d9f68c315807745b34f9597\` (corrected grouping), \`93858d2381104e4f96180ea5ad7de923b7ad0f3f\` (regex argument separator).
- Validation performed: fetched the committed function and test file; manually compiled and exercised an equivalent clause-splitting regex in Python against English \`and/or\`, Arabic attached \`و\`, and Arabic \`أو\` examples. These checks confirmed the intended clause boundaries. The complete repository unit test was **not executed**; local checkout remains unavailable, and GitHub Actions is not treated as proof.
- No legal text, corpus records, source status, or trust labels changed. Release remains not ready pending supported-runtime tests and pilot gates.

## AI-1 Arabic obligation classification correction — 2026-11-25

- Corrected a false-positive modality classification in the optional claim-support guard: Egyptian colloquial negative-obligation forms such as `ما يلزمش` were recognized by the direct polarity guard, but the broader Arabic modality classifier could also match the embedded positive verb `يلزم`. It now classifies the construction as `non_obligation` and removes the complete negative construction before positive-obligation matching.
- Added a synthetic regression asserting the exact modality class, preservation of the direct positive/negative conflict, no false permission-versus-obligation conflict, and faithful-source acceptance.
- Commits: `454027e` (guard correction), `9028aa3` (regression).
- GitHub read-back confirmed both edits. An isolated Python regex probe confirmed the new negative-obligation expression matches and the positive-obligation matcher no longer sees the embedded verb. The repository test module was **not executed**; this is not a test-suite pass.
- No legal data, corpus rows, trust labels, or product features were added. Pilot status remains NOT READY.

## AI-1 compound-number claim guard correction — 2026-11-25

- Fixed a false-rejection path in numeric claim checking: spelled compound quantities such as English `twenty-five` and Arabic `خمسة وعشرون` were tokenized as separate values instead of one value. The checker now normalizes common 21–99 compounds to a single numeric value before comparing claim and cited-source quantities.
- Added synthetic English and Arabic regression cases comparing spelled quantities with the same source value written as `25`.
- Commits: `da4a6e2` (compound-number normalization), `0e7d92e` (preserve prefixed-unit association), `99f06d9` (regressions).
- GitHub read-back confirmed the source and tests. An isolated Python probe of the new parsing logic produced `25` for both English and Arabic compound forms and preserved English day units. The repository test module was **not executed**; this is not a full test pass.
- No legal corpus data, legal labels, or product features were added. Pilot remains NOT READY.

## AI-1 Arabic duration-unit normalization correction — 2026-11-25

- Tightened numeric claim checking so common Arabic duration inflections are normalized before comparison. Forms such as `يوما` and `يوماً` now resolve to the same day unit, and common year/month/week/day variants are included.
- Added synthetic regressions proving that a claim of 25 days is rejected against a source stating 25 years, while diacritic and non-diacritic spellings of the same day quantity match.
- Commits: `d001633` (Arabic unit normalization), `e56f841` (regressions).
- GitHub read-back and an isolated normalization probe confirmed the relevant forms normalize as intended. The repository test module was **not executed**.
- No legal data, product features, or trust-label changes. Pilot remains NOT READY.


## AI-1 retrieval release-gate denominator correction — 2026-11-25

- Static audit found the per-practice-area top-3 recall and MRR thresholds were evaluated by the release-gate function but omitted from three CLI guard lists: finite 0–1 range validation, mandatory non-empty reviewed-sample gating, and practice-area/case denominator requirements. With only one of these thresholds configured, an empty benchmark could therefore pass the CLI gate because there were no practice-area rows to fail.
- Added both thresholds to all three validation/guard lists and to the consolidated quality-threshold set. Added synthetic CLI regressions for missing reviewed-case count, missing practice-area denominators, and out-of-range values.
- No legal corpus, legal answers, source permissions, or trust labels changed. The new repository tests are committed but not yet executed in this environment; no test-suite pass is claimed.
- Release remains NOT READY pending supported-runtime regression execution, browser acceptance, firm-isolation validation, and qualified Egyptian counsel review.


## AI-1 duplicate legal review-event identity guard — 2026-11-25

- Static audit found that the current-review selector accepted duplicate positive review event IDs. When two records shared the same timestamp and ID, input order could decide which outcome was retained; a conflicting failed lawyer-approval record could be ignored behind a passing record.
- The review-evidence reader now rejects duplicate event IDs across all required review types before selecting the latest record. Added synthetic regressions for conflicting duplicate lawyer-approval events and duplicate IDs reused across review types.
- This is a fail-closed evidence-integrity correction only. It adds no legal data and does not mark any law verified. Repository tests were added but not executed in this environment; no suite pass is claimed. Pilot remains NOT READY.


## AI-1 permission-evidence type validation — 2026-11-25

- Found a fail-open type coercion in legal source permission checks: arbitrary JSON values such as arrays, objects, integers, or booleans could be converted to non-empty strings and satisfy required evidence-text fields.
- Tightened both source-level and version-level permission evidence checks to require actual non-empty strings. Added synthetic regressions for malformed JSON types in both fields.
- This changes no permission grants or source records; malformed evidence now remains under review. Tests are committed but not executed in the current environment. No legal trust labels or corpus data were changed. Pilot remains NOT READY.


## AI-2 document upload reliability correction — 2026-11-25

- Corrected the compact matter-document upload action in the `view(id)` case-document workflow: an IIFE-scoped busy flag blocks duplicate clicks, request/network failures are surfaced, authentication expiry is handled, and common read-only/size/type/extraction/storage responses receive actionable messages.
- Preserved the existing `again()` callback, which is defined by the enclosing `view(id)` function and refreshes the selected case after a successful upload. An intermediate inspection incorrectly attributed this callback to `documentIntelligencePanel`; that diagnosis was wrong and the intermediate implementation was superseded. The final implementation keeps the refresh in the correct scope and does not introduce a new callback or API contract.
- Added `test_document_intelligence_upload_prevents_duplicate_submissions_and_refreshes` to assert the correct view-scope guard, unlock, and refresh behavior.
- Direct commits to `main`: `51ad502` and `2ef7591` were intermediate edits; final scope correction is `0c97426`, followed by regression-test corrections `0417d22`. GitHub read-back confirmed the current source and test blobs. No Actions/CI was used.
- Validation remains source-level only: the Python test suite and browser upload flow were not run. This is not evidence of production upload/storage correctness.


## AI-2 idempotent task completion — 2026-11-25

- Found that `POST /tasks/{tid}/done` unconditionally updated the task and appended a case event on every request. Repeated clicks/retries could therefore create duplicate completion history entries.
- Changed the state update to a conditional `status!='done'` update and emit the completion event only when the update changes a row. The route still returns the existing `{"ok": true}` response and retains the existing authorization check; no schema or migration change was made.
- Extended `test_firm_workflow_claim_calendar_and_fee_aggregates` to submit completion twice and assert the task remains done with exactly one completion event.
- Commits: `c95b01ae8814bd5e673418ff27bb2496ff63aa0a` (backend) and `99ddcb8b88b48e54463f50a699d38ac78eed2657` (regression test). Source and test read-back confirmed. The Python test was not executed.


## AI-2 idempotent legal-deadline completion — 2026-11-25

- Applied the same duplicate-event protection to `POST /deadlines/{did}/done`: a conditional state update emits the completion event only when the deadline was not already done.
- Extended `test_firm_workflow_claim_calendar_and_fee_aggregates` to complete the deadline twice and assert one completion event. The test obtains the deadline ID from the tenant database because the create endpoint returns only `{"ok": true}`.
- Commits: `0162284af7f1dbc077dce26dd7037736ec65a034` (backend), `8ea6a6ef22bc408f06e2e15ecb372a7e3c09bf5e` and `ece506ee8c8792ca7ecd694f57bfb565319effb6` (test changes). Final test-ID correction: `e1af882025a67222ffcc0855e48affc01a5df956`. No test execution or Actions run.


## AI-2 guarded task/calendar completion controls — 2026-11-25

- Added a shared frontend `actionButton` helper for task/deadline completion actions. It disables the control while the request and refresh are pending, ignores repeat clicks, and contains request failures after the existing API helper reports them.
- Replaced the completion controls in the task list and calendar agenda for both tasks and legal deadlines. Backend idempotency remains the final protection against concurrent/retried requests.
- Added `test_task_and_calendar_completion_actions_prevent_duplicate_requests` to the frontend source-contract suite.
- Commits: `cf2eb516c4c09a3ffe113e3c01a43f5e7b3bebd6` (frontend), `ca93d5c55a2c3afa5c6daf830f58351cefe165dc` (test). Read-back verified the source and test. No browser or Python test execution.


## AI-2 invoice transition audit guard — 2026-11-25

- Hardened invoice issue and void state transitions. Both conditional updates now check `rowcount` and abort with HTTP 409 before writing an audit event if the invoice state changed concurrently. The existing tenant rollback decorator rolls back the allocated invoice sequence when issuance loses the state race.
- Added `test_invoice_issue_and_void_emit_only_one_transition_event`: verifies successful first transition, 409 on repeat, and exactly one corresponding audit event for issue and void.
- Commits: `06b632a3a26a0d3a63bf167b4832e676411ff2a9` (backend), `03e6e892761109b02bcd821172a7647ad6068c72` (test). Source/test read-back only; no Python test execution.


## AI-2 guarded invoice issue/void UI controls — 2026-11-25

- Reused the shared duplicate-request action helper for invoice issue and void controls. The helper now accepts a preflight callback and optional button style; issue confirmation and the required void reason are preserved, and the control is disabled while the request and refresh run.
- Added `test_invoice_issue_and_void_controls_share_duplicate_request_guard` to the frontend source-contract tests.
- Commits: `43ea40b8f3ca672e26b7e88924e1f61243dcccfa` (frontend), `f3f6029ef230b11aa63078710076989f351c3c23` (test). Read-back verification only; no browser/Python execution.


## AI-2 invoice payment retry safety — 2026-11-25

- Hardened the invoice payment control against repeated clicks and ambiguous network retries. The button is disabled while the request runs. A generated idempotency key is retained after failure for the same payment payload, so retrying the same amount/date/method/reference reuses the same server key; editing the payload generates a new key. The key resets only after a confirmed successful response.
- Added `test_invoice_payment_ui_reuses_idempotency_key_for_ambiguous_retry` to the frontend source-contract suite.
- Commits: `560c70a951044c35fe4a1b7702eca95813d7e2eb` (frontend), `3cc3a7d04cb9939fb6dae6b81118144c19b0b5b5` (test). Read-back verification only; no browser/Python execution.

- Follow-up test-source correction: `db6da070cf6e62cffbda0a45f3ce06d182851638` aligns the invoice frontend regression tests with the actual `const renderInvoices=` declaration. Final source-marker read-back passed; test execution remains outstanding.


## AI-1 legal research trust and citation review — 2026-11-26

- Continued source-level inspection of `tools/answer_trust_tier.py`, `tools/research_inspector.py`, statute-reference parsing, Arabic retrieval matching, claim-support screening, and citation coverage/quantity/polarity/actor/conditional-scope regression modules.
- The reviewed trust-tier and provenance code retains fail-closed checks; source-matched mode remains constrained by explicit evidence and non-production policy. Citation safeguards reviewed include citation coverage, inline quantity binding, polarity, legal actor and conditional-scope checks.
- No confirmed defect suitable for an unvalidated direct-main code change was identified in the excerpts reviewed. This is a partial source review, not an exhaustive audit or runtime validation. No legal corpus, legal-source records, feature scope, thresholds, or trust status was changed.
- GitHub Actions were not run. Repository test execution and manual browser acceptance remain blocked pending local Python 3.12/device execution. This record documents review activity only; it does not claim tests passed.


## AI-1 retrieval and evaluation boundary review — 2026-11-26 (continued)

- Continued inspecting retrieval-hint expansion and Arabic lexicon handling, explicit law-number/year matching, answer-trust classification, source-status provenance gates, and evaluation-question review-state handling.
- Reviewed regression coverage for negated query aliases, preservation of original query tokens, explicit instrument matching, and exclusion of unreviewed benchmark questions from scored legal-quality metrics.
- No confirmed defect was identified in this targeted readback that justifies a direct-main code change without supported-runtime validation. No tests executed, no legal corpus expansion, no lawyer-review labels fabricated, and no GitHub Actions invoked.
- Partial source review only; does not establish correctness or release readiness.


## AI-1 evaluation scorer boundary review — 2026-11-26 (continued)

- Inspected additional portions of retrieval-quality and Arabic article-retrieval scorers, including reviewed-question validation, reviewer registry linkage, benchmark fingerprinting, citation/article ID constraints, exclusion of unlabeled records, and stable regular-file input safeguards.
- No defect confirmed from the limited readback. No scoring runs, benchmark threshold changes, lawyer-label additions, legal corpus changes, or GitHub Actions execution. Manual local validation remains necessary.


## AI-1 research inspector and trust-gate review — 2026-11-26 (continued)

- Continued source-level review of `tools/research_inspector.py`, `tools/answer_trust_tier.py`, and `tests/test_research_inspector.py`.
- Reviewed fail-closed source-status paths: explicit search scopes; matter-linked text stays user-supplied; secondary copies are downgraded; verified status requires recorded source/version, file hash, permissions, review evidence, publication/effective dates and Gazette pinpoints; test-only source-matched records bind to IDs/dates and are explicitly not lawyer-verified.
- Reviewed URL/date parsing, duplicate review-event ID handling, counsel attestation marker, Cairo-local date gates, and memo behavior for malformed/empty source records.
- No confirmed defect was identified in this pass; no speculative policy or legal-status change made. No runtime tests executed, and this source inspection is not independent legal verification.


## AI-1 legal-answer evaluator and human-review aggregator review — 2026-11-26 (continued)

- Reviewed additional portions of `tools/evaluate_legal_answers.py` and `tools/evaluate_legal_answer_reviews.py`.
- Evaluator input safeguards inspected: duplicate JSON keys rejected, bounded regular-file reads with descriptor/path identity checks, explicit counsel-approved question gates, date and practice-area reviewer qualification, answerability and expected source/pin-cite consistency, and provenance hashes for input bytes.
- CLI release-gate configuration inspected: sample-size and practice-area gates are required alongside quality thresholds; numeric thresholds must be finite and within range; reports avoid overwriting existing outputs.
- Human-review aggregation inspected: schema and disposition checks, critical defect categorization, aggregate-only redaction of answer/reviewer details, and cautious reviewer-agreement limitations.
- No confirmed defect from this readback justified code changes. No runtime execution, legal accuracy claims, or CI evidence is implied. Test execution remains a manual local task.


## AI-1 citation guard regression source review — 2026-11-26 (continued)

- Inspected citation-coverage and quantity-binding regressions, plus Arabic polarity, actor-role substitution, and conditional-scope guard tests.
- Cases include citations inside code/comments not counting as evidence, unclosed code fences, oversized numeric citation markers, uncited claims/bullets, citation-index failures, quantities tied to same-sentence cited passages, Arabic number forms, and conservative abstention on explicit polarity/actor/condition conflicts.
- Read the synthetic answer-path tests exercising abstention on these mismatches. These tests are review evidence only; they have not been executed in this session.
- No confirmed defect found in this readback. No speculative code or corpus change.


## API research-evaluation runner source review — 2026-11-26

- Continued manual source inspection of `tools/run_legal_eval.py`, including question-file parsing, authenticated request flow, result extraction, and output handling. The runner rejects duplicate JSON keys, bounds input and response reads, requires loopback by default (remote HTTPS only with explicit opt-in), refuses redirects, uses a CSRF token, avoids overwriting existing output, and masks code/comment citation markers when extracting visible citations.
- No confirmed defect identified in the reviewed portion; therefore no speculative code changes were made.
- This remains static source review: repository Python tests, full app/API runtime, and browser acceptance have not been run. GitHub Actions/CI was not invoked.


## Arabic retrieval scorer output and benchmark review — 2026-11-26

- Continued static review of `tools/score_arabic_retrieval.py`: reviewed benchmark fingerprint stability, question/run ID uniqueness, citation-index consistency, cited/retrieved article ID binding, reviewed-label validation, and report output/input alias protection including symlinks and hard links.
- Reviewed report publication via temporary file and atomic replacement, phase replacement guard, benchmark-hash consistency, and threshold validation.
- No confirmed defect identified in these inspected paths; no speculative production change made.
- These are manual source-review findings only. No repository test suite or GitHub Actions/CI execution occurred; local execution and lawyer-reviewed data remain required.


## Route-auth and SQL static-audit limitation review — 2026-11-26

- Reviewed the route authentication audit implementation and its focused regression tests: literal-path/method parsing, exact public allowlist, imported router mapping, and fail-closed handling for dynamic route definitions.
- Reviewed the route-to-SQL static inventory parser's early handling of SQL expression resolution, finite identifier choices, dynamic SQL, and connection-boundary classification. These audits are expressly static review aids and do not establish route-level authorization or tenant isolation.
- No confirmed exploit or code defect identified in the portion inspected; no production code change justified.
- Runtime security tests, full route execution, tenant-isolation acceptance and Python 3.12 test suite remain manually pending. CI/Actions not invoked.


## Tenant database routing and provisioning source review — 2026-11-26

- Continued manual source review of tenant SQLite connection routing and provisioning. Inspected thread-local connection revocation/revalidation, database identity and POSIX permissions, sidecar checks, WAL and FK enforcement, immutable schema-profile and firm-binding guards, provisioning catalog state transitions, exclusive file creation, integrity and FK checks, and final catalog publication.
- Reviewed these controls as source code only. A pathname race remains explicitly documented; this review does not prove filesystem isolation or concurrency safety. No confirmed code defect was identified in the inspected paths.
- Manual runtime tests, race cases, two-firm behavioral acceptance, and deployment filesystem review remain outstanding. No Actions or CI run was started.


## AI-2 route-authentication public-allowlist hardening — 2026-11-26

- Static review found that the route-auth audit previously exempted any handler registered on an allowlisted HTTP method/path pair. An unrelated handler could therefore inherit a public exemption merely by sharing a public URL.
- The allowlist now binds each exemption to the exact method, path, and handler name, including the two separately registered app-icon handlers. Stale-entry detection uses the same exact tuple.
- Added synthetic regressions proving that an unrelated handler on `GET /` is not exempted and that the exact `home` handler remains public. The existing route-auth audit test is already registered in the security regression script and test workflow.
- Source/test commits: `e546539` and `2c01242`. Source readback confirmed the exact-handler allowlist and new tests. No Python test, application runtime, browser test, or GitHub Actions job was executed here; run the focused module during the planned local Python 3.12 session.


- Follow-up hardening: public exemptions are now also bound to the exact source module (`app.py`, `routers/platform.py`, or `routers/identity.py`), preventing a same-named handler in an unrelated router module from inheriting an exemption. Added a synthetic cross-module collision regression. Source/test commits: `6f96630`, `9b021db`, `071d820`.
- Manual source inventory verified all 13 allowlist entries map to the expected route decorator and handler in the expected module; the focused test remains registered in both the security regression script and test workflow. This is a source-level consistency check, not execution of the Python test.

- Final boundary refinement: allowlist entries are module-bound as well as handler-bound; an external `app.py` path cannot inherit repository exemptions through a matching basename. CLI single-file audits now retain the resolved source path. Added regressions for same-named handlers in another module and an external `app.py`. Commits: `b9a68e7`, `cc440c6`. The existing focused test remains in the local handoff and both regression registrations.

- Duplicate-registration protection added: a second registration matching an otherwise exact public allowlist tuple is now reported and is not granted the public exemption. Added a regression with duplicate `GET /` registrations. Commits: `4cf3a94`, `bfd75e6`. Static review only; no test execution claimed.

- Dynamic registration boundary added: `app.add_api_route`, `router.add_api_route`, `add_route`, and `mount` calls now produce a fail-closed audit finding instead of silently escaping decorator inventory. Added synthetic regressions for all four APIs. Manual source scan found no such calls in the currently mapped app/router modules. Commits: `f57cfaa`, `0e5b126`.

- Router discovery now also detects `import routers.module` / aliased module imports, not only `from routers.module import router`. An unregistered imported router therefore cannot silently escape the route-auth source map through a different import form. Added a regression for aliased module imports. Commits: `6172497`, `89e3ae8`.

## AI-2 route-to-SQL inventory boundary hardening — 2026-11-26

- Mirrored the route-auth audit's fail-closed boundary in the route-to-SQL inventory: dynamic `add_api_route`, `add_route`, and `mount` calls now become route-declaration errors, so strict SQL audit cannot silently omit them.
- Router source discovery now recognizes aliased `import routers.module` statements in addition to `from routers.module import router`; unknown modules still fail before producing an incomplete inventory.
- Added synthetic regressions for the four dynamic registration forms and an aliased unknown router import. Source/test commits: `3ec459f`, `a89ec8f`.
- The current app's mapped router imports remain the two explicitly registered modules. No runtime or test execution was performed; both static-audit modules remain in the local end-of-day test list and existing security workflow.

- Regression-fixture correction: the two aliased-router-import tests now use a real Python newline escape when writing their synthetic source files, rather than a literal backslash-plus-`n` sequence. Commits: `11b995d`, `abc9d52`. The diff was checked to confirm only those two fixture lines changed.


## AI-2 static route inventory checkpoint — 2026-11-26

- Tightened both route-authentication and route-to-SQL static audits: public exemptions are exact handler/module matches; duplicate public registrations fail closed; dynamic route registration APIs are reported as uninventoryable; router modules imported with either `from` or `import` syntax are discovered.
- Added synthetic regression cases for handler/path collisions, module and external-file collisions, duplicate public routes, dynamic registration APIs, and aliased router imports. Both test modules are already registered in the manual security regression script and repository test workflow.
- Manual readback verified all 13 current public allowlist entries map to the expected route/handler/module; no dynamic registration calls were found in the mapped app/router source files. This is a source inventory check only.
- Updated engineering estimates: security/tenant-isolation implementation 85.2% (previous 85.1%); test execution readiness 12.2% (previous 12.0%); backup/recovery implementation 47.1% (unchanged); documents/file handling 99.1% (unchanged); AI-2 overall implementation 76.5% (previous 76.4%). These are conservative estimates, not test pass rates or production acceptance.
- Validation status remains: 0 repository test modules executed in this session; 0 GitHub Actions jobs run; 0 open PRs. Run the focused route-audit modules and complete matrix in the planned local Python 3.12 session.


## AI-1 private original-file storage adapter review — 2026-11-26 (continued)

- Reviewed the S3 private storage adapter and focused fake-client test fixtures: canonical KMS-key identity checks on metadata and streaming reads, firm-scoped opaque key construction, conditional stage/copy semantics, staged-object retention until finalized-byte digest/size verification, bounded stream reads, bounded inventory pagination and token validation, and physical purge guards for bucket versioning, staged presence, digest verification, conditional ETag deletion, and post-delete checks.
- This was static source review only. No confirmed defect suitable for a safe unvalidated direct-main patch was established from the inspected sections. The review does not validate real AWS permissions, provider behavior, bucket policy, concurrency, KMS key state, or witnessed recovery.
- Manual Python tests and live AWS/storage acceptance remain unexecuted; GitHub Actions/CI was not run. Progress remains AI-1 overall 67%; no change to estimates from this review alone.

## AI-2 calendar accessibility correction — 2026-11-26

- The calendar month/agenda switch already exposed pressed state on its two buttons, but its labeled wrapper was a generic `div` without a group role. Added `role="group"` so assistive technology can identify the named control set; preserved the existing bilingual label and button state.
- Added a frontend contract regression. Commits: `2df16bf`, `f88c303`. The frontend contract module is already in the security regression script and test workflow. No browser or Python tests were run.

- Additional bilingual navigation semantics: labeled calendar month dates, matter-section navigation, and matter-subsection navigation now expose explicit group roles. Added frontend contract coverage; existing buttons and their selected/pressed state are unchanged. Commits: `d3dff31`, `9e4d388`.

- Sign-in password visibility control now references its password input through `aria-controls="login-password"`; the field receives that stable ID. Added a frontend contract. The contract's source slice was corrected to target the actual `login(mode='signin')` function. Commits: `6fb5f1a`, `175bed8`, `12a3617`.

- Sign-in contract boundary corrected after source readback: it now slices from the actual `login(mode='signin')` function to the next top-level function using a real newline escape. The one-line test-only correction is commit `9bd6dbf`; it does not change application behavior.


## AI-2 continuation progress — 2026-11-26 (latest)

- Completed source-level hardening of both route inventory gates and three small existing-workflow accessibility corrections (calendar view switch, matter navigation groups, sign-in password visibility association).
- Latest conservative estimates: security/tenant-isolation implementation **85.2%**; documents/file handling **99.1%**; deployment/backup/recovery **47.1%**; test execution readiness **12.3%**; AI-2 overall implementation **76.5%**.
- Compared with the prior communicated checkpoint: security +0.1 percentage point; documents unchanged; backup/recovery +0.2 points; test readiness +0.3 points; AI-2 overall +0.1 point. Estimates are engineering judgments, not measured pass rates.
- Validation: source/test readbacks completed; targeted route mapping checks performed manually; **0 repository test modules executed**, **0 GitHub Actions jobs executed**, **0 open PRs**. Local Python 3.12/browser/device acceptance remains in the owner's planned end-of-day session.


## AI-2 profile database hard-link boundary — 2026-11-26

- Tightened the existing control-plane and legal-corpus filesystem boundary: on POSIX, the runtime now rejects database files with more than one hard link, and applies the same check to SQLite sidecars. This closes an alias path that could expose sensitive database bytes outside the configured storage location despite restrictive file modes.
- Added synthetic regression coverage for both control-plane and legal-corpus cached connections: adding a hard-link alias must make the next access fail closed and revoke the cached SQLite handle. Added a control-plane sidecar hard-link regression as well. Sidecar checks now use `lstat` so the type, permissions, and link count are checked without following a link. The existing `test_database_runtime.py` module is already present in both the manual security regression script and repository test workflow.
- Commits: `a3bd3fa` (database guard), `d7210cf` and `9a7f994` (regressions), `83fc3f2` (no-follow sidecar inspection). Source and test changes were read back from `main`; no test module or GitHub Actions job was executed in this session.
- Updated conservative implementation estimates: security/tenant isolation **85.3%** (from 85.2%); AI-2 overall **76.6%** (from 76.5%). Documents/file handling remains **99.1%**; backup/recovery **47.1%**; test execution readiness **12.3%**. These are engineering estimates, not pass rates or production acceptance.
- Validation status: **0 repository test modules executed**, **0 GitHub Actions jobs executed**; open PR count rechecked separately.


## AI-2 encrypted recovery archive input hard-link guard — 2026-11-26

- The S3 encrypted recovery archive uploader now rejects a POSIX source bundle with more than one hard link, after opening and validating the actual file descriptor. This prevents accepting an otherwise checksum-correct encrypted bundle whose inode is also exposed through an unexpected filesystem alias.
- Added a synthetic regression that creates a hard-link alias, asserts upload fails before any S3 object is written, and is skipped only where POSIX hard links are unavailable. The existing `test_database_backup_archive.py` module is already present in the manual security regression script and repository test workflow.
- Commits: `85a99c5` (uploader guard), `411e8d5` (regression). Source and test files were read back from `main`; no Python tests or GitHub Actions jobs were executed.
- Conservative estimates: backup/recovery **47.2%** (from 47.1%); security/tenant isolation remains **85.3%**; documents/file handling **99.1%**; test execution readiness **12.3%**; AI-2 overall **76.7%** (from 76.6%). These are implementation estimates, not measured pass rates or production acceptance.
- Validation status remains **0 repository test modules executed**, **0 GitHub Actions jobs executed**. Local Python 3.12 and browser/device checks remain for the owner's planned end-of-day session.

## AI-2 backup database hard-link boundary — 2026-11-26

- Backup read-only database opening now requires a regular file with exactly one hard link on POSIX, checks the file identity and link count again after SQLite opens it, and closes the connection if the path changes or gains an alias during that window. Tenant catalog path validation applies the same single-link regular-file requirement before resolving the database path.
- Added synthetic regressions for a hard-linked control-plane database and a hard-linked tenant database. The existing `test_database_backup_bundle.py` module is already included in both the manual security regression script and repository test workflow.
- Commits: `3c2dc41` (backup guard), `09b6049` (regressions). Source and test files were read back from `main`; tests were not executed in this session.
- Conservative implementation estimates: security/tenant isolation **85.4%** (from 85.3%); backup/recovery **47.3%** (from 47.2%); documents/file handling **99.1%**; test execution readiness **12.3%**; AI-2 overall **76.8%** (from 76.7%). These are engineering estimates, not measured test-pass rates or production acceptance.
- Validation: **0 repository test modules executed**, **0 GitHub Actions jobs executed**, **0 open PRs**. The owner’s planned local Python 3.12/browser/device acceptance remains outstanding.

- Follow-up test-fixture maintenance: updated adapter fakes to provide valid independent-copy identity/digest and positive evidence revision, ensuring existing approved-use and boolean-flag regressions still exercise their intended downstream checks after stricter packet-shape validation. Tests remain unexecuted.

- 2026-11-26: Closed a source-level retrieval-to-answer hand-off gap for exact-version source-match evidence. Corpus hits now expose the packet from citation provenance, and the firm-test trust preflight has a defensive provenance fallback. Added a synthetic answer-path regression for provenance-nested packets. Manual source read-back only; tests/runtime not executed. No trust tier, legal status, permission, or production eligibility is promoted by this change.

## AI-1 explicit test-mode policy approval boundary — 2026-11-26

- Source-matched test-mode answering now requires a distinct `LEGAL_FIRM_TEST_SOURCE_MATCHED_POLICY_APPROVED=1` environment setting in addition to the existing test environment, feature flag, and exact firm-ID gate. The previously implicit code-path policy approval is no longer enough to activate the answer tier.
- Updated the synthetic response-path regressions to model the explicit approval setting and added a fail-closed case when policy approval is absent. Regression files remain unexecuted; manual code review only.
- This is a test-only experimental tier; production remains blocked, and the approval flag does not establish legal correctness, rights, or readiness.


## AI-1 explicit policy-approval helper hardening — 2026-11-26

- Extracted the source-matched test policy-approval switch into a small fail-closed helper that accepts only mapping-like configuration and the trimmed string value `1`. Integers, booleans, nulls, malformed values, and non-mapping inputs are denied.
- Updated the application gate to call this helper and added synthetic malformed-setting regressions. Tests are authored, not executed; GitHub Actions are not run.
- This is defensive configuration parsing only; no source evidence, legal content, permissions, or production eligibility changed.


## AI-1 manual claim-support verification readiness — 2026-11-26

- Added a synthetic Arabic/English paraphrase stress matrix to `docs/AI1_claim_support_manual_verification_plan_2026-11-26.md`: formal and colloquial negation, faithful paraphrases, clause isolation, same-action reversals, diacritics/tatweel/whitespace, mixed-language boundaries, and ambiguous abstention cases.
- Re-inspected the current claim-support test module against the matrix. The existing tests already cover most core polarity cases, including Arabic colloquial forms, variable whitespace, faithful negatives, clause isolation, mixed-language modality, and reversal checks. This is a source inventory, not a claim that all matrix cases are implemented or tests passed; avoid duplicate tests without a concrete gap.
- **No runtime verification:** no local test process, Python runtime, database, browser, or GitHub Actions was invoked. A local run by the repository owner remains the evidence gate for test outcomes.
- **Progress accounting:** evaluation/test readiness estimate 50% and review/integration 78% are modest engineering estimates reflecting improved manual verification specificity and read-back. Overall AI-1 remains 60%; no accuracy, semantic entailment, or legal correctness gain is claimed.
- Next safe action after local execution: address only a reproducible defect or missing case. If focused tests pass, capture exact commit, command and test output in a manual evidence record; passing heuristics still do not establish legal accuracy.


## AI-1 claim-support citation integrity follow-up — 2026-11-26

- Hardened the optional claim-support screen so every cited hit must be a valid mapping with non-empty string evidence. Previously, malformed cited entries could be silently skipped when another citation in the same sentence supplied valid evidence text; now the check fails closed for malformed or empty cited hits.
- Added two synthetic regressions for invalid and empty cited hits combined with another valid citation. Commits: implementation `20e694d`, regression tests `e085efb`.
- Changes were committed directly to `main`; no PR created and no GitHub Actions/test execution initiated. GitHub read-back is the manual verification method; local test execution remains unavailable/not performed.
- This closes a small citation-integrity edge case only; it does not establish semantic entailment, legal accuracy, or lawyer review.


## AI-1 source-match rights-evidence URL credential-query hardening — 2026-11-26

- Tightened the read adapter's HTTPS evidence URL check to reject credential-bearing query-key variants (token, secret, password, credential, signature, auth, API-key, and private-key forms), not only the exact enumerated provider parameter names. This is a conservative locator hygiene guard; it does not authenticate evidence or prove reuse rights.
- Added synthetic regressions for common undocumented parameter variants and a benign query parameter. Tests are authored, not executed. GitHub readback only; no Actions/CI or PR activity.


## AI-1 source-match evidence URL key precision — 2026-11-26

- Refined credential-bearing query-key detection to avoid a naive substring false positive (for example, ordinary metadata key `author`) while still catching compact and delimited credential-key variants such as auth, token, API-key, private-key, and signature forms.
- Added synthetic regressions for both sensitive variants and benign metadata keys. This is a precision/robustness adjustment to the URL hygiene gate; it does not authenticate evidence or prove legal reuse rights.
- Implementation and regression commits: `9c12550`, `4ee2475`, `033479d`, `5909095`. Read-back from `main` confirmed the implementation commit. Tests remain unexecuted; no Actions/CI, PR, or runtime validation was initiated.


## AI-1 lexical claim-support finite-duration numeral gap — 2026-11-26

- Corrected a gap in the optional fail-closed claim-support heuristic: the English finite-duration detector and numeric-word parser omitted the number words **sixteen** and **seventeen**, despite recognizing surrounding number words. Worded limitation durations using these values could evade the specific no-expiry/finite-duration contradiction check.
- Added synthetic regressions for both worded durations, checking no-expiry contradiction rejection and faithful duration acceptance. This remains heuristic coverage, not semantic entailment or legal accuracy.
- Source and regression changes were committed directly to main. Manual read-back is pending; no tests or Actions/CI were executed.


## AI-1 Arabic worded teen numeral safeguards — 2026-11-26

- Added Arabic two-token teen numeral parsing (11–19 variants) to the optional claim-support numeric marker extraction, including alternate forms of عشر/عشرة and common gendered unit-number spellings. Parsed pairs are treated as a single numeric value instead of independently adding component numbers.
- Added fictional regression cases for worded 16/17 durations matching numeric evidence and rejecting mismatched teen claims. This improves a narrow numeric consistency check, not legal reasoning or semantic validation.
- Direct main commits: implementation `d7c97a9`, regression `6170c64`. Manual readback of implementation, regression, and status entry confirmed on main; no tests or Actions/CI executed.


## AI-1 Arabic numeric claim-support refinement — 2026-11-26

- Added recognition for common Arabic wording variants `واحد عشر` and `واحد عشرة` in the optional numeric claim-support teen parser, and finite-duration pattern. Added synthetic regressions matching 11 against numeric evidence and rejecting 12 mismatches.
- Changes committed directly to main: parser/pattern commits `53dc9b7`, `8a9c728`; regression commit `7b28ea2`. Manual readback pending; tests and GitHub Actions were not run.
- This narrow lexical numeric refinement does not validate legal accuracy, entailment, or production readiness.


## AI-1 currency unit lexical consistency refinement — 2026-11-26

- Extended the optional claim-support numeric unit dictionary to recognize additional currency spellings and codes (USD, EUR, GBP, SAR, AED, KWD and common Arabic/English forms) as currency markers, including prefix/postfix placement handled by the existing marker parser.
- Added synthetic regressions for currency prefix/suffix placement and mismatched numeric values. Implementation commit `ff9a7c9`; regression commit `53035db`. Manual readback pending. No tests or Actions/CI executed.
- The screen treats these as generic currency units; it does not distinguish currency denominations, establish exchange equivalence, or provide legal advice.

## AI-2 route-inventory fail-closed coverage — 2026-11-27

- Extended the authentication and tenant-SQL static route audits to recognize FastAPI and APIRouter instances assigned to aliased variable names, including constructor imports aliased from fastapi. Unsupported WebSocket/Starlette decorators and dynamic route registration through those aliases now produce fail-closed inventory findings instead of being silently skipped.
- Added synthetic regressions for aliased application/router instances, aliased constructor imports, chained variable aliases, unsupported WebSocket decorators, and dynamic route registration in both audit test modules. Alias discovery follows assignments until the framework-instance names reach a fixed point.
- This closes a static audit blind spot; it does not establish that a live route was vulnerable or that runtime authorization/tenant isolation passed.
- Extended the tenant-SQL audit to fail closed on nested/class-based route handlers because its SQL call-graph currently inventories top-level handlers only. Added a synthetic class-handler regression. Source review also caught and corrected a missing framework-binding initialization before any test execution.
- Extended both route audits again to follow aliases of the FastAPI/APIRouter constructor itself (for example, `make_router = APIRouter; api = make_router()`). Both synthetic regression fixtures now exercise aliased constructor imports, constructor aliases, created instances, and chained instance aliases. A source review caught and corrected the authentication test's expected owner labels to match the actual alias used in the fixture.
- Extended the tenant-SQL call graph to trace uniquely named class methods that can reach SQL execution methods, including transitive class helpers. When SQL-relevant class method names are duplicated or collide with module-level helpers, the route inventory now emits a fail-closed declaration error rather than silently resolving the wrong method. Added regressions for unique/transitive class helpers, duplicate class methods, and class/module name collisions. This remains static inventory coverage; it is not runtime tenant-isolation proof. Test execution remains outstanding.
- Latest route-audit follow-up commits: `fd47496`, `4d18ee6`, `d2d0b35`, `2279e01`, `4b98a68`. These changes are committed to main; tests have not been executed.
- Additional direct-main commits: `b6a1dff`, `445bafe`, `3944447`, `d7a27ad`, `be76bff`, `ce59b92`, `f13ba89`. All changes remain source-reviewed only; test execution is still outstanding.
- Arabic negation-hint scope PR #2038 was reviewed and merged as 0955dd3626224f1fe98c9dcbdd8abc82e66e4141. It adds a longer Arabic negation-scope regression and expands the bounded retrieval-hint window from 5 to 8 tokens. Original query tokens remain available; this is retrieval behavior, not legal verification.
- AI-1 percentage-unit claim-support PR #2039 was reviewed and squash-merged as `b5550bedcc095ac0218b728beb5e0e5a442e2bb4`. `%` is now tokenized as a percent unit and matched to the word `percent`; unsupported claims that omit the percentage unit are rejected by the lexical numeric guard. Regression cases cover both symbol/word equivalence directions and missing-unit mismatch. This remains a narrow heuristic, not legal correctness or legal-source verification. Tests were not executed.
- Direct-main audit commits: 143ea17, 99bf671, 111c4ae, f589fe7, 4713ec1. Prior route decorator/WebSocket audit commits remain on main. No PRs are left open at this checkpoint.
- Verification: GitHub read-back confirmed the four audit/test files and merged Arabic matching changes. No Python tests, GitHub Actions, browser tests, or runtime acceptance were executed. Do not treat source read-back as a test pass.
- Progress accounting: route-audit coverage advanced (aliased framework bindings are now explicitly detected); overall pilot-readiness percentage remains unchanged because no runtime, browser, cross-firm, or production acceptance evidence was added. Lawyer verification remains 0.

## AI-2 original-file deletion race review — 2026-11-27

- Reviewed draft PR [#2040](https://github.com/abdelmalek384/legal_copilot_latest/pull/2040), which proposes inode pinning and quarantine-based deletion in `original_file_storage.py` with a synthetic name-substitution regression.
- The PR reports a 2/2 standalone copied-logic harness result, but explicitly has no exact repository test execution, independent review, or live storage acceptance. Its draft status therefore did not satisfy the project's merge gate.
- Closed PR #2040 **unmerged** so no unvalidated draft remains pending. Its branch changes are not part of `main`; do not count them as integrated or use its implementation as a validated fix.
- Follow-up required before reconsidering: exercise the exact repository regression on the supported Python 3.12 runtime, review the post-quarantine name-to-unlink race boundary (the implementation still unlinks a pathname after a separate identity check), and obtain independent storage review. Any revised implementation must prove it cannot unlink a substituted quarantine entry and must preserve recovery behavior.
- Main remains at the previously communicated 76.8% broad engineering estimate; no percentage increase is justified. No repository tests or GitHub Actions were run in this review. Pilot remains **NOT READY**.

## AI-2 tenant storage-root permission hardening — 2026-11-27

- Closed a narrow local confidentiality gap in `tenant_catalog._storage_root_path()`: the shared tenant database directory was created without an explicit mode and an existing directory's group/world access was not constrained, even though individual database files are intended to be private.
- On POSIX, newly created roots now request mode `0700`; existing roots are tightened to `0700`; and the resulting directory entry is re-inspected and rejected unless it is a real directory with no group/world permission bits. Permission enforcement failures fail closed.
- Added `test_existing_storage_root_permissions_are_restricted`. Adjusted the existing database-file chmod-failure test so it still targets the database file rather than the new root-permission enforcement.
- Commits: implementation `29cbdc4a958d461d00520736b319dd401579591f`; regression `610d7bc099d6fabd55ff9704f0d695e6718add81`; fixture-scope correction `d5caab353fde7d4a0d25904819f7cd2a85507694`.
- GitHub read-back only. The `tests/test_tenant_catalog.py` module and full suite were **not executed**; no Actions were run. This reduces directory listing/access exposure on POSIX but does not close the separately documented path-check/open TOCTOU risk against an actor able to modify the storage root or its ancestors.
- Progress: task-level POSIX storage-root permission enforcement is implemented; overall estimate remains **76.8%** (0.0 pp change) until exact tests and broader tenant-isolation acceptance are executed. Pilot remains **NOT READY**.

## AI-1 Arabic percent-unit support — 2026-11-27

- Reviewed and squash-merged PR [#2041](https://github.com/abdelmalek384/legal_copilot_latest/pull/2041) as `06961094dba6a6451699ad4bf0ffb97e39051e9c`.
- The existing claim-support numeric-unit map now treats Arabic percent sign `٪` as the same unit as `%`, `percent`, and `بالمئة`. Added an Arabic regression for symbol/word equivalence in both directions and rejection when cited evidence omits the percentage unit.
- This is lexical unit consistency only; it does not establish semantic entailment, legal accuracy, or lawyer verification. Tests are authored but **not executed**; no GitHub Actions were run.
- PR #2041 is merged; no PR remains open at this checkpoint. Overall estimate remains **76.8%** (0.0 pp change), because no repository test execution or end-to-end acceptance was added. Lawyer verification remains 0%.

## Manual security matrix coverage correction — 2026-11-27

- Found that `scripts/security_regression_check.sh` contained a conditional special execution path for `test_trusted_proxy_client_ip.py` (development environment) but did **not** list that module in its `tests` array, so the special branch was unreachable.
- Registered `test_trusted_proxy_client_ip.py` in the explicit manual matrix and added it to `REQUIRED_SECURITY_MODULES` in `tests/test_security_matrix_registration.py` so future omission is caught by the registration contract.
- Commits: matrix `d8c89116e112d53ee9feffbc7ce02a1c69f343c1`; registration `527241c2ed09af15916164508b9193fa205f9408`.
- GitHub read-back confirms the module is now listed in both locations; registration tests and the full manual matrix were not executed. This fixes a coverage omission in the manual test runner, not a test pass or security sign-off.
- Overall estimate remains **76.8%** (0.0 pp change); no runtime evidence. Pilot remains **NOT READY**.


## Manual security matrix duplicate and formatting correction — 2026-11-27

- Read-back of the explicit security regression matrix found the trusted-proxy module listed twice and six module entries with accidental indentation/blank-line formatting. The duplicate would cause the registration contract's no-duplicates test to fail and execute the proxy test twice.
- Removed the duplicate, normalized the six entries, and verified the resulting matrix text via GitHub read-back: 100 module entries, no duplicates, and exactly one trusted-proxy module entry. This is static parsing/read-back only; the registration test and security matrix were not executed.
- Direct-main commit: `9da78afdc3e5bea98b5fbaad795072e7b7d3d079`.
- PR #2042 was reviewed and squash-merged as `039e7249ce365050977037d187f758005c411cb0`: the claim-support numeric tokenizer now recognizes Arabic percent symbol `٪` as a unit marker and adds regression coverage for matching `10٪` to `10 بالمئة` and rejecting evidence without the unit. Tests were authored but not executed; this is lexical consistency only.
- Overall project readiness estimate remains **76.8%** (+0.0 pp) because neither repository tests nor app/tenant/browser acceptance have been executed. Lawyer verification remains **0%**; pilot remains **NOT READY**.


## #1903 exact-version source-matched retrieval continuation — 2026-12-02

- Rebased the source-matched retrieval work onto current `main` (`7b7a5b7bdfea1a85d9ded39da4053e8c91310431`) in branch `issue-1903-exact-version-retrieval-20261202`; opened draft PR [#2068](https://github.com/abdelmalek384/legal_copilot_latest/pull/2068). Branch head at this checkpoint: `3ccef136a2fb6be15dbaac18169b74e86b04f4b9`; compare: 13 commits ahead, 0 behind.
- Corrected the stale integration description: `citation_provenance()` on current main already calls `load_source_match_evidence(c, version_id, source_id)` for the exact registry version/source. The remaining gap was the dedicated candidate-search scope, which main still returned as an empty list.
- Added a separate `firm_test_source_matched` candidate query/dispatch. It requires the non-production feature flag, exact configured test firm and separate policy approval; binds each chunk to its registry document/version/source and latest evidence revision; requires all six permitted uses, matching registry/evidence dates and original hash, independent-copy identity/hash, complete article inventory, primary-source differences resolved, source/version permission evidence, and no lawyer-approval or failed-review event. Existing central permission-register and source-status gates remain in force.
- Added an explicit SQL `chunks.case_id IS NULL` restriction and public-scope matter rejection. Candidate hits remain `verified=false`, `in_force=false`, `applies_as_of=false`, and pending review. `verified_corpus`, production gates and legal verification flags are unchanged.
- Hardened `source_match_evidence_ready()` to require the evidence packet's version ID to match the hit/provenance version; nested registry provenance, when present, must carry matching source and version IDs. Added synthetic regressions for packet-version rebinding, missing nested registry identity and matter-linked chunk exclusion.
- Registered the candidate retrieval test module in the focused Python 3.12 workflow and explicit security regression matrix.
- Prior code-equivalent PR #2051 CI (source head `16dc4ef86ffadd576d890fbb94f36eb56ff19802`) passed 111 focused tests in Python 3.12.16, but this is **not** exact-head evidence for #2068. The prior full Tests job failed (228 tests, 31 failures, 12 errors) and browser acceptance failed (21 tests, 2 failures, 6 errors). Exact-head CI for #2068 is pending.
- Local checkout attempt failed with exit 128 because DNS could not resolve `github.com`; no local repository tests were run.
- PR #2051 was closed unmerged and its branch was 55 ahead / 129 behind current main; it was not reused. PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- Progress: #1903 remains **82% draft implementation** (0.0 pp change); exact-head tests/review remain pending. Whole-project estimate remains the latest repository-recorded **76.8%** (not independently recalculated). Lawyer verification remains **0%**. Pilot remains **NOT READY**.


## #1903 exact-version retrieval — CI remediation checkpoint (2026-12-02)

- Current main at checkpoint: `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Active draft PR #2068 branch `issue-1903-exact-version-retrieval-20261202`, code head `74747b08cd5f7d6b4126b7e95db67df5d1361853`.
- Exact-head focused CI passed 113/113 tests on Python 3.12.16 (run `46845323646`, job `143336016929`): 48 document-intelligence, 35 research-inspector, 13 answer-tier, 17 candidate-retrieval. This includes public search dispatch in shared/separate runtime fixtures and optional combined-schema matter exclusion.
- CI first found two defects and they were corrected: answer preflight now carries exact hit/provenance version identity into the trust classifier; candidate query now introspects the schema and only adds `chunks.case_id IS NULL` when that column exists. The isolated legal_corpus profile keeps corpus chunks separate from matter chunks without a nonexistent column.
- Security workflows: CodeQL and dependency audit passed on the same code head. Full Tests still fails at frontend UX/accessibility (229 tests, 31 failures, 12 errors); Non-database safety fails at frontend Arabic/English UX contract; Browser acceptance fails (21 tests, 2 failures, 6 errors).
- PR #2050 was reviewed: merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; exact-head focused source-trust CI passed 96 tests, CodeQL/dependency audit passed, but full UX/browser suites remained failing.
- Local clone attempt still fails DNS (exit 128); no local repository tests. Owner-operated fictional-data Mac pilot and independent review remain outstanding.
- #1903 implementation estimate: **86%** (+4 percentage points). Overall project estimate remains **76.8%** (+0.0 pp). Lawyer verification **0%**; pilot **NOT READY**. No Law 14/2025 activation or verified-corpus/production gate relaxation.


## PR #2068 documentation-only exact-head rerun — 2026-12-02

- Documentation-only head `ef40912a48ff65a668a8ebc37715d89ab6ce2721` repeated the focused source-trust job successfully: 113/113 tests, Python 3.12.16, job `143337906775` in run `46845882514`. CodeQL and dependency audit also passed. Application code is unchanged from code head `74747b08cd5f7d6b4126b7e95db67df5d1361853`.
- Full Tests and Non-database safety still fail at frontend UX contracts. Browser acceptance run `46845882575` was still running at the time of this update; do not claim a result until its job concludes.


## P1 research UI acceptance follow-up — 2026-12-02

- Draft PR #2069 branch head `7a027469ab81ca7e79910acce5c8fd6a8f5ba18d` updates current navigation labels, matter sub-navigation selectors, research composer test setup and visible matter control locator; adds explicit accessible labels to rating/export actions and constrains evidence panel to the reference width.
- Focused Python 3.12.16 CI passed 96 tests (48 document intelligence, 35 research inspector, 13 answer-tier). Full Tests and Non-database UX contracts still fail (229 tests, 31 failures, 12 errors). Browser run `46846733048` and CodeQL run `46846733106` were still running at checkpoint; dependency audit passed.
- Frontend estimate remains 72% (0.0 pp); overall estimate remains 76.8% (0.0 pp). PR #2069 is draft/unmerged; no backend source-trust policy changed.


## 2026-12-03 verification checkpoint

- Rechecked current main (`7b7a5b7bdfea1a85d9ded39da4053e8c91310431`), issue #1903, PR #2068 and PR #2069. #2068 remains draft at `b81999dbb65540537c301629ed7fbb01cc81e4b2`; #2069 remains draft at `f6305e81bd43e82d968d010c907b1b3418be1e22`.
- #2068 latest aggregate workflow `46847029679` failed; full Tests and browser jobs failed. CodeQL `46847029642` and dependency audit `46847029647` passed. Previously recorded 113/113 focused tests are from application-code head `74747b08cd5f7d6b4126b7e95db67df5d1361853` and must not be represented as a new run at the latest documentation head.
- #2069 browser `46847304196` and Non-database `46847304256` failed; CodeQL `46847304094` and dependency audit `46847304115` passed.
- Local clone attempt failed with DNS resolution (exit 128); no local tests. No progress percentage change. #1903 remains 86% draft; overall remains 76.8% recorded estimate; lawyer verification 0%; pilot NOT READY.


## 2026-12-04 exact-head verification

- PR #2068 head `0e44c4c0c185c6178d38c1459497f3e5bb0a2bda` remains open/draft/unmerged. Issue #1903 remains open. PR #2051 is closed unmerged; PR #2069 remains open/draft.
- Exact-head focused source-trust job `144114252015` in run `47066360052` passed 113 tests on GitHub-hosted Python 3.12.16: document intelligence 48, research inspector 35, source-matched answer tier 13, candidate retrieval 17. Commands and counts are in `docs/verification/TEST_LEDGER.md`.
- Same-head CodeQL run `47066359616` and dependency audit `47066359726` passed.
- Full Tests job `144114252541` failed: 229 tests, 31 failures, 12 errors at frontend UX/accessibility contract. Non-database job `144114250069` failed at frontend Arabic/English UX contract. Chromium job `144114277035` in browser run `47066359746` failed: 21 tests, 2 failures, 6 errors; history-filter focus regression remains explicit.
- Local clone/runtime remains unavailable in this execution context; no local test run is claimed. #1903 remains 86% draft implementation (0 pp); overall recorded estimate remains 76.8% (0 pp), not independently recalculated. Lawyer verification 0%; pilot NOT READY.
- No production or `verified_corpus` gate changed; no Law 14/2025 activation; no PR merged.


## Engineering checkpoint — 2026-12-05 — #1903 and acceptance status

- Current PR #2068 head read from GitHub: `d32b6f6aa7deaa253db76efd189925a6611f117d`. Focused source-trust CI passed 113/113 on Python 3.12.16 (run `47301920940`, job `144935310252`); dependency audit and CodeQL/Bandit Python and JavaScript/TypeScript jobs passed (runs `47301920982` and `47301920973`).
- Full Tests and Non-database UX each failed: 229 tests, 31 failures, 12 errors (runs `47301920940` and `47301920980`). Browser acceptance failed 21 tests with 2 failures and 6 errors (run `47301920967`). The research filter-focus assertion still fails; layout/evidence controls assertion fails; additional Playwright locator/focus timeouts affect accessibility smoke, CSV, owner workflow, navigation and inspector tests.
- #1903 remains 86% draft implementation; no percentage increase this checkpoint. Overall 76.8% remains the last repository-recorded estimate and is not independently recalculated. Lawyer verification remains 0%; owner-operated fictional-data pilot and independent review remain outstanding.
- PR #2068/#2069 remain draft and unmerged; PR #2050 is merged. No production/verified-corpus gate was changed; no Law 14/2025 activation or rights inference. Pilot NOT READY.
- Hosted CI was available; local checkout is not established. Do not describe these Actions runs as local execution.


## Engineering checkpoint — 2026-12-06

- Live GitHub read-back: #2068 open/draft/unmerged, head `9250e793ff19065d1d16d9d6c26d519f30b762b4`; #2069 open/draft/unmerged; #2050 merged. Issue #1903 remains open.
- Current main commit identified by compare: `3373b935c126ea11d2b9123f924d11d19cdc41e9`. #2068 has 40 commits ahead, 2 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Do not merge; safe branch synchronization required.
- Inspected current #2068 diff and synthetic retrieval tests. Implementation includes a dedicated candidate scope, exact source/version packet binding, six use-right checks, central permission checks through provenance, test-firm and policy-approval gates, fail-closed exception handling, and separate corpus schema handling. No code changed this run.
- Exact-head CI for `9250e793...` not confirmed. Previously reported 113/113 and security passes are historical/code-equivalent evidence and must not be represented as current-head verification. Full UX/browser failures remain outstanding.
- #1903 remains provisionally 86%; overall estimate remains recorded 76.8% with no change. No tests run locally. Pilot NOT READY; no production/verified-corpus relaxation and no Law 14/2025 activation.


## 2026-12-07 — #1903 exact-head CI and branch reconciliation

- Live GitHub read-back: issue #1903 remains open. PR #2068 remains open/draft/unmerged at `235a1f1d61eb5c82c951d200c598866209534d44`; current main compare commit `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; 44 ahead / 3 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Main-only changes since the merge base affect changelog/manual reconciliation and backup/recovery/original-file/tenant-storage tests, not `app.py`. Do not merge without synchronizing and full verification.
- Latest exact-head focused CI: run `47627787754`, job `146013119446`, GitHub-hosted Python 3.12.16; document intelligence 48, research inspector 35, answer-tier 13, candidate retrieval 17: **113/113 passed**, exit 0. CodeQL run `47627787760` and dependency audit `47627787784` passed.
- Full Tests job `146013119232` failed at frontend UX/accessibility: 229 tests, 31 failures, 12 errors. Non-database job `146013119172` failed at frontend Arabic/English UX contract. Browser run `47627787770`, Chromium job `146013131657`, failed: 21 tests, 2 assertion failures, 6 errors. Explicit assertions: research layout/evidence controls and focus retention while filtering history. Errors are Playwright locator/click/focus/wait timeouts across accessibility, CSV validation, owner workflow, navigation, accessible names and research inspector scope.
- PR #2069 remains separate, open/draft/unmerged; frontend/browser acceptance is not resolved. PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- The P0 candidate retrieval implementation and synthetic tests were inspected: exact source/version binding, latest evidence packet, all six use permissions, central source permission, test-firm/policy gate, and matter exclusion remain in place. Candidate hits stay unverified/not in force. No app-code edit was made this checkpoint; no local tests. Prior local clone attempts failed DNS, exit 128.
- #1903 remains 86% provisional draft implementation (0 pp); overall 76.8% remains an unrecalculated historical estimate (0 pp). Independent review, tenant/corpus acceptance, owner-operated fictional-data pilot, rights confirmation and lawyer review remain outstanding. Pilot NOT READY. No verified-corpus/production relaxation; no Law 14/2025 activation.
\n\n## 2026-12-08 verified checkpoint\n\n- #1903 PR #2068 exact head `2937b610f3b9578d595e416d012b70baf69ffce9`: focused CI 113/113 passed on Python 3.12.16 (run `47783200749`, job `146506919052`). CodeQL and dependency audit passed.\n- Full Tests and Non-database jobs failed: 229 tests, 31 failures, 12 errors each. Browser failed: 21 tests, 2 failures, 6 errors. No full acceptance claim.\n- Current `main` is `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; #2068 is 48 ahead / 3 behind. Rebase/synchronization remains outstanding.\n- No application code or local test execution this run. #1903 86% (0 pp); overall historical 76.8% (0 pp). Pilot NOT READY; no production/verified-corpus policy relaxation or Law 14/2025 activation.\n

## Live repository checkpoint — 2026-12-09

- Current `main`: `4cbfab8472bd433e6491b98d6290829dd8a01e5f`. PR #2068 head: `dcd55c130a0c5ac96bd91cbd7f4e3b3a6d789660`; GitHub compare reports 52 commits ahead / 3 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Do not merge until the branch is safely synchronized and revalidated.
- PR #2068 remains open, draft and unmerged. PR #2069 remains separate, open and unmerged. PR #2050 is closed/merged; its historical CI defects are not treated as current passes. Current open PR list also includes #2097 and #2098 for bounded reconciliation work; both are draft and unmerged.
- Exact-head GitHub Actions for #2068 head `dcd55c130a0c5ac96bd91cbd7f4e3b3a6d789660`: run `48021108420`, focused job `147322131449`, Python 3.12.16. Commands `PYTHONPATH=. python tests/test_document_intelligence.py` (48), `PYTHONPATH=. python tests/test_research_inspector.py` (35), `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` (13), and `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` (17) all exited 0; total 113/113. This is hosted CI, not local execution.
- Same head: CodeQL run `48021108379` passed; dependency audit run `48021108392` passed. Full Tests run `48021108420`, job `147322131038`, failed at frontend UX/accessibility contract: 229 tests, 31 failures, 12 errors (exit 1). Non-database run `48021108374`, job `147322131172`, failed at the same frontend Arabic/English UX contract (exit 1). Browser run `48021108555`, job `147322154174`, failed: 21 tests, 2 failures, 6 errors (exit 1); explicit assertions include outdated research-controls selector/Arabic subtitle contract and history-filter focus loss. These are not accepted or waived.
- Live main source read-back confirms `app.py` imports `load_source_match_evidence` and the answer trust-tier helper. PR #2068 contains the separate source-matched retrieval SQL, exact packet/source/version checks, test-firm/policy gates, and 17 synthetic retrieval tests. The PR implementation remains distinct from ordinary verified-corpus retrieval; do not relax `verified_corpus`, production, or lawyer-review gates.
- Current main's four project documents still show the 2026-11-28 baseline; the newer project-state records exist on the unmerged #2068 branch, not on main. This checkpoint is appended to the existing PR branch only. It does not certify main or resolve the stale base.
- Local checkout attempt `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` failed with exit 128: `Could not resolve host: github.com`. No local repository tests were executed.
- #1903 remains provisionally 86% implementation; no percentage increase this run. Overall estimate remains the last recorded 76.8%, not independently recalculated. Independent review, branch synchronization, full UX/browser acceptance, test-firm isolation acceptance, owner-operated fictional-data pilot and legal rights/lawyer evidence remain outstanding. Pilot NOT READY.


## 2026-12-10 P0 #1903 adapter hardening

Added a fail-closed guard at the source-match provenance adapter: incomplete six-use permissions or a non-strict affirmative reuse-rights flag now return no evidence packet. Added a synthetic direct-adapter regression for a latest incomplete evidence revision. Commits: `b73699d540dacbdff8b1b98eb5c5c1e33dc9233a`, `66db7bb6243af7486175b7e69b0527590e0c156f`. Exact-head CI pending; no tests claimed. #1903 remains 86% (unchanged), overall recorded estimate 76.8% (unchanged), pilot NOT READY. No production or verified_corpus gate relaxation; PR remains unmerged.


## 2026-12-10 exact-code-head CI result

- Code/test head: `66db7bb6243af7486175b7e69b0527590e0c156f`; hosted run `48503895267`; focused job `149004756565`; GitHub Actions Ubuntu runner, Python 3.12.16; hash-locked requirements installed successfully.
- Commands and outcomes: `PYTHONPATH=. python tests/test_document_intelligence.py` — 48 passed, exit 0; `PYTHONPATH=. python tests/test_research_inspector.py` — 35 passed, exit 0; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` — 13 passed, exit 0; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` — 17 passed, exit 0. Total focused source-trust suite 113/113; focused job conclusion success. This includes the new direct-adapter incomplete-rights regression.
- Same run full `test` job `149004755992` failed at step 9, `Test frontend UX and accessibility contract`; subsequent steps skipped. This is not a source-matched test failure. Browser run `48503895313` was cancelled when a newer commit superseded it; do not count as pass/fail acceptance.
- Non-database run `48503895238` was still in progress at inspection; its frontend Arabic/English UX contract step had already failed. Newer-head runs for commit `fc481bcb56daf1396c3464feee759e14a95f86e4` were in progress at last check: Tests `48503939799`, CodeQL `48503939706`, Browser `48503939721`, Dependency audit `48503939717`, Non-database `48503939725`. Results pending; no status inferred.
- No local tests were run. Local clone remains blocked by DNS (previous `git clone --depth=1 ...` exit 128, `Could not resolve host: github.com`).
- #1903 remains 86% provisional; overall historical estimate 76.8% unchanged. Full frontend/browser acceptance, independent source/tenant review, owner-operated fictional-data pilot, rights confirmation and lawyer review remain open. Pilot NOT READY.


## 2026-12-11 automation checkpoint — live repository reconciliation

- Repository default branch is `main`; exact current main ref read from GitHub Git Data API: `4cbfab8472bd433e6491b98d6290829dd8a01e5f`. Existing #1903 PR branch `issue-1903-exact-version-retrieval-20261202` is at `7d86a4bebb5d8d25e00d8fa3e766e51d8502e904`; compare main...branch: 66 ahead / 3 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Main-only commits since merge base touch CHANGELOG, reconciliation notes, backup/recovery and storage acceptance tests/helpers. Do not merge until synchronized and all tests rerun.
- PR #2068 metadata confirms open/draft/unmerged, base main at stale SHA `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`, head `7d86a4bebb5d8d25e00d8fa3e766e51d8502e904`. PR #2069 remains open/draft/unmerged at `f6305e81bd43e82d968d010c907b1b3418be1e22`. PR #2050 is closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- P0 code/test commit `66db7bb6243af7486175b7e69b0527590e0c156f` is included in PR #2068 history. Hosted run `48503895267`, focused job `149004756565`, Python 3.12.16: four commands passed (document intelligence 48; research inspector 35; source-matched answer tier 13; candidate retrieval 17), 113/113 total, each exit 0. This includes the direct adapter regression rejecting a latest evidence revision with incomplete six-use permissions. The latest PR head is documentation-only after this code/test commit; do not imply local execution.
- Newer documentation-head run `48504032403` on `7d86a4bebb5d8d25e00d8fa3e766e51d8502e904`: focused job `149005217276` succeeded; aggregate test job `149005217805` failed at frontend UX/accessibility contract. Non-database run `48504032303`, job `149005216727`, failed at frontend Arabic/English UX contract. Browser run `48504032302`, Chromium job `149005260180`, failed at real-browser acceptance. Dependency audit `48504032237` and CodeQL `48504032352` succeeded. Failure counts were not copied from older runs; inspect exact logs before quoting counts.
- PR #2050 review: merged commit `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; its head `af9a9c3c50caf9435ead45305f43b81c40dc931f` workflow runs: focused source-trust job `141287346344` succeeded, aggregate Tests job `141287346231` failed at frontend UX/accessibility contract, Non-database run `46244139990` failed at Arabic/English UX, Browser run `46244140091` failed; CodeQL `46244140007` and dependency audit `46244139995` succeeded. The PR description explicitly says tests not run; CI evidence above is separate hosted workflow evidence. The patch includes bounded chunked encrypted-backup reads, fixture/indentation/mock fixes, and bounded symlink-safe candidate input parsing. No new #2050 change is warranted after merge; retain these failures as historical context, not current P0 test results.
- Source read-back confirms `citation_provenance()` attaches the adapter packet bound to registry `version_id` and `source_id`; candidate search is separate and checks exact row/source/version, latest packet identity, source status, no matter case, and the test-firm gate. The adapter now rejects anything other than the exact six-use set and strict integer reuse-rights approval. Candidate rows remain `verified=0`, `in_force=0`; verified-corpus SQL remains separately strict.
- Local checkout attempt: `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest`; environment command exited 128: `Could not resolve host: github.com`. No local repository tests executed. Hosted CI is the only test execution evidence in this checkpoint.
- #1903 remains 86% provisional implementation (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall 76.8% is the last recorded historical estimate (0 pp, not recalculated). No readiness increase. Branch sync, full frontend/browser acceptance, independent source/tenant review, owner-operated synthetic pilot, source-specific rights clearance and lawyer review remain open. Pilot NOT READY. No production, `verified_corpus`, lawyer-verification, or Law 14/2025 gate relaxation.


## 2026-12-12 — P0 #1903 adapter boundary hardening

The existing #2068 branch now has a further narrow change: the evidence adapter itself rejects any latest packet whose validator, article inventory, primary-source comparison, publication/effective-date verification or reuse-rights flag is not strict integer 1. It also rejects an independent-copy hash equal to the original capture hash. A synthetic test inserts later revisions with each evidence flag independently failed while preserving all six approved-use records, and expects direct adapter loading to return None.

Commits: `63bc71315e20f7cdca9f15e0be468a464517910a` and `625a4990c04d23f43ad29587d5f123466d623214`. No Actions runs were returned for these exact commits at inspection; tests are not claimed. Current `main` is `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; #2068 branch is 72 ahead / 3 behind. Local checkout remains unavailable due DNS (clone exit 128). Keep #2068 draft/unmerged; no production or `verified_corpus` policy change. Pilot NOT READY.


## 2026-12-12 CI correction — synthetic fixture constraint

The first hosted run after the new direct-adapter gate regression exposed a fixture error, not an application failure: GitHub Actions run `48954189417`, focused job `150568205822`, Python 3.12.16. The first three commands passed (48 + 35 + 13 = 96); `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` ran 18 tests and failed one subtest with `sqlite3.IntegrityError: approved use requires affirmative reuse-rights evidence` when the test attempted to attach six use rows to a revision with `reuse_rights_allowed=0`.

Corrected regression commit `baa3763c7179950788f4c2c2f47c9e41b6635191`: only add the six use rows where the schema permits them; for the denied-rights case, retain no use rows, matching the schema trigger. Also added a byte-identical independent-copy hash regression. The correction has NOT been executed; `fetch_commit_workflow_runs` returned no run for this commit at inspection. Do not report a pass. Earlier failed run remains part of the ledger.


## 2026-12-13 live checkpoint

P0 #1903 remains active on PR #2068. Current main is `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; the existing branch is 85 ahead / 3 behind (merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`). No unsafe rebase or merge was attempted. The PR adapter contains stronger fail-closed checks than main: strict-positive evidence flags, exact six-use permission set, and distinct independent-copy hash. Corrected regression commit `baa3763c7179950788f4c2c2f47c9e41b6635191` has no associated workflow runs returned and remains untested. The prior focused 113/113 does not apply to it. Local checkout remains blocked by DNS (clone exit 128). #1903 remains 86% (0 pp); overall historical estimate 76.8% (0 pp). Full UX/browser acceptance, branch sync, independent security/legal review and fictional-data pilot remain outstanding. PRs #2068/#2069 remain draft/unmerged; #2050 remains merged. No production or `verified_corpus` relaxation. Pilot NOT READY.


## 2026-12-14 checkpoint

PR #2068 exact-head focused CI on `422ed2509aad613a3a52ee98e34f966e6072b1a2`: 115/115 passed in GitHub Actions run `49089040352`, job `151001119393`, Ubuntu 26.04 / Python 3.12.16. Counts: 48 document intelligence, 35 research inspector, 13 answer-tier, 19 candidate retrieval. Full Tests remains failed (229 tests, 31 failures, 12 errors) at frontend UX/accessibility; Non-database Arabic/English UX and browser acceptance fail. CodeQL and dependency audit pass. Main divergence 89 ahead / 3 behind (main SHA `4cbfab8472bd433e6491b98d6290829dd8a01e5f`, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`). Local clone on 2026-12-14: exit 128, DNS resolution failure; no local tests. #1903 86% (0 pp); overall historical 76.8% (0 pp). Pilot NOT READY. PRs #2068/#2069 remain draft/unmerged; #2050 merged. No production or `verified_corpus` relaxation, no lawyer-verification promotion, no Law 14/2025 activation.

## 2026-12-15 live checkpoint — current PR head and workflow reconciliation

- Live GitHub PR #2068 is open, draft, unmerged; head branch `issue-1903-exact-version-retrieval-20261202`, current head `106d359a52840b092eb0abdcf0fcfa70ec9284df`, base `main`. Issue #1903 remains open. PR #2069 remains separate/open/draft; PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- Current main `4cbfab8472bd433e6491b98d6290829dd8a01e5f`; compare main...#2068 reports 93 ahead / 3 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No unsafe rebase or merge attempted. The branch remains materially divergent and requires a full checkout/conflict-aware synchronization.
- Read back `tools/source_match_evidence.py` at exact PR head `106d359a52840b092eb0abdcf0fcfa70ec9284df` (blob `b4784a32232c4da33e56f9574c7afffcca2c2516`). Adapter rejects invalid source/version identifiers, nonmatching registry source/version, stale/mismatched dates, invalid SHA-256, original-hash mismatch, identical independent-copy hash, same-source copy, invalid evidence URL, malformed/non-affirmative evidence flags, any failed one of five evidence gates, and any incomplete/duplicate/non-exact six-use set. It returns exact evidence row ID/revision and exact source/version identity. Candidate retrieval remains a separate `firm_test_source_matched` path; rows remain unverified/not-in-force and ordinary `verified_corpus` is not relaxed.
- Current PR-head workflow runs for `106d359a52840b092eb0abdcf0fcfa70ec9284df`: Tests run `49241851821` — focused job `151490034255` succeeded; aggregate job `151490033843` failed at step 9, “Test frontend UX and accessibility contract”. Non-database run `49241851928`, job `151490033346`, failed at step 11, “Test frontend Arabic/English UX contract”. Browser run `49241851846`, job `151490062205`, failed at step 8, real-browser acceptance. CodeQL run `49241851804` succeeded; dependency audit `49241851844` succeeded. Do not infer a full-suite pass from the focused job.
- The earlier focused run `49089040352`, job `151001119393`, was on prior code/documentation head `422ed2509aad613a3a52ee98e34f966e6072b1a2`, not current head. Current head's focused job `151490034255` is successful, but its exact command counts were not independently read from logs in this checkpoint; cite the job conclusion only until logs are inspected.
- PR #2050 was re-read: merged; historical diff contains bounded 1 MiB chunk reads for encrypted backups rather than preallocating the 10.7 GB cap, symlink-safe/bounded candidate JSON parsing, plus test fixture fixes. Its historical CI remains mixed; it is not an open remediation target and is not reopened.
- Local checkout/runtime remains unestablished; earlier `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` failed exit 128 (`Could not resolve host: github.com`). No local tests claimed. Current PR-head hosted focused job passed; aggregate frontend/browser gates remain failed.
- #1903 implementation estimate remains 86% (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall 76.8% remains historical/unrecalculated (0 pp). No readiness increase. Pilot NOT READY. No production, `verified_corpus`, lawyer-verification or Law 14/2025 gate relaxation.


## 2026-12-16 live automation checkpoint

- Live PR metadata: #2068 remains open, draft, unmerged, base `main`, head branch `issue-1903-exact-version-retrieval-20261202`, head SHA `048b8d99a1c5ea9216a783b8da27ac53400e710a`; #2069 remains open/draft/unmerged at `f6305e81bd43e82d968d010c907b1b3418be1e22`; #2050 is closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Issue #1903 remains open.
- GitHub compare `main...issue-1903-exact-version-retrieval-20261202` now reports 97 commits ahead / 5 behind; current main tip `a402efba880c7c0a031c5c992a4a8c9931ddf329`, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. The stale PR base SHA remains the merge base. No unsafe rebase/merge attempted; inspect the five main-only commits and overlap before synchronization.
- Adapter source read-back at application-code head `106d359a52840b092eb0abdcf0fcfa70ec9284df` (blob `b4784a32232c4da33e56f9574c7afffcca2c2516`) confirms strict source/version identity, latest evidence revision, five strict integer evidence gates, exact six-use set, original capture hash binding, distinct independently sourced copy hash, date matching, and HTTPS credential-free evidence URL. Candidate retrieval remains a separate test-firm-only scope; candidates remain unverified/not-in-force. No production or `verified_corpus` policy changed.
- Latest PR-head documentation commit `048b8d99a1c5ea9216a783b8da27ac53400e710a` run `49495435375`: focused job `152372148301` succeeded. Actual job log records commands `PYTHONPATH=. python tests/test_document_intelligence.py` (48), `PYTHONPATH=. python tests/test_research_inspector.py` (35), `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` (13), `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` (19); all printed `OK`, total 115/115, Python 3.12.16, hosted runner. This is hosted CI, not local execution.
- Same documentation-head run: aggregate Tests job `152372147453` failed at frontend UX/accessibility contract; Non-database job `152372147851` failed at frontend Arabic/English UX contract; Browser run `49495435240`, job `152372147574`, failed with 21 tests, 2 failures, 6 errors. Browser logs reproduce obsolete `.research-controls select` visibility assertion and Arabic subtitle mismatch; history filter focus-retention assertion also fails. CodeQL run `49495435419` and dependency audit `49495435397` succeeded. These are not #1903 focused-test failures, but block repository acceptance.
- PR #2050 rechecked: merged; description states tests not run at PR authoring. Historical hosted CI was separately recorded in earlier ledger entries; do not describe the PR description as test evidence. No reopening warranted.
- Local checkout still unavailable: prior `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` failed exit 128, DNS `Could not resolve host: github.com`. No local tests executed. No application-code change made this run; no test or completion claim beyond the hosted CI above.
- Estimates unchanged: #1903 86% provisional (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall 76.8% historical/unrecalculated (0 pp). Pilot NOT READY. Independent review, safe branch synchronization, full UX/browser acceptance, owner-operated fictional-data pilot, explicit source rights and lawyer review remain outstanding. No production, `verified_corpus`, lawyer-verification, or Law 14/2025 gate relaxation.


## 2026-12-17 direct adapter regression update

Live inspection distinguished the actual PR #2068 head branch (`issue-1903-exact-version-retrieval-20261202`) from a similarly named stale branch. The actual PR adapter already enforces strict affirmative evidence flags and exact six-use equality; the earlier apparent gap was a stale-branch/main comparison, not the current PR implementation.

Added a direct-adapter synthetic regression on the actual PR branch: `test_adapter_rejects_each_nonaffirmative_evidence_gate_directly`, covering each of the five flags and asserting `load_source_match_evidence()` returns no packet when any gate is denied. Commit: `7bce4ac359129b6cc9d338474d811f4865cfa732`.

Verification is pending: Actions lookup for this exact SHA returned no `pull_request` runs as of 2026-12-17 10:18 +0200. No local tests were run. Previous 115/115 evidence is from an earlier SHA. Main is `a402efba880c7c0a031c5c992a4a8c9931ddf329`; PR comparison remains 101 ahead / 5 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No rebase/merge. #1903 remains 86% (0 pp), overall historical 76.8% (0 pp); pilot NOT READY. No production or `verified_corpus` relaxation.


## 2026-12-18 exact-head verification — direct adapter gate regression

- Live PR #2068 remains open, draft, unmerged; branch `issue-1903-exact-version-retrieval-20261202`; current head `841f08b463be3cc622b23bdf9929aac1ea806231`. Issue #1903 remains open. PR #2069 remains draft/open; PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`.
- Current main is `a402efba880c7c0a031c5c992a4a8c9931ddf329`. GitHub compare main...PR branch: 106 ahead / 5 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Five main-only commits remain to reconcile; no rebase or merge performed.
- The actual PR branch already contains exact source/version adapter binding, latest-revision selection, strict integer evidence flags, all five affirmative evidence gates, exact six-use permission equality, registry/original SHA binding, distinct independently sourced copy identity/hash, and credential-free HTTPS evidence URL validation. Candidate retrieval is a distinct `firm_test_source_matched` path with test-firm allowlist and policy-approval double gate; matter-linked rows are excluded; candidate records remain `verified=0`, `in_force=0`, under review and not applicable as law. No production or `verified_corpus` relaxation.
- The 2026-12-17 direct-adapter synthetic regression commit `7bce4ac359129b6cc9d338474d811f4865cfa732` is included in the current PR head. It tests each of five individually denied evidence gates and asserts direct adapter rejection.
- Exact PR-head CI: Tests run `50008695618`, focused job `154152510915`, checkout head `841f08b463be3cc622b23bdf9929aac1ea806231`, GitHub-hosted Ubuntu runner, Python 3.12.16. Commands and outcomes: `PYTHONPATH=. python tests/test_document_intelligence.py` — 48 passed, exit 0; `PYTHONPATH=. python tests/test_research_inspector.py` — 35 passed, exit 0; `PYTHONPATH=. python tests/test_firm_test_source_matched_mode.py` — 13 passed, exit 0; `PYTHONPATH=. python tests/test_source_matched_candidate_retrieval.py` — 20 passed, exit 0. Total 116/116; includes the new direct-adapter denied-gate regression. This is hosted CI, not local execution.
- Same-head aggregate Tests job `154152511613` failed at step 9, `Test frontend UX and accessibility contract`; 229 tests, 31 failures, 12 errors, exit 1; subsequent steps skipped. Non-database run `50008696483`, job `154152513239`, failed at step 11, `Test frontend Arabic/English UX contract`, exit 1. Browser run `50008695579`, Chromium job `154152551581`, ran 21 tests: 2 failures, 6 errors, exit 1. Specific browser failures: obsolete `.research-controls select` visibility selector; expected Arabic subtitle text absent; history filtering loses focus from search input. CodeQL run `50008695548` succeeded (JavaScript/TypeScript, Python, Bandit jobs); dependency audit run `50008695633` succeeded. No aggregate acceptance pass.
- PR #2050 historical review remains unchanged: merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; historical CodeQL/Bandit, dependency audit and focused source-trust checks passed, while aggregate frontend UX, non-database UX and browser acceptance failed. No reopening warranted.
- Local checkout still unavailable: prior `git clone --depth=1 https://github.com/abdelmalek384/legal_copilot_latest.git /tmp/legal_copilot_latest` exited 128 (`Could not resolve host: github.com`). No local tests executed. CI checkout and hosted Python 3.12.16 are the only runtime/test evidence in this checkpoint.
- Estimates unchanged: #1903 86% provisional (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall 76.8% is historical and unrecalculated (0 pp). Full UX/browser acceptance, safe main synchronization, independent source/tenant review, owner-operated fictional-data pilot, source-specific rights clearance and lawyer review remain open. Pilot NOT READY. No production, `verified_corpus`, lawyer-verification, or Law 14/2025 gate relaxation.


## 2026-12-19 live reconciliation — exact current PR head

- Live GitHub PR metadata: #2068 is open, draft, unmerged; branch `issue-1903-exact-version-retrieval-20261202`; exact head `d72834a782c76e051fa0cc02bb9f156ba6769297`; base `main` at `a402efba880c7c0a031c5c992a4a8c9931ddf329`. Live compare main...issue-1903-exact-version-retrieval-20261202: **110 ahead / 5 behind**, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. This supersedes earlier 106-ahead comparisons. No rebase, force update, or merge performed.
- Exact-head Actions lookup for `d72834a782c76e051fa0cc02bb9f156ba6769297`: Tests run `50259084896`; focused job `155012943658` succeeded (all four registered source-trust commands: document intelligence, research inspector, firm-test answer tier, candidate retrieval). Full Tests job `155012944399` failed at step 9, “Test frontend UX and accessibility contract”; all later steps skipped. Non-database run `50259084976` failed; Browser run `50259084975` failed; CodeQL run `50259084973` and dependency audit `50259084913` succeeded. The focused job step summaries show success; detailed per-module counts remain the prior recorded 48 + 35 + 13 + 20 = **116/116** only where the associated log/summary is retained. This is hosted CI, not local execution.
- Current main adapter source read-back (blob `6103ea7c11bbac6ebf3a02c8437c56cd91a8028b`) does not contain the PR’s strict all-five-pass and exact-six-use enforcement; PR branch adapter (blob `b4784a32232c4da33e56f9574c7afffcca2c2516`) does. Preserve that delta during synchronization. PR branch also rejects byte-identical independent-copy hashes. The PR test module is `tests/test_source_matched_candidate_retrieval.py`; current PR workflow registers it in the focused and full test matrices.
- Issue #1903 remains open. Acceptance still requires exact test-firm-only access, production denial, no mixing into ordinary/verified corpus search, full evidence/rights completeness, and independent review. PR #2069 remains open/draft/unmerged. PR #2050 remains closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; its description says tests were not run by the author, so historical CI is separate evidence, not author execution.
- No local checkout or tests were executed in this run. The previously recorded clone attempt failed exit 128 due DNS resolution of `github.com`. No local runtime result is claimed. No production or `verified_corpus` relaxation; no lawyer verification or Law 14/2025 activation. #1903 remains **86%** (0 pp); overall historical estimate **76.8%** (0 pp); pilot **NOT READY**.


## 2026-12-20 live repository checkpoint

- Live issue #1903 remains open. Live PR #2068 remains open/draft/unmerged; PR #2050 is closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. No merge or readiness transition was performed.
- Fresh GitHub compare `main...issue-1903-exact-version-retrieval-20261202`: main `a402efba880c7c0a031c5c992a4a8c9931ddf329`, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`, **114 commits ahead / 5 behind**. This supersedes the prior 110-ahead / 5-behind record. No rebase, force update, or merge was attempted.
- Read-back of PR-branch adapter `tools/source_match_evidence.py` (blob `b4784a32232c4da33e56f9574c7afffcca2c2516`) confirms the adapter itself requires all five evidence flags to be integer 1, exact equality with the six permitted-use values, distinct independent-copy source identity and byte hash, registry-matched source/version dates and original capture hash, and a credential-free HTTPS rights-evidence URL. Current main adapter blob `6103ea7c11bbac6ebf3a02c8437c56cd91a8028b` lacks the strict all-five-pass and exact-six-use checks. Preserve the PR-side stronger trust boundary during synchronization.
- Synthetic test read-back confirms direct adapter regressions for each denied evidence flag and identical-copy hash, plus retrieval-level tests for exact version/source identity, incomplete permissions, latest denied revision, matter isolation, production denial, allowlisted-firm enforcement, and unchanged strict `verified_corpus` query. Test file blob: `ea6ab68f03ee4292226594e4dfa28f3f539235aa`.
- Latest previously verified application/test head remains `841f08b463be3cc622b23bdf9929aac1ea806231`: focused job `154152510915` in run `50008695618`, Python 3.12.16 hosted runner, 48 + 35 + 13 + 20 = **116/116**, all four commands exit 0. On that same head, aggregate Tests job `154152511613` failed (229 tests, 31 failures, 12 errors), Non-database job `154152513239` failed, and Browser job `154152551581` failed (21 tests, 2 failures, 6 errors); CodeQL `50008695548` and dependency audit `50008695633` passed. Exact newer documentation-head workflows for `f619364c6c55958719e82faa0e0d2e788421eb01` (Tests `50467776162`, Non-database `50467776167`, Browser `50467776139`) completed with failures; CodeQL `50467776172` and dependency audit `50467776218` passed. No focused pass is claimed for a newer code head.
- Local checkout/runtime remains blocked: prior clone exited 128, `Could not resolve host: github.com`; no local tests executed. No new application-code completion or test result is claimed in this checkpoint.
- PR #2050 was rechecked: its description records tests not run by the author; its merged patch remains in history. Historical CI is separate from author execution. No reopening warranted.
- Estimates unchanged: #1903 **86%** (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall historical estimate 76.8% (0 pp, not recalculated). Full acceptance, safe main synchronization, independent review and fictional-data/legal pilot remain outstanding. Pilot **NOT READY**. No production access, `verified_corpus` relaxation, lawyer-verification promotion, or Law 14/2025 activation.


## 2026-12-21 engineering status

P0 #1903 remains in draft PR #2068. Live GitHub compare reports current main `e1fcdffa11aae21293820ebd892dbbd5e1b84a25`, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`, and PR branch 118 ahead / 9 behind. Do not synchronize by blind rebase: preserve the PR adapter's strict five-flag and six-permission fail-closed checks and inspect the nine main-only commits first.

Exact-head hosted CI for `e33e63017df68b3b2efb0c83ebc12eb6962f509a`: focused job `156136480191` in run `50601256882` passed 116/116 on Python 3.12.16 (48 document intelligence, 35 research inspector, 13 firm-test answer tier, 20 candidate retrieval; all four commands exit 0). Aggregate Tests job `156136480502` failed at frontend UX/accessibility (229 tests, 31 failures, 12 errors, exit 1); Non-database run `50601256947` and Browser run `50601256878` failed. CodeQL `50601256866` and dependency audit `50601256879` passed. These results are for the specified commit, not any later head.

Local runtime retry `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` failed exit 128 (`Could not resolve host: github.com`). No local tests were executed. PR #2050 remains merged; its author statement says tests were not run during authoring. #1903 86%, frontend 72%, security 80%, legal/compliance 43%, business readiness 28%, overall historical estimate 76.8%: all unchanged (0 pp). Pilot NOT READY. No production access, `verified_corpus` relaxation, lawyer-verification promotion, or Law 14/2025 activation.


## 2026-12-22 verified checkpoint

2026-12-22 live checkpoint: #1903 / PR #2068 open, draft, unmerged at 14d4defa6906fdee05b87a44ca1e45ef86736b8c. Current main d94222bd7e2bb3de8d0d030ba47554926771b628; merge base 7b7a5b7bdfea1a85d9ded39da4053e8c91310431; PR branch 122 ahead / 12 behind. Exact-head hosted focused tests passed 116/116 (Python 3.12.16, four commands, exit 0) in run 50763595609/job 156648743647. Aggregate tests failed at frontend UX step 9 (229 tests, 31 failures, 12 errors, exit 1); Non-database and Browser workflows failed; CodeQL and dependency audit passed. No local checkout/test execution. Keep P0 at 86%, overall historical estimate 76.8%, all percent changes 0 pp. Pilot NOT READY. No production access, verified_corpus relaxation, lawyer-verification promotion, or Law 14/2025 activation.


## 2026-12-23 live GitHub checkpoint

- Live repository metadata: public repository, default branch `main`. Issue #1903 remains open; PR #2068 remains open, draft, and unmerged. Current PR head: `dd448eb1cfe8285a231707e0f8de7a7e3c7b2bb6`; base SHA: `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`.
- Current main SHA: `d94222bd7e2bb3de8d0d030ba47554926771b628`. Live compare main...PR: 126 ahead / 12 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No rebase, merge, or force update performed.
- Adapter read-back: PR blob `b4784a32232c4da33e56f9574c7afffcca2c2516`; main blob `6103ea7c11bbac6ebf3a02c8437c56cd91a8028b`. Main validates flag types but does not require all five flags to equal 1 and permits an incomplete/empty approved-use set. PR additionally requires all five affirmative flags, exact equality to the six-use allowlist, and byte-distinct independent-copy hash. Preserve the PR's stricter trust boundary when synchronizing.
- Synthetic candidate retrieval test blob: `ea6ab68f03ee4292226594e4dfa28f3f539235aa`. It contains adapter, exact identity, evidence/rights, matter isolation, and test-firm/production boundary regressions. No production or `verified_corpus` relaxation.
- Exact current PR-head CI: run `51008754093`; focused job `157479418760` succeeded, and focused steps for document intelligence, research inspector, answer tier, and candidate retrieval all concluded success. Aggregate job `157479418123` failed at step 14, responsive workspace layout regression; earlier frontend UX contract step 9 succeeded on this run. Non-database run `51008754150` and Browser run `51008754122` failed; CodeQL `51008754166` and dependency audit `51008754077` passed. Focused job step summaries are green; exact per-module counts were not returned in the step-summary payload for this run, so do not restate 116/116 as a newly confirmed count for this head.
- PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Historical workflows: dependency audit `46244139995` and CodeQL `46244140007` passed; Non-database `46244139990`, Tests `46244140013`, and Browser `46244140091` failed. The PR description says tests were not run during authoring; historical CI is separate evidence.
- Local checkout/test blocker remains unresolved. No local tests were run in this session. Prior direct Git connection failed with exit 128 because DNS could not resolve github.com. GitHub-hosted CI is the only test execution evidence available.
- Estimates unchanged: #1903 86% (0 pp); frontend 72%, security 80%, legal/compliance 43%, business readiness 28%; overall historical estimate 76.8% (0 pp; not recalculated). Pilot NOT READY. No production enablement, lawyer-verification promotion, or Law 14/2025 activation.

## 2026-12-25 live checkpoint — repository connector verification

- Repository default branch `main` is `d94222bd7e2bb3de8d0d030ba47554926771b628` (commit: “Fix macOS launcher executable mode and port validation coverage (#2121)”). PR #2068 remains open, draft, unmerged; head `6acd2f2fc36de10837d61ac335baeb727c5f1b65`, base `main`. GitHub compare `main...issue-1903-exact-version-retrieval-20261202`: diverged, 145 ahead / 12 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Do not blind-rebase.
- Issue #1903 remains open (updated 2026-12-24 08:48:19Z; 31 comments). Acceptance still requires exact version/source binding, full evidence and six-use rights package, test-firm-only candidate retrieval, and no production or ordinary `verified_corpus` relaxation.
- Current PR adapter blob at head `6acd2f2...`: `b08c5836f28e7934cd46382cbd6b165bfa6ba754`. It selects the newest evidence revision for the requested version before validating source identity, uses a LEFT JOIN for independent-copy lookup, rejects source/version mismatch and byte-identical independent-copy hashes, requires all five evidence flags to be integer 1, and requires the exact six-use set. Current PR synthetic test blob: `cf878c91a109d63d3caaf56d4225289a97f67972`; the regression includes a newer conflicting-source revision. This is source inspection, not a new test execution.
- Exact-head Actions for `6acd2f2...`: Tests run `51549072194`, focused job `159316354887` succeeded; aggregate job `159316354395` failed at step 14 “Test responsive workspace layout regression contract”. Non-database run `51549072132`, job `159316353840`, failed at step 12 “Test deployment preflight”. Browser run `51549072252`, job `159316429323`, failed at step 8 browser acceptance. Dependency audit run `51549072177`, job `159316354357`, failed at step 5 dependency audit. CodeQL run `51549072230` succeeded. The focused job status is success; this lookup did not expose individual test counts or logs, so do not assert 116/116 for this run.
- PR #2050 is closed and merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Its PR body says tests were not run during authoring. It is historical; do not reopen absent a concrete regression.
- Local runtime attempt: `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` from the available container failed, exit 128: DNS could not resolve `github.com`. No local checkout or local tests. GitHub connector was usable for read operations; no application code was changed this run.
- Progress: #1903 remains 86%; overall historical estimate 76.8%; legal/compliance 43%; business readiness 28%. Change this run: 0 percentage points. No production access, `verified_corpus` relaxation, lawyer-verification promotion, or Law 14/2025 activation. Pilot NOT READY.
- Next: obtain a real Git runtime; reconcile 12 main-only commits while preserving PR adapter safeguards; inspect failing workflow logs and fix workspace layout, deployment-preflight fixture, browser acceptance, and dependency audit independently; rerun exact-head focused and aggregate acceptance. Keep PR #2068 draft/unmerged.


## 2026-12-26 exact-head checkpoint

- Current main: `d94222bd7e2bb3de8d0d030ba47554926771b628`. PR #2068 branch `issue-1903-exact-version-retrieval-20261202` now points to `465991eca88871831556a502e0231f01ffd10db3`; compare against main: **152 ahead / 12 behind**, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. PR #2068 remains open, draft, and unmerged. No rebase, force-push, or merge performed.
- P0 adapter unchanged at blob `b08c5836f28e7934cd46382cbd6b165bfa6ba754`; retrieval regression module blob `cf878c91a109d63d3caaf56d4225289a97f67972`. Read-back confirms version-wide latest evidence selection, source/document identity checks, LEFT JOIN independent-source lookup, five integer-1 evidence gates, exact six-use set, distinct source/copy identity and SHA-256, date/hash binding, and credential-free evidence URL. Candidate retrieval remains a separate test-firm-only scope; ordinary `verified_corpus` query remains unchanged.
- New CI-contract fix: commits `c0690a63edc1858dfe90d6fb09e03d212de2b19a`, `a4194022f8c6525db914e116b7fd217f4ef8dfb8`, and `465991eca88871831556a502e0231f01ffd10db3` update `tests/test_workspace_layout_regression.py` to read locally linked CSS assets as well as `static/index.html`. Current main moved workspace rules to `static/design-tokens.css` (blob `92f1e8fae3b949f3d27cd230dbc911cca6f1df9d`), while the test previously inspected only the HTML shell. This explains the exact aggregate failure at responsive-layout step 14. The updated test has **not** yet been executed; no success is claimed.
- Prior exact head `f6df5158e3f62354c39e29b7cf6c1ab106fefc62`, Tests run `51756397883`: focused job `160001063817` passed 48 document-intelligence + 35 research-inspector + 13 answer-tier + 21 source-matched retrieval tests = **117/117**, all four commands completed. Aggregate job `160001063491` failed only at responsive workspace layout contract step 14 (226 tests, 29 failures, 12 errors). Non-database job `160001063258` failed deployment preflight because its fixture omitted `COPILOT_IDENTITY_RATE_LIMIT_KEY` (required non-placeholder value >=32 bytes). Browser job `160001063504` failed (21 tests, 2 failures, 6 errors). Dependency audit job `160001063374` failed: `pypdf==7.1.0`, `CVE-2026-150312`, fixed version 7.2.0. CodeQL jobs `160001063333`, `160001063659`, `160001063662` passed.
- A current open Dependabot PR #2118 proposes `pypdf 7.4.1`; its dependency audit and CodeQL passed, but Tests and Browser acceptance failed. Do not treat the dependency bump as merged or fully accepted. PR #2125's current run also has Tests, Browser and dependency audit failures while CodeQL passed.
- PR #2050 is closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`. Its historical CI: focused source-trust subjob passed 48+35+13 = 96 tests; aggregate Tests failed (226 total, 29 failures, 12 errors); non-database safety failed frontend Arabic/English UX; Browser failed (21 tests, 2 failures, 6 errors); CodeQL and dependency audit passed. PR description explicitly states authoring tests were not run. No reopening warranted absent a concrete regression.
- Local checkout remains unavailable. GitHub connector/API reads and commits work, but Git clone previously failed with exit 128 / DNS resolution; codeload archive retrieval was inaccessible. No local Python tests were run. New test-contract commits have no returned Actions run at inspection.
- #1903 implementation estimate remains **86%** (0 pp); overall historical estimate remains **76.8%** (0 pp). Legal/compliance 43%, business readiness 28%; pilot **NOT READY**. No production access, `verified_corpus` relaxation, lawyer-verification promotion, or Law 14/2025 activation.


Current state: P0 focused CI was 117/117 on the prior head; exact-head full acceptance is not green. The layout regression test was updated to inspect the linked stylesheet, but no new CI result is available. Pilot remains NOT READY.

## 2026-12-26 follow-up — CI fixture corrections

- Commit `58b6267afa9558a9a0eea16092dd6ffdcdcefaf8` updates only the synthetic environment in `tests/test_deployment_preflight.py` to supply a dedicated fixture-only `COPILOT_IDENTITY_RATE_LIMIT_KEY` of at least 32 bytes. The production preflight requirement and validation logic are unchanged; this does not introduce a real secret or weaken the gate.
- The previous head's Non-database run `51920751408` / job `160527160748` failed specifically at `Test deployment preflight` because this fixture omitted the required key. This fix is committed but has not yet been verified by a new exact-head run.
- Workspace layout test contract fix remains in `tests/test_workspace_layout_regression.py` blob `2b6f4ce257843c9c9ef2d03b78ff853adf13a5c3`; it reads linked local CSS as well as the HTML shell. No exact-head test result is yet available for either fixture correction.
- P0 application adapter/retrieval implementation is unchanged; prior focused suite remains 117/117 on `f6df5158e3f62354c39e29b7cf6c1ab106fefc62` only. Do not transfer this result to later commits.


## 2026-12-26 follow-up — exact CI triage after stylesheet-aware test

- On documentation/test head `a1a6dd7f2963db28ba461b66c0a0c08003ada2e0`, Tests run `51920751391`: focused job `160527161548` passed all four commands (48 document intelligence + 35 research inspector + 13 answer-tier + 21 candidate-retrieval = **117/117**). Aggregate job `160527160977` still failed its 21-test workspace-layout contract, now with **3** stale assertions after the stylesheet loading correction: expected answer-tab font size 11px (current CSS is 12px), expected demo banner 10px (current CSS is 12px), and expected research topbar hidden (current main CSS explicitly displays it). The original three-column layout assertion passed after linked CSS was included.
- Commit `9d9e487c6bad0c380fe92f5443c136e7085cd06e` updates those three static test expectations to match the current main stylesheet's 12px values and visible topbar; no product CSS/behavior changed. This is not yet tested on the new head.
- The previous Non-database run `51920751408` / job `160527160748` failed deployment preflight because the separate-database test fixture omitted `COPILOT_IDENTITY_RATE_LIMIT_KEY`. Fixture-only correction commit `58b6267afa9558a9a0eea16092dd6ffdcdcefaf8` supplies a distinct synthetic value >=32 bytes; preflight production checks are unchanged and the correction is unverified.
- Browser run `51920751397` and CodeQL run `51920751326` were cancelled; dependency audit `51920751319` failed on the existing `pypdf==7.1.0` / `CVE-2026-150312` finding. No CI run is currently returned for the newest test/docs commits. Do not treat earlier 117/117 as current-head evidence.


## 2026-12-27 exact-head continuation

- Live GitHub state: issue #1903 remains open; PR #2068 remains open/draft/unmerged, branch `issue-1903-exact-version-retrieval-20261202`, head `1615830506d77785a13405c8d847b2b67a163ccc`. Main remains `d94222bd7e2bb3de8d0d030ba47554926771b628`; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`; compare remains 166 ahead / 12 behind. No rebase, force update, or merge performed.
- Current P0 adapter blob `b08c5836f28e7934cd46382cbd6b165bfa6ba754`; synthetic retrieval test blob `cf878c91a109d63d3caaf56d4225289a97f67972`. Source read-back confirms version-wide latest evidence selection, exact source/version registry binding, five integer-1 evidence gates, exact six-use allowlist, independent source and byte-distinct hashes, date/original-hash binding, and fail-closed URL validation. Retrieval is a separate `firm_test_source_matched` scope with exact firm flag + policy gate; matter scope is rejected; hits remain unverified/not-in-force/not-applicable-as-of. No production or `verified_corpus` relaxation.
- Exact PR-head run `51921035148`, focused job `160528061832`, GitHub-hosted Ubuntu/Python 3.12.16: document intelligence 48, research inspector 35, answer-tier 13, candidate retrieval 21; **117/117 passed**, all four commands exit 0. Aggregate job `160528062048` failed at workspace UI contract: 4 stale expectations because that test read only `static/index.html` while current UI styles are in linked `static/design-tokens.css`; failures: brand fallback selector, sidebar contrast selectors, calendar/document responsive selectors, navigation async error selector. Non-database run `51921035202`, job `160528061781`, failed one reminder CLI test because the assertion expected a literal backslash-n while CLI correctly emits a newline. Browser run `51921035160`, job `160528073364`, failed (21 tests, 5 failures, 10 errors), including missing platform-pilot metrics nav, research-history focus loss, and six unlabeled controls. Dependency audit `51921035176`, job `160528074889`, failed on `pypdf==7.1.0`, `CVE-2026-150312`, fixed version 7.2.0. CodeQL `51921035150` passed.
- New narrow test-only correction committed as `1615830506d77785a13405c8d847b2b67a163ccc`: fix reminder test expectation to assert the actual newline-terminated stderr. Workspace UI regression was also updated to include local linked CSS; exact commit/head verification is pending confirmation. These changes do not alter production behavior or security gates.
- PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; its authoring body explicitly says tests not run. Historical CI must not be presented as author-run evidence. No reopening warranted absent a concrete regression.
- Local checkout/runtime remains unavailable through the current environment; GitHub connector read/write and hosted CI are available. No local Python tests were run. The new test corrections have not yet been executed on their resulting head.
- Estimates unchanged: #1903 86% (0 pp); frontend 72%; security 80%; legal/compliance 43%; business readiness 28%; overall historical 76.8% (0 pp, not recalculated). Pilot NOT READY. No production access, `verified_corpus` relaxation, lawyer-verification promotion, or Law 14/2025 activation.


### 2026-12-27 follow-up — corrected test-only regressions

- Workspace UI test loader commit `55c4f0452343a3a21b07e518a4375bdbe214e7d2` replaces an over-escaped stylesheet regex with a narrow local `href="/static/…css"` matcher and appends the CSS using a real newline. This corrects the first test-only loader edit; no product CSS or runtime code changed.
- Reminder CLI test commit `1615830506d77785a13405c8d847b2b67a163ccc` corrects the expected stderr terminator from a literal backslash-plus-n to the actual newline emitted by `print(..., file=sys.stderr)`.
- Both are test-only changes. They have not been executed on the resulting head. Do not mark the aggregate or non-database workflows green until new exact-head results are inspected.


## 2026-12-28 continuation — source-match chronology boundary

Live GitHub verification (2026-12-28 10:23 Africa/Cairo): main `d94222bd7e2bb3de8d0d030ba47554926771b628`; PR #2068 head before this change `f8bb2c67939146b690f4fb8703b77d0763989251`; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`; compare `main...issue-1903-exact-version-retrieval-20261202` = 177 ahead / 12 behind. PR #2068 remains open/draft/unmerged. Issue #1903 remains open. The PR adapter blob before this change was `b08c5836f28e7934cd46382cbd6b165bfa6ba754`; candidate test blob was `cf878c91a109d63d3caaf56d4225289a97f67972`.

New narrow P0 change: adapter `tools/source_match_evidence.py` now rejects evidence when the exact registry-matched effective date precedes the publication date. This aligns the adapter's direct read boundary with the candidate SQL's existing `effective_date>=publication_date` gate, so callers of `load_source_match_evidence()` cannot receive a chronology-invalid packet even outside the candidate query. Adapter commit `596431bc779a275b694364e77df95ee9cc7cc68e`, blob `85919986e6039f93bb4869ac6818121dff429761`. Added synthetic direct-adapter and retrieval regression for a reversed but registry-matching date pair: test commit `af3ca50ce11655e8698a2013f186016ddcad9149`, blob `83d5a9ada0bd30da26e361d6afdc8dcab3672c43`. These are committed but **not yet executed**; no pass is claimed.

Latest prior PR head `f8bb2c67939146b690f4fb8703b77d0763989251` had focused job `161032855597` PASS, aggregate Tests job `161032855292` FAIL at workspace navigation/visual regression step 15, Non-database job `161032855223` PASS, Browser job `161032869491` FAIL at browser acceptance step 8, dependency audit job `161032858729` FAIL at dependency audit step 5, and CodeQL job `161032887650` PASS. Individual focused test counts were not available from the retrieved job summary; do not restate 117/117 for this head. These results are for the prior head, not the new chronology commits.

Current open PRs now include Dependabot #2130 (`pypdf 7.1.0 -> 7.4.2`), #2131 (`python-multipart 0.0.33 -> 0.0.37`), and #2132 (`fastapi 0.162.0 -> 0.168.4`), created 2026-12-28. PR #2130's run for head `10af82c2fc61561f1f6d432997199c05ddaa1cfc`: Tests failed, dependency audit failed, CodeQL passed; no merge or security-resolution claim. PR #2050 remains merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; its description says tests were not run during authoring. Historical CI is not author-executed evidence.

Local checkout attempt `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` in the container failed with exit 128: DNS could not resolve github.com. GitHub connector access allowed repository reads and commits, but no local Python tests ran. Keep exact-head hosted CI as the verification path. No production or `verified_corpus` relaxation, no lawyer-verification promotion, and no Law 14/2025 activation. #1903 estimate remains 86%; overall historical estimate remains 76.8%; pilot NOT READY. Keep #2068 draft/unmerged pending exact-head CI, aggregate/browser acceptance, and independent rights/tenant review.

## 2026-12-29 scheduled continuation — current repository and exact-head evidence

- Live GitHub read-back: main `d94222bd7e2bb3de8d0d030ba47554926771b628`; PR #2068 branch `issue-1903-exact-version-retrieval-20261202` was at code head `43cc3ab6bbe1cd2955404ee564c9f2b0b0532db5` before this checkpoint. GitHub compare: 183 commits ahead / 12 behind; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. PR #2068 remains open, draft, unmerged. Issue #1903 remains open.
- On code head `43cc3ab6bbe1cd2955404ee564c9f2b0b0532db5`, Actions run `52256250080`, focused job `161598941440`, completed successfully on GitHub-hosted Ubuntu / Python 3.12.16. Retrieved job logs show four commands: document intelligence 48 passed; research inspector 35 passed; firm-test answer tier 13 passed; isolated candidate retrieval 22 passed. Total **118 passed**; all four steps succeeded. This is hosted CI evidence, not local execution.
- Same code head aggregate Tests run `52256250080`, job `161598940682`, failed at step 15 `Test workspace navigation and visual regression contract`; preceding step 14 responsive workspace regression passed. The log identifies stale test assertion in `tests/test_workspace_ui_fixes.py::test_navigation_awaits_page_and_renders_visible_failure`: it expected `try{await f()}catch(error)`, while current handler awaits the page and then scrolls before the catch. A narrowly scoped test-only correction was committed as `f7716d178b42f442168b86d85693551591fd6e6c` (blob `2b84843d2cb3aca92f0d7f74a788f04927a2052e`): assert the navigation prefix and awaited-render/scroll/catch contract separately. **This correction has no Actions run yet and is unverified.**
- Non-database run `52256250092`, job `161598940745`: success; all 20 named steps passed, including source-permission register, acquisition/release gates, deployment preflight, reminder tests and exact-commit device acceptance gate. CodeQL run `52256250134`: all Python, JavaScript/TypeScript and Bandit jobs passed. Browser run `52256250101`, Chromium job `161598947395`: failed, 21 tests, 5 failures, 10 errors; concrete failures include platform-pilot metrics navigation, research-history search focus retention and six visible controls without accessible names. Dependency audit run `52256250150`, job `161598947553`: exit 1; hash-locked set reports `pypdf==7.1.0`, `CVE-2026-150312`, fixed version 7.2.0.
- PR #2050 current read-back: closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; its description says tests were not run during authoring. Do not conflate that statement with later historical Actions evidence.
- Local runtime retry `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` failed in the current container with exit 128: `Could not resolve host: github.com`. No local checkout or local tests were obtained. GitHub connector reads and the test-only commit succeeded.
- P0 safety boundary remains unchanged: exact source/version and latest-version evidence binding; strict five evidence flags; all six allowed uses; independent source/hash and registry/date checks; central permission validation; test-firm feature and policy gates; matter exclusion; candidate rows remain unverified/not in force/not applicable as of. No production or `verified_corpus` relaxation.
- Progress percentages unchanged: #1903 86%, frontend 72%, security 80%, legal/compliance 43%, business readiness 28%, overall historical estimate 76.8% (0 pp). Focused CI pass and test-only correction do not establish full acceptance or legal/pilot readiness. Pilot NOT READY.


## 2026-12-30 scheduled continuation — live GitHub checkpoint

- Live repository read-back: default branch main remains `d94222bd7e2bb3de8d0d030ba47554926771b628`. PR #2068 is open and unmerged on `issue-1903-exact-version-retrieval-20261202`, exact head `ff18880154a09b9fe63285e1787471387f47d2de`; base is main at `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Compare reports **188 ahead / 12 behind**, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Do not rebase blindly or merge.
- Re-read `tools/source_match_evidence.py` at head: blob `85919986e6039f93bb4869ac6818121dff429761`. It selects the newest packet across the exact version before validating identity; requires requested and registry source IDs to match; matches registry publication/effective dates and original hash; enforces effective date >= publication date; validates distinct registered independent-copy identity and SHA-256; requires strict integer-1 values for all five evidence flags; and requires exactly the six allowed-use rows. URL validation rejects non-HTTPS, userinfo, malformed ports and credential-bearing query keys. Synthetic candidate retrieval test blob is `83d5a9ada0bd30da26e361d6afdc8dcab3672c43`. The test fixture uses in-memory SQLite and synthetic sources only.
- Exact latest PR-head Actions run discovered: Tests run `52485395106`, head `ff18880154a09b9fe63285e1787471387f47d2de`, completed 2026-12-29 08:51:58Z, conclusion **failure**. Job `162369975750` passed steps 1–15, including workspace navigation and visual regression contract, but step 16 `Test device/browser acceptance evidence gate` failed; subsequent steps were skipped. The connector exposed step status but not the step's detailed log output. Do not infer the precise missing evidence or modify the gate without that diagnostic. Earlier focused 118/118 evidence belongs to code head `43cc3ab6bbe1cd2955404ee564c9f2b0b0532db5`, not this latest head. No latest-head focused result was found in this run.
- Main branch is unchanged since the previous checkpoint. PR #2050 remains closed/merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; its current PR body says “Tests not run.” Historical CI remains historical; do not reopen without a concrete regression. Open dependency PRs #2130 (`pypdf 7.1.0 -> 7.4.2`), #2131 (`python-multipart 0.0.33 -> 0.0.37`), #2132 (FastAPI), and other open maintenance PRs remain separate; no dependency PR is treated as merged or fully accepted.
- Issue #1903 remains open. Current PR #2068 body retains the requirements for exact source/version binding, full evidence and rights gates, matter-linked exclusion, test-firm-only retrieval, candidate rows unverified/not-in-force/not-applicable-as-of, and no `verified_corpus` or production relaxation.
- No code change was made in this checkpoint because the only latest-head failure is the device/browser acceptance evidence gate and its detailed diagnostic was not available; guessing at or bypassing a release-evidence gate would be unsafe. No tests were executed locally. A local runtime/checkout remains blocked by DNS: prior `git ls-remote https://github.com/abdelmalek384/legal_copilot_latest.git HEAD` exited 128 (`Could not resolve host: github.com`). GitHub connector read access is available.
- Percentages unchanged: #1903 86%, frontend 72%, security 80%, legal/compliance 43%, business readiness 28%, overall historical estimate 76.8% (0 pp). The latest full Tests workflow is red; no acceptance or readiness increase. Pilot NOT READY. No production access, `verified_corpus` relaxation, lawyer-verification promotion or Law 14/2025 activation.


---

## Live engineering checkpoint — 2026-12-31 (automation run)

Repository state was re-read from GitHub. `main` is `d94222bd7e2bb3de8d0d030ba47554926771b628`; PR #2068 head before this checkpoint was `9e4da51e2bd6cf7de3b8e55cbf86b700ce9ee713`; compare against main: 192 ahead / 12 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. PR #2068 remains open and unmerged.

P0 files read at that head: `tools/source_match_evidence.py` blob `85919986e6039f93bb4869ac6818121dff429761`; `tests/test_source_matched_candidate_retrieval.py` blob `83d5a9ada0bd30da26e361d6afdc8dcab3672c43`. Adapter remains fail-closed for exact version/source, latest revision, all five affirmative flags, six approved uses, date/hash/independent-source matching, and credential-free HTTPS evidence. Firm-test feature/policy gates and matter isolation remain. No production or `verified_corpus` change.

Exact-head Actions for `9e4da51...`:
- Focused source-trust job `163143535470`, run `52714178706`: success; all four focused test steps succeeded (individual counts not retrieved).
- Non-database safety job `163143535913`, run `52714178746`: success.
- CodeQL/Bandit jobs `163143541828` / `163143541523`, run `52714178718`: success.
- Aggregate test job `163143535909`, run `52714178706`: failure at device/browser acceptance evidence gate. Detailed log: `test_json_loader_rejects_excessive_nesting` and JSONL loader nesting/duplicate-key cases used literal backslash-n sequences, so JSONL parsing saw one malformed line and emitted “invalid JSON: Extra data” rather than the intended nesting/duplicate-key diagnostic.
- Browser job `163143543208`, run `52714178804`: 21 tests, 5 failures, 10 errors; six visible buttons lack accessible names among findings.
- Dependency audit job `163143541862`, run `52714178847`: exit 1; Python 3.12.16; `pip-audit --require-hashes --strict --progress-spinner off -r requirements-py312.lock`; `pypdf==7.1.0`, `CVE-2026-150312`, fixed version 7.2.0.

Narrow test-fixture correction committed after inspecting the failing log: `220915c8bfbd11e2b1dd50bf25001edc9d7dd5fc`, file `tests/test_device_browser_acceptance.py` blob `059dfb96db7df958f31a2f67830f3d85748b13d5`. It changes three JSONL fixture delimiters from literal backslash+n to actual newline escapes. This is test-only; no acceptance gate was relaxed. **No test has yet run on this new commit.**

PR #2050 was rechecked: merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; historical Tests, Non-database and Browser workflows failed; CodeQL and dependency audit passed. Its body says tests were not run during authoring.

Local checkout remains unavailable in this environment; no local test command or exit status can be claimed. The next evidence must be exact-head CI for `220915c...`. Overall/P0 percentages unchanged (P0 86%, overall 76.8%); pilot NOT READY. No production, verified_corpus, lawyer-verification or Law 14/2025 relaxation.

## Engineering checkpoint — 2027-01-01

PR #2068 remains open, draft and unmerged. Latest application/test branch head before this documentation update: `5f12190b7630002b0d673d1980a5cc725ec916c8`. Main: `d94222bd7e2bb3de8d0d030ba47554926771b628`; merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`; 199 commits ahead / 12 behind at the pre-documentation comparison.

Fixed the exact CI causes found in run `52931086940`: added a 100-level JSON nesting guard before recursive parsing (`740b52a4ed9bfff292897adfde82db498b50c66c`) and corrected the invalid-UTF8 fixture to contain byte `0xff` (`5f12190b7630002b0d673d1980a5cc725ec916c8`). Both are unverified pending exact-head Actions. Prior-head device acceptance test command ran 25 tests and failed 3; no pass is claimed.

Dependency audit `52931086985` failed on pypdf 7.1.0 / CVE-2026-150312. Browser acceptance `52931086962` failed; artifact 18316111669. Non-database `52931086942` and CodeQL `52931086930` passed on prior head. P0 #1903 controls remain unchanged. No production or `verified_corpus` relaxation. Pilot NOT READY; progress estimates unchanged.


## Live engineering checkpoint — 2027-01-02

- Re-read live issue #1903, PR #2068, PR #2050, current open-PR listing, adapter, candidate retrieval tests, answer-tier helper, and workflow definitions through GitHub. PR #2068 is still draft/open/unmerged; its head before this checkpoint was `4913c16fabc916ce14df41e681573aedad478c8b`, base/merge-base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. Current main adapter blob is `6103ea7c11bbac6ebf3a02c8437c56cd91a8028b`; PR adapter blob is `85919986e6039f93bb4869ac6818121dff429761`. PR adapter has the version-wide latest-revision query and explicit all-five-flags / exact-six-use checks; no source-trust policy was relaxed.
- Latest exact-head Actions evidence for PR head `4913c16fabc916ce14df41e681573aedad478c8b`: focused job `164477026895` in run `53114960146` passed 48 document-intelligence + 35 research-inspector + 13 firm-test answer-tier + 22 candidate-retrieval tests = **118/118**, each command exited 0, GitHub-hosted Ubuntu/Python 3.12.16, with `COPILOT_ENV=development` and synthetic counsel allowlist ID 42. Non-database job `164477026951` in run `53114960151` passed. CodeQL jobs `164477086982`, `164477087260`, `164477087263` in run `53114960153` passed.
- Aggregate Tests job `164477027144` in run `53114960146` failed. The actionable contract-test defect was stale assertions in `tests/test_container_deployment_contract.py`: it expected direct `pip-compile` / `pip-audit` CLI strings, while `scripts/local_release_check.sh` intentionally invokes `python -m piptools compile` and `python -m pip_audit --require-hashes`, and checks pinned pip-tools/pip-audit versions. Corrected only those test expectations in commit `ca240dfdd1d9d1f16ffe4bdb2eeb0af8ce9bafae` (test blob `b46680074fa1e5f5b313e71952f6eb4074d79e8a`). **Correction not yet executed**; no workflow run was returned for this commit at inspection.
- Dependency audit job `164477037253`, run `53114960107`, failed: `pypdf==7.1.0`, `CVE-2026-150312`, fixed version 7.2.0; exit 1. Browser job `164477042713`, run `53114960194`, failed: 21 tests, 5 failures, 10 errors, including operator-only metrics navigation locator, research history filter focus, and six unnamed visible controls. Browser failure artifact ID `18392016209`. These remain open.
- PR #2050 is merged at `791c72b97b00e0bbe42a703b9dc2f4d26eaa4f96`; its description says tests were not run during authoring. Historical CI remains historical, not author-run evidence.
- Local checkout/runtime remains unavailable in this run; no local test commands were executed. All test evidence above is hosted Actions only. Current PR head after the contract-test correction is `ca240dfdd1d9d1f16ffe4bdb2eeb0af8ce9bafae`; exact-head results pending. No production access, `verified_corpus` change, lawyer verification, or Law 14/2025 activation. Pilot NOT READY.
