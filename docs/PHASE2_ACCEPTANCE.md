# Standalone acceptance and Antigravity handoff

Backend 7e35af44f013fd67afbdcb39c2baa02b5648504d. Use [the companion API guide](ANTIGRAVITY_PHASE2.md) and phase2-openapi.json together. Only use fictional data in this test edition. Keep production gates, OS security policies and managed HTTPS deployment unchanged.

## Graphical workflow

On an isolated approved test Mac, use Installer with LegalCopilot-Standalone-Test-2.0.3-arm64.pkg. Stop if platform policy blocks installation. Open Legal Copilot Standalone Test in Applications. The login agent requests launch in each graphical login session. The unlock form opens in the default browser. No customer Python, terminal or environment setup is required. The app serves a random loopback port. Never forward it. Use a private OS account and encrypted disk. Local SQLite and originals require filesystem protection even with an encrypted backup.

1. Choose new office. Use a new local folder (default LegalCopilotPreview under the user's home), Fictional Delta, Test Owner and owner@example.test. Choose a unique login password and a different strong recovery phrase, confirming the latter. Save the phrase separately from an offline copy of recovery.lck. The office creates independent backup, MFA and provider keys. Sign in and complete the first-run checklist.
2. Quit the app via its Dock menu or Command-Q before copying or upgrading. Closing the browser alone leaves the server running. Reopen and select backup with the office folder and phrase. Record the displayed bundle path in the sibling Backup-* directory. Store a protected copy separately.
3. Relaunch and restore with that bundle, the matching recovery.lck, phrase and an unused local destination. Sign in and compare membership, hearing history and original bytes. Wrong phrase, altered bundle, existing target or another writer must fail safely. Never overwrite the original. Password reset cannot recover a lost vault or phrase.
4. Before upgrading retain the previous installer and a tested backup. Exit all instances. Use a newer approved installer. Open the office once and check pending migrations produce a verified BeforeUpgrade-* sibling snapshot before application. After a failure stop writers, preserve both directories and restore into a fresh folder under a compatible build on an isolated host. Never edit the migration ledger or downgrade in place.

## Fictional integration checks

Use the same origin as the browser application. Integrators with the existing locked Python 3.12 environment can run `.venv-phase2/bin/python standalone.py` for a disposable office. Keep the temporary setup token private. Export from the handoff revision with `.venv-phase2/bin/python -m tools.phase2_contracts > phase2-openapi.json`.

- Create fictional client Delta and matter Blue. Add two litigation stages, a hearing and an adjournment. Reopen history and confirm the prior date and stage survive. Add a meeting and a task. Change sidebar and reminder preferences and reload. Export the authorized date range with a unique private-note marker and verify it is absent. Run reminder delivery twice against a capture transport and expect one delivery per due recipient.
- Upload a fabricated DOCX to confidential storage and a PDF to a general client. Record hashes. Test authorized movement, category history, stale versions, search, preview and byte equality after recovery. Repeat with a restricted employee and an unrelated firm using the automated fixtures. Unauthorized data must be absent from listings and inaccessible by ID.
- In offline mode ask ما هو رقم الطلب التجريبي؟ with no evidence and expect abstention. With a reviewed fictional matter chunk, submit a draft, reject it, then explicitly approve a corrected answer supported by that chunk. Repeat the question with Arabic spelling variations. Verify the source and approval, withdraw access and confirm reuse stops. Never treat a draft as verified. Use mocked provider tests for admin-only credential changes, consent and redaction. Never send test material to an external model.
- Sign out, try the prior session, switch firms in the multi-firm fixtures and invalidate pending UI state. Test MFA and account recovery separately from restoring office files.

## Windows owner acceptance

Use a disposable Windows 11 x64 VM or separate test machine with a fixed local NTFS volume. Do not use a network drive, OneDrive, a junction or a real office. Keep the test directory private to your account. Production signing and native acceptance remain release gates.

### Build and security checks for the owner

From the feature branch repository root in PowerShell, use Git, Python 3.12 x64 and Inno Setup 6 with ISCC on PATH. Start with no existing .venv-freeze or output files. Run each command separately. Stop on any error, unexpected skip, dependency mismatch or policy warning. The additional build tools are separate from the locked application packages. Verify them against the approved package source before use.

```powershell
git branch --show-current
git merge-base --is-ancestor 7e35af44f013fd67afbdcb39c2baa02b5648504d HEAD
git diff --exit-code 7e35af44f013fd67afbdcb39c2baa02b5648504d HEAD -- "*.py" "packaging" "migrations" "static" ":(exclude)tests"
py -3.12 -m venv .venv-freeze
$py = ".\.venv-freeze\Scripts\python.exe"
& $py -m pip install --require-hashes --no-deps -r requirements-py312.lock
& $py -m pip install PyInstaller==6.16.0 tzdata==2025.2 colorama==0.4.6
& $py -m pip check
& $py -m unittest -v tests.test_windows_objects tests.test_windows_publication tests.test_desktop_setup tests.test_desktop_upgrade
& $py standalone.py --live-test
& $py -m tools.build_standalone 2.0.3 LegalCopilot-Standalone-Test-203.exe
& $py -m tools.build_standalone 2.0.4 LegalCopilot-Standalone-Test-204.exe
Get-FileHash -Algorithm SHA256 LegalCopilot-Standalone-Test-*.exe
```

Expect feature/litigation-workflow, successful ancestry, empty runtime diff, 11 passing tests without skips, a successful live test and two distinct installers. Version 2.0.4 is a local upgrade rehearsal using the same code. Confirm the exclusive rename leaves a competing directory intact. Inspect the NTFS tests for collision refusal, cross-firm denial, hard-link rejection, junction refusal, authenticated object copy and deletion. NTFS child opens are now handle-relative. These tests require actual Windows and cannot be accepted from layout tests alone.

### Installed customer workflow

Transfer both installers to a clean offline standard test account and compare SHA-256 values. Install 203 first. Exit all writers before installing 204. Try 203 again after the upgrade and require rejection. End the trial if the app has no clean way to exit or policy blocks installation. Never use forced termination as evidence of a clean stop.

1. Use a disposable standard account on NTFS without Python, disconnected from the network. Check installer identity and policy. Verify per-user installation, Start menu launch, optional startup shortcut both enabled and disabled, sign-out and re-login. Startup must prompt for unlock. Check no external listener or bundled shared key.
2. Run the graphical checks above. Confirm a second process cannot write the same office. Confirm a clean shutdown releases the lock before backup. Record any shutdown issue with the windowless launcher.
3. On disposable fixtures test restore to a fresh destination, an existing empty directory, a competing target created just before publication, a junction and a symlink. Only the fresh destination may succeed. Check no partial publication, overwrite or change outside the target. Repeat with tampered ciphertext and interrupted restore. Compare restored original hashes.
4. Try equal, older and newer versions, a running instance, failed backup and an interrupted upgrade. Verify the previous office remains recoverable and migration 0035 is applied once. Uninstall and check office data survives. Record OS build, architecture, installer hash and per-step result without passwords, prompts or file contents.

## Freeze evidence

The unsigned 2.0.3 arm64 test installer has SHA-256 aa1c91ed1c4a1da47bf4f643c320230661baab7110f47f350d073877eea9ffd9. Its extracted helper passed the bundled self-test. A separate Applications directory received the extracted 2.0.2 app, followed by a full 2.0.3 bundle replacement while stopped. The signed bundle integrity check passed for both ad hoc apps. A visible isolated Chrome profile exercised the Swift launcher and Arabic setup form. Creation, reopen after replacement, backup, fresh restore, authenticated session and 0034 to 0035 upgrade with snapshot passed. The harness directed browser launches to the test profile and stopped only the test server between runs. This did not exercise Installer receipts, Dock quit, automatic login or system installation. Installer reported only the live system volume as a target.

The 29 previously skipped backup checks and 15 original-store checks now run on macOS. After fixing five broken test fixtures or assertions all 44 passed. Remaining platform skips in this selection cover native exclusive restore, NTFS object lifecycle and junction refusal. Native Windows results must be recorded separately.

```sh
PYINSTALLER_CONFIG_DIR=/private/tmp/lc-build-cache PYTHONPATH=/private/tmp/lc-freezer-bade4a6d8 .venv-phase2/bin/python -m tools.build_standalone 2.0.3 /private/tmp/LegalCopilot-Standalone-Test-2.0.3-arm64.pkg
.venv-phase2/bin/python -m unittest -v tests.test_database_backup_bundle tests.test_original_file_reconciliation tests.test_firm_offboarding_preflight tests.test_windows_publication tests.test_original_file_storage tests.test_windows_objects tests.test_desktop_upgrade tests.test_desktop_setup
.venv-phase2/bin/python -m unittest tests.test_litigation_workflow tests.test_phase2_handoff tests.test_research_providers
```

## Earlier Mac evidence for 2.0.2

The test package SHA-256 is b804bd743f750d3cefc7891b1cef08d7e03c6c6758617379512bea47826e72f4. It is unsigned with ad hoc app integrity only. Distribution signing, notarization, real OS installation, login registration and installer upgrades remain unverified. Do not bypass Gatekeeper.

Build and extracted-runtime commands used on the Apple silicon host were

```sh
PYINSTALLER_CONFIG_DIR=/private/tmp/lc-build-cache PYTHONPATH=/private/tmp/lc-freezer-bade4a6d8 .venv-phase2/bin/python -m tools.build_standalone 2.0.2 /private/tmp/LegalCopilot-Standalone-Test-2.0.2-arm64.pkg
pkgutil --expand-full /private/tmp/LegalCopilot-Standalone-Test-2.0.2-arm64.pkg /private/tmp/lc-check-202
env -i PATH=/usr/bin:/bin HOME=/private/tmp/lc-build TMPDIR=/private/tmp '/private/tmp/lc-check-202/Payload/Applications/Legal Copilot Standalone Test.app/Contents/Resources/server/LegalCopilot' --live-test
codesign --verify --strict '/private/tmp/lc-check-202/Payload/Applications/Legal Copilot Standalone Test.app'
plutil -lint /private/tmp/lc-check-202/Payload/Library/LaunchAgents/*.plist
shasum -a 256 /private/tmp/LegalCopilot-Standalone-Test-2.0.2-arm64.pkg
```

The extracted helper passed with bundled Python 3.12.16. The live probe checks the loopback home page. In-process checks cover login, offline Arabic abstention, confidential DOCX upload and download, backup and restore. Six shell guard checks with simulated running-process and receipt results accepted fresh and older installations and rejected equal, newer, malformed and running cases.

Test commands in order below yielded 118 passed, 50 passed with 29 skips, 39 passed, 2 passed and 3 passed. The final command checks the expanded handoff. Suites overlap.

```sh
.venv-phase2/bin/python -m unittest tests.test_litigation_workflow tests.test_client_profiles tests.test_client_wide_document_search tests.test_reminder_service tests.test_reminder_outbox tests.test_reminder_preferences_routes tests.test_auth_cookie_expiry_middleware tests.test_identity_lifecycle tests.test_research_providers tests.test_phase2_handoff tests.test_desktop_setup tests.test_desktop_upgrade tests.test_route_auth_audit
.venv-phase2/bin/python -m unittest tests.test_database_backup_bundle tests.test_original_file_reconciliation tests.test_firm_offboarding_preflight
.venv-phase2/bin/python -m unittest tests.test_db_migrations tests.test_migration_history_ordering tests.test_tenant_fleet_migration
.venv-phase2/bin/python -m unittest tests.test_desktop_browser
.venv-phase2/bin/python -m unittest tests.test_phase2_handoff tests.test_litigation_workflow.LitigationWorkflowTests.test_handoff_live_responses
```
