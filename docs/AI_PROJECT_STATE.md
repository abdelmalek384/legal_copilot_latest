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
- Focused job passed at head `16dc4ef86ffadd576d890fbb94f36eb56ff19802`: 48 document-intelligence + 35 research-inspector + 13 answer-tier + 15 candidate-retrieval tests (111 total; Python 3.12.16). CodeQL Python and JavaScript/TypeScript analyses, Bandit, and dependency audit passed.
- Frontend UX contract failed at this head (227 tests, 31 failures, 12 errors). Browser acceptance rerun at code-equivalent head `16dc4ef` failed (21 tests, 2 failures, 6 errors).
- Added two ask-path regressions for production override and wrong-firm refusal; both passed in the 15-test retrieval module.
- PR branch is 22 commits behind main and 34 ahead; GitHub reports mergeable. No synchronization or merge has been performed.
- Local checkout/test execution is blocked by DNS/network resolution. GitHub Actions is the current execution evidence.

## Next action
Synchronize/review the branch against main using a safe executable environment and resolve frontend/browser acceptance. No release-readiness increase is assigned. Whole-project estimate remains repository-recorded at 76.8% (not revalidated); #1903 is **82% draft implementation**, not acceptance.


## Branch-sync attempt — 2026-12-01
- A manual branch reset/reapply attempt was not completed. GitHub API read-back still shows the PR branch diverged from current main (22 commits behind; 45 ahead). No code rebase or merge was completed; the original PR work remains preserved on the backup branch.


## Positive ask integration regression — pending
- Added a 16th retrieval module test at commit `f7a9fa4735df462102fca2f5ac30970094b101ca` to exercise a permission-cleared synthetic candidate through `ask()` and assert the explicit `source_matched` / not-lawyer-verified label.
- This test has not executed. CI run association is not visible for the latest commit; do not count it as accepted.


## 2026-12-17 P0 adapter gate correction

Live code inspection found that the adapter-level guarantees recorded previously were overstated: `load_source_match_evidence()` validated flag types/ranges but did not require each evidence flag to equal 1, and it permitted a partial or empty approved-use list. Candidate retrieval had downstream checks, but direct adapter callers could still receive an incomplete packet.

Changes on the existing `issue-1903-source-matched-candidate-retrieval` branch:
- `4b4383cc201da0620007d31485ac1dac88f5154f`: require strict integer 1 for all five evidence flags and exact equality with the six-use permission set.
- `83fb26c68f1b15acf9468cc142ba5e9ef31bbc3b`: direct-adapter regression for a latest incomplete-use revision.
- `0bc0687a75ad911311534c8ff88feb1408108764`: direct-adapter synthetic regressions for each failed evidence flag.

Verification: no local test command could be run. GitHub Actions lookup for commit `0bc0687a75ad911311534c8ff88feb1408108764` returned no runs for push or pull_request at 2026-12-17 10:16 +0200. Do not count these regressions as executed. Previous 115/115 hosted result belongs to an earlier head and does not verify these changes.

Main is `a402efba880c7c0a031c5c992a4a8c9931ddf329`; PR comparison is 101 ahead / 5 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No unsafe synchronization or merge. PR #2068 remains draft/unmerged. PR #2069 remains draft/unmerged. PR #2050 remains merged. #1903 stays 86% (0 pp); overall historical 76.8% (0 pp). Pilot NOT READY. No production or `verified_corpus` relaxation.
