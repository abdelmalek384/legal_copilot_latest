# AI-2 progress — 2026-12-10: local reconciliation directory-entry bound

- Added a 100,000-entry aggregate ceiling across local object-root and firm-object directory scans.
- The scanner raises an explicit incomplete-inventory error as soon as the next entry would exceed the ceiling; it never returns a partial report as clean.
- Added a synthetic regression with the limit patched to one and two unexpected directory entries.
- Source and regression were written from current main commit 4cbfab8472bd433e6491b98d6290829dd8a01e5f onto a dedicated branch. Exact repository runtime is unavailable; no repository test execution is claimed.
- No GitHub Actions, real client data, live storage, or destructive operations used.
- Remaining: S3 provider inventory is bounded separately by its adapter; exact-head tests, end-to-end tenant isolation, bilingual/browser acceptance, deployment, backup/restore, and independent review remain outstanding.
- Workstream estimates unchanged: backend 90.0%, frontend 95.0%, mobile/bilingual 83.0%, security 85.1%, documents 99.1%, deployment/recovery 47.1%, local testing 12.0%, overall 76.4%. Task implementation and regression authoring are complete; runtime acceptance is not.


## 2026-12-11 follow-up — aggregate-budget regression

- Added `test_directory_entry_limit_is_aggregate_across_root_and_firm_namespace`: with a synthetic firm namespace and one child entry and a patched limit of one, reconciliation must stop when the nested entry crosses the single invocation-wide budget.
- This closes a test-coverage gap in the initial root-only overflow regression; it does not change the scanner implementation or prove repository runtime acceptance.
- Exact Python 3.12 repository test remains NOT RUN because the supported checkout/runtime is unavailable. No GitHub Actions, AWS, browser, production or destructive operations.
- Workstream estimates unchanged: backend 90.0%, frontend 95.0%, mobile/bilingual 83.0%, security 85.1%, documents 99.1%, deployment/recovery 47.1%, local testing 12.0%, overall 76.4%. Task-level regression authoring is now 100%; repository execution and acceptance remain 0%.
