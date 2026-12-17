# AI Task Board — Legal for Today

Checkpoint: 2026-12-01. Estimates are implementation progress, not release readiness.

| Priority | Task | Status | Next acceptance |
|---|---|---|---|
| P0 | #1903 source-matched retrieval integration | **82% draft implementation**; focused CI passed 63 relevant tests at head `16dc4ef` (plus 48 document-intelligence tests) | Sync/review branch, browser acceptance, staging/legal review |
| P0 | #1902 source-status classifier | Merged (`aa4081bb36c2455858950274ff718627231c87b4`) | Integrated prerequisite; end-to-end review remains in #2051 |
| P0 | Tenant/storage security acceptance | Outstanding | Supported runtime, tenant regressions, recovery/staging evidence |
| P0 | Legal rights/authenticity/status/lawyer review | Outstanding; lawyer verification remains 0 | Explicit rights and independent lawyer review; no Law 14/2025 activation |
| P1 | Frontend UX/browser/accessibility | Failing UX contract; current browser run failed | Resolve frontend contract (227 tests: 31 failures, 12 errors) and browser acceptance |
| P1 | MFA/SMTP/staging acceptance | Outstanding | Real staging acceptance |
| P1 | Corpus coverage/provenance report | Outstanding | Reconcile coverage and provenance |

## Operating rules
- Source read-back/static review is not test execution.
- Record exact SHA, runtime, command, exit status and output.
- Do not loosen verified-corpus, rights, or tenant-isolation policy.
- No merges without authorization.

## 2026-12-01 checkpoint
- Main: `c2c9b495f63315b354aba6a126db019808051007`.
- PR #2051 is 22 commits behind main and 34 commits ahead; GitHub reports mergeable, but no synchronization or merge was performed.
- Focused CI at `16dc4ef86ffadd576d890fbb94f36eb56ff19802`: 111 tests passed (48 document intelligence, 35 research inspector, 13 answer tier, 15 retrieval). CodeQL (Python and JS/TS), Bandit and dependency audit passed.
- The new production and non-allowlisted-firm `ask()` regressions passed. Full UX contract still fails; current browser acceptance is pending.
- Whole-project estimate remains repository-recorded 76.8% (not revalidated); pilot NOT READY.


## 2026-12-01 branch-sync checkpoint
- GitHub API branch rebase/reset attempt was not completed; compare still reports 22 commits behind and 45 ahead. The original work is preserved. No merge.
- Current code-equivalent browser acceptance failed (21 tests, 2 failures, 6 errors); full UX contract failed (227 tests, 31 failures, 12 errors). Focused CI remains 111/111 passed.


- Added positive synthetic `ask()` trust-tier integration regression (16th retrieval test); exact latest-head execution pending. Progress remains 82% until verification.


## 2026-12-17 P0 adapter gate correction

Live code inspection found that the adapter-level guarantees recorded previously were overstated: `load_source_match_evidence()` validated flag types/ranges but did not require each evidence flag to equal 1, and it permitted a partial or empty approved-use list. Candidate retrieval had downstream checks, but direct adapter callers could still receive an incomplete packet.

Changes on the existing `issue-1903-source-matched-candidate-retrieval` branch:
- `4b4383cc201da0620007d31485ac1dac88f5154f`: require strict integer 1 for all five evidence flags and exact equality with the six-use permission set.
- `83fb26c68f1b15acf9468cc142ba5e9ef31bbc3b`: direct-adapter regression for a latest incomplete-use revision.
- `0bc0687a75ad911311534c8ff88feb1408108764`: direct-adapter synthetic regressions for each failed evidence flag.

Verification: no local test command could be run. GitHub Actions lookup for commit `0bc0687a75ad911311534c8ff88feb1408108764` returned no runs for push or pull_request at 2026-12-17 10:16 +0200. Do not count these regressions as executed. Previous 115/115 hosted result belongs to an earlier head and does not verify these changes.

Main is `a402efba880c7c0a031c5c992a4a8c9931ddf329`; PR comparison is 101 ahead / 5 behind, merge base `7b7a5b7bdfea1a85d9ded39da4053e8c91310431`. No unsafe synchronization or merge. PR #2068 remains draft/unmerged. PR #2069 remains draft/unmerged. PR #2050 remains merged. #1903 stays 86% (0 pp); overall historical 76.8% (0 pp). Pilot NOT READY. No production or `verified_corpus` relaxation.
