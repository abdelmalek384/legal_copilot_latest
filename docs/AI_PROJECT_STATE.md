# AI Project State — Legal for Today

**Repository:** [legal_copilot_latest](https://github.com/abdelmalek384/legal_copilot_latest)  
**Checkpoint:** 2026-12-01. Main read-back: `c2c9b495f63315b354aba6a126db019808051007`.  
**Release status:** Pilot NOT READY.

## Current P0 — #1903
- PR #2051 drafts a dedicated `firm_test_source_matched` retrieval path. Exact version/source binding, rights-evidence checks, pending status, and answer trust-tier handoff are implemented on the branch.
- Source-matched chunks remain `verified=0`, `in_force=0`, lawyer-review pending, and false authenticity/status/amendment-history flags. `verified_corpus` remains unchanged.
- Retrieval is gated by explicit non-production environment, exact test-firm allowlist, and separate policy approval. No Law 14/2025 text is activated.
- PR #1902 (source-status classifier prerequisite) is merged at `aa4081bb36c2455858950274ff718627231c87b4`.

## PR #2051 evidence and blockers
- Focused CI passed on head `c7fa9e97101c298f15d03f01f9d7c340a1387eda`: 35 research-inspector + 13 answer-tier + 13 candidate-retrieval tests (61 total; Python 3.12.16). CodeQL and dependency audit passed.
- Full UX contract failed (227 tests, 31 failures, 12 errors); browser acceptance failed (21 tests, 2 failures, 6 errors). These are outstanding.
- Two additional `ask()` regressions were added in commit `2791057353d8de85341e251a60ac454fb1ab8b31` for production override and wrong-firm refusal; CI is pending.
- PR branch is 22 commits behind main and 34 ahead; GitHub reports mergeable. No synchronization or merge has been performed.
- Local checkout/test execution is blocked by DNS/network resolution. CI is the current execution evidence.

## Next action
Confirm CI for the latest ask-path tests, synchronize/review the branch against main using a safe executable environment, and resolve frontend/browser acceptance. No release-readiness increase is assigned. Whole-project estimate remains repository-recorded at 76.8% (not revalidated); #1903 remains 80% draft implementation only.
