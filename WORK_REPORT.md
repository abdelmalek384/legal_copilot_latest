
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
