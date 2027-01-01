# AI-2 progress — multipart upload parser regressions (2026-12-30)

## Scope
Added focused synthetic wire-format regressions for the existing Starlette multipart upload parser on the python-multipart 0.0.37 dependency-update branch. No upload endpoint, document extraction, tenant routing, or AI-1 retrieval behavior was changed.

## Changes
- Empty file part followed by a valid file remains represented as two distinct upload fields with exact contents.
- Bare LF embedded in a multipart part-header value is rejected as malformed input.
- A synthetic RFC 2046 preamble is ignored and legal transport padding after the opening boundary is accepted without changing file contents.

## Branch and dependency
- Base: `dependabot/pip/python-multipart-0.0.37`
- Working branch: `ai2/multipart-upload-regressions-20261230`
- Dependency target: `python-multipart==0.0.37`
- The mainline hash lock still pins `python-multipart==0.0.33`. Do not merge the dependency upgrade until the Python 3.12 hash lock is regenerated with the project's pinned pip-tools process and reviewed; do not hand-edit hashes.

## 2026-12-31 extension
Added one synthetic regression for RFC 2046 preamble skipping and transport padding after the opening delimiter. Exact uploaded bytes are asserted. This test is authored but not executed.

## Validation
- Source, tests, and documentation were read back from the updated PR branch.
- Runtime execution: not performed in this environment; no Python runtime/checkout was available.
- GitHub Actions: not used (billing restriction).
- Browser/upload acceptance: not performed.
- No real files, client records, credentials, or external storage were used.

## Remaining acceptance
1. Regenerate `requirements-py312.lock` from the updated requirements using the repository's pinned Python 3.12/pip-tools environment.
2. Execute this module and the existing upload/document extraction regressions on the exact PR head.
3. Exercise the actual authenticated upload route with synthetic multipart requests, including request-size and tenant-scope negative controls.
4. Complete bilingual browser and mobile acceptance separately.

## 2027-01-01 isolated runtime check
A temporary harness ran the three authored cases with the available Python 3.13.5 environment (`starlette==0.50.0`, `python-multipart==0.0.29`). Command: `python -m unittest discover -s <temporary-harness-directory> -p test_multipart_harness.py -v`. Result: 3 tests attempted, 2 failures and 1 error. The older parser rejected the preamble, did not preserve the empty header-only part as expected, and did not reject the bare LF header value. This environment does not match the PR dependency target (`python-multipart==0.0.37`) or pinned Python 3.12 lock, so the result is diagnostic only and is not an exact-head regression result. A first invocation using `python -m unittest -v <absolute-file-path>` was an invalid unittest invocation and failed module discovery; the corrected discovery invocation above produced the three parser results. No browser, authenticated-route, tenant-isolation, or production tests were run.
