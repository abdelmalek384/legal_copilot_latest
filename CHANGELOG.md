# Changelog — Legal Copilot

- PR #2079: Enforce consistent reminder outcome metadata: accepted SMTP and ambiguous outcomes require an SMTP attempt; failures require a sanitized error code; provider IDs are accepted-only; queued event IDs must be canonical positive SQLite row IDs.

- macOS test compatibility: skip only tests that exercise Linux-only no-follow directory-descriptor or renameat2 syscalls.

- Gazette importer: require an empty output directory and create candidate/report files exclusively without following symlinks or overwriting existing files.

- Legal answer guard: add an always-on, cited English/Arabic negated-obligation consistency check with same-clause context matching; the broader claim-support heuristic remains opt-in.

- Mobile UX follow-up: increase phone-width body text to 15px and constrain the login/password controls to the viewport with a 44px toggle target.

- Security follow-up: pin approved outbound LLM HTTPS requests to validated public IPs, defer DNS until explicit processing approval, and block payment submitter self-approval.

- PR #1495: Reject wildcard trusted proxies and isolate persistent rate-limit budgets by validated firm identity.

- PR #1496: Add zero-spend local release checks, focused security regressions, and witnessed encrypted recovery tooling.

- PR #1434: Add the human-attested deadline verification command and correct deployment backup instructions.

- PR #1431: Extract public PWA asset endpoints into a platform router.


- PR #1421: Add a concise production deployment guide and link it from README.

- PR #1419: Reject invalid client names with clear 422 validation across case, profile, and CSV writes.

- PR #1416: Isolate synthetic counsel allowlist configuration in retrieval and registry test fixtures.

- PR #1415: Maintain one-line changelog entries for the latest merged retrieval and evaluation updates.
- PR #1414: Expose explicit claim-support block outcomes in evaluation runs.
- PR #1413: Fix negation-aware Arabic query expansion and phrase boundaries.

- PR #1393: Add missing one-line changelog summaries for merged PRs.
- PR #1389: Execute the ingestion capture, article-audit, and corpus-comparison CLIs on the fictional fixture.
- PR #1388: Prevent demo-firm removal while original files remain.
- PR #1384: Normalize the changelog to one concise line per merged pull request.
- PR #1383: Document AI-quality measurement availability and explain why performance rates remain unavailable.
- PR #1382: Add one-line changelog entries for the merged root-cleanup and README PRs.
- PR #1379: Scope browser export rate-limit fixture resets to the synthetic client.
- PR #1378: Archive historical project and database trackers and add a concise current status.
- PR #1377: Improve skip-link focus, dialog keyboard behavior, and responsive accessibility coverage.
- PR #1376: Rewrite the README quick start for the three-database runtime and document known limits.
- PR #1375: Remove misplaced root artifacts and relocate the fictional legal fixture.
- PR #1371: Extend browser acceptance for draft deadline workflow and firm data export.
- PR #1370: Fix Gazette PDF article-heading segmentation.
- PR #1369: Update the boto3 dependency within the supported major-version range.
- PR #1367: Update python-multipart to the patched release.
- PR #1366: Pin the production container to the CI-tested Python 3.12 image.
- PR #1364: Exercise source-matched tier classification in the existing fictional ingestion fixture.
- PR #1313: Add Chromium owner-workflow acceptance for login, case, deadline, and invoice flows.
- PR #1311: Add measured phone-width accessibility checks and correct minimum touch targets.
- PR #1309: Complete the Arabic UI review inventory for firm data export; retain native-speaker review status.
- PR #1307: Add a source-linked Arabic UI string review inventory with completeness checks.
- PR #1302: Add audited, admin-only firm ZIP export with tenant isolation and safe CSV handling.
- PR #1297: Expose weekly aggregate pilot metrics and CSV export to platform administrators.
- PR #1292: Store weekly pilot usage as counts-only aggregates and harden validation errors.
- PR #1291: Add the firm-admin first-run wizard and browser acceptance coverage.
- PR #1289: Add firm profile setup, first-run checklist API, configuration health, and safe test reminders.
- PR #1285: Add a fictional Arabic demo firm with guarded creation and removal.
- PR #1283: Add privacy-preserving weekly pilot metrics, platform-admin dashboard, and CSV export.
- PR #1183: Require unreviewed legal evaluation questions to abstain when sources are unverified.
- PR #1182: Test the optional claim-support screen's fail-closed behavior in the answer path.
- PR #1180: Spot-check selected Labour Law 14/2025 text passages while retaining discovery-only status.
- PR #1178: Add Arabic claim-support regressions for finite-period contradictions and faithful paraphrases.
- PR #1177: Require abstention by default across the unreviewed multi-area question set.
- PR #1171: Spot-check selected Labour Law 14/2025 text passages while retaining discovery-only status.
- PR #1169: Register Gazette source leads with unknown permissions and enforce capture source-host matching.
- PR #1167: Document the distinction between official legal texts and protected compilations.
- PR #1166: Add public Gazette PDF locators for Labour Law 14/2025 without changing discovery-only status.
- PR #1165: Expand synthetic Egyptian-colloquial retrieval and abstention regressions.
- PR #1160: Add a provenance recorder for manual source capture and a law-ingestion runbook.
- PR #1158: Add an offline structural audit and quantity-bearing article checklist for candidate corpora.
- PR #1154: Add an opt-in fail-closed factual claim-support check for cited answers.
- PR #1151: Add fictional fixture-only tests for legal ingestion, article comparison, and effective-date extraction.
- PR #1150: Propose a separately gated source-matched/unreviewed trust tier without relaxing lawyer approval.
- PR #1148: Add a data-driven Arabic legal retrieval lexicon and synthetic top-three regressions.
