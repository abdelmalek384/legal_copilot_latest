
## Phase 6 UI Test Assertion Updates
- `tests/test_research_clients_startup.py`:
  - `test_clients_page_mounts_even_when_client_api_fails`: updated slice start from `"async function clients()"` to `"async function clients("` to match `async function clients(initialQuery='')` in `static/index.html`.
  - `test_conflict_search_uses_backend_matches_contract`: updated slice start from `"async function clients()"` to `"async function clients("`.
- `tests/test_frontend_ux_contract.py`:
  - Module-level `HTML` now includes `static/design-tokens.css` (`HTML = index.html + "\n" + design-tokens.css`) so CSS contract assertions resolve against the consolidated stylesheet while preserving all security assertions (`innerHTML`, `safeHttpsUrl`, CSP, escaping).
- `static/design-tokens.css`:
  - Scoped `min-height: 44px` tap targets to `button`, `a`, `input:not([type="checkbox"]):not([type="radio"])`, and `select` inside `@media (max-width: 800px)`, reverting broad desktop/textarea 44px overrides.
  - Set form-field borders (`input`, `select`, `textarea`) to `#7E8FA8` (3.29:1 vs `#FFFFFF`) and `:focus-visible` ring to `2px solid #14284B` with `2px` offset (14.64:1 vs `#FFFFFF`), keeping the frozen navy/baby-blue/porcelain palette.
- UI follow-up on `ui-work`: preserve the sidebar's internal scroll position across shell re-renders, initialize Settings with only the Profile panel visible, and hide the actual `.nav-scroll-hint` element on mobile; browser verification unavailable and no tests run.

## 2026-12-24 macOS 2.0.4 validation
- Exact application head `4913ea5ba` remains clean in `/private/tmp/legal-ui-r11`.
- Package `/private/tmp/lc-release-204/LegalCopilot-Standalone-Test-2.0.4-arm64.pkg`: SHA-256 `0b2c43fc869afb80525157896b7d74982e6601d6126d0fd436eb0fe6ce0dbda6`; unsigned/ad hoc only.
- Extracted app ad hoc signature, LaunchAgent plist and 2.0.4 frozen live-test passed. Live-test: `standalone passed`, frozen, Python `3.12.16`.
- Exact-head focused results: 32 native/Phase 2 tests passed; 240 frontend/access-contract tests passed.
- No confirmed defect warranted a code change. No approved Option 3 gold-L artwork was found locally.
- Native `/Applications` install, Dock/login, startup and shutdown were not run because `sudo -A` has no configured askpass program; no macOS policy bypass was attempted.
