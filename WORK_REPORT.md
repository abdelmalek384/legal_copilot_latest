
## Phase 6 UI Test Assertion Updates
- `tests/test_research_clients_startup.py`:
  - `test_clients_page_mounts_even_when_client_api_fails`: updated slice start from `"async function clients()"` to `"async function clients("` to match `async function clients(initialQuery='')` in `static/index.html`.
  - `test_conflict_search_uses_backend_matches_contract`: updated slice start from `"async function clients()"` to `"async function clients("`.
- `tests/test_frontend_ux_contract.py`:
  - Module-level `HTML` now includes `static/design-tokens.css` (`HTML = index.html + "\n" + design-tokens.css`) so CSS contract assertions resolve against the consolidated stylesheet while preserving all security assertions (`innerHTML`, `safeHttpsUrl`, CSP, escaping).
- `static/design-tokens.css`:
  - Scoped `min-height: 44px` tap targets to `button`, `a`, `input:not([type="checkbox"]):not([type="radio"])`, and `select` inside `@media (max-width: 800px)`, reverting broad desktop/textarea 44px overrides.
