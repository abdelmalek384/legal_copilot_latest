# Legal for Today • macOS 2.0.11 inspection

26 December 2026 · Read-only review of the newest version in the local Legal for Today build directories. No installation, signing, migration, database writes, launch of the packaged binary or extraction of client records.

## Artifact identity

- `/private/tmp/legal-for-today-2.0.11/Legal-for-Today-2.0.11-arm64.pkg`
- 26,326,160 bytes (25.11 MiB), built locally on December 26. SHA-256 `6cb1d1d484850817ec896969c5926e975e0d23ec7cf0f50724264482a65dc337`.
- Component ID `app.legalcopilot.standalone.test`, version 2.0.11, install root /, root authorization. PackageInfo declares 607 entries and 56,147 KiB installed. The app launcher is arm64 Mach-O.
- The local installer receipt reports **2.0.10**. The expected /Applications/Legal for Today.app/Contents/Info.plist was absent. The receipt alone does not establish what is running. The extracted 2.0.11 static/index.html matches the committed page at `3ae09dfe48b36247604f9f5446758f052620a427` (SHA-256 `f8c2e5642cacba29b05b47596f4c1dea916f577975986090bd58e958d9fb1c8d`). It does not contain the subsequent working-tree UI changes. This comparison covers that file only.

## Payload and installation behavior

The package contains Bom, Payload, Scripts and PackageInfo. It installs /Applications/Legal for Today.app with Contents/MacOS/Launcher and Contents/Resources/server/LegalCopilot, an embedded Python 3.12.16 framework, dependencies, desktop wizard, branded web assets, fonts, schema migrations and Arabic lexicon. The second destination is /Library/LaunchAgents/app.legalcopilot.standalone.test.plist. That plist is disabled, sets RunAtLoad false and invokes /usr/bin/true.

The sole installer hook is Scripts/preinstall (600-second timeout). It rejects a running current or legacy app under /Applications. If a receipt exists, it compares three version components in order and rejects equal or newer versions. It exits on the first differing component, so a malformed trailing component might never be examined. No postinstall, database import, data deletion or outbound request appears in this script. The preinstall check was inspected statically.

**Distribution risk.** pkgutil reported no installer signature. Launcher and server have ad hoc signatures with no team identifier. The expanded app passed codesign --verify --deep --strict (exit 0), which does not establish publisher identity. Notarization and Gatekeeper acceptance were not established. Require owner-authorized Developer ID signing, notarization and clean-machine validation before external distribution.

**Agreement.** No product EULA or beta agreement was located in the package resources, script, wizard or web page. There is no Distribution/Resources license screen in this component archive. Under Contents/Resources/server/_internal, the pydantic, click, cryptography and opentelemetry_api dist-info/licenses folders contain dependency notices. Those do not supply product terms. The separate beta draft is not bundled or activated.

## Corpus and local storage

No SQLite database or preloaded corpus file was identified in the payload. The packaged docs/phase_2_document_inventory.json has 237 document entries, and docs/source_permission_register.json has 220 source entries. These are inventory and permission metadata. The lexicon and six legal_corpus migration files are not a populated legal research database.

The desktop code defaults to ~/LegalCopilotPreview and can open another chosen folder. This review inspected only the existing default folder. No remembered credentials or profile were decrypted. The actual selected folder for another launch remains unknown.

| Relative path | Observed |
|---|---|
| control_plane.sqlite3 | 311,296 bytes, standard SQLite header |
| tenants/tenant-1-<identifier>.sqlite3 | Standard SQLite header |
| legal_corpus.sqlite3 | 139,264 bytes, standard SQLite header, zero-byte WAL at inspection |
| objects/ | No regular files found |
| recovery.lck | Configured recovery vault path from desktop_setup.py. Contents not inspected |

Read-only aggregate counts were **zero for every inspected table** — legal_sources, legal_documents, legal_document_versions, chunks, legal_version_relations, legal_review_events, legal_import_staging, legal_source_match_evidence and legal_source_match_evidence_uses. This says nothing about other offices. No legal text was added or verified.

## Encryption gaps and proposed acceptance checks

1. The three live database files expose SQLite headers. The corpus was directly readable. The local runtime uses ordinary SQLite. There is no evidence of whole-database encryption across the control, tenant or corpus stores. The code inserts document names, extracted bodies and normalized search text directly into library_documents. A header alone cannot rule out protection of individual fields. No private rows were read.
2. In app.py, upload_library_original sends parsed bytes to the local store. In original_file_storage.py, LocalPrivateObjectStore.stage writes those bytes directly using mode 0600. File permissions and hashes provide access and integrity controls. There is no application encryption in this write path. This is a source finding, as the default objects directory was empty. Text-only import still stores extracted text.
3. desktop_setup.py protects recovery keys and backup content separately. desktop_profile.py uses a macOS Keychain wrapping key for the optional remembered profile at ~/.legal-for-today-v1. Those features do not encrypt live SQLite files or originals. FileVault, other OS controls, swap and third-party exports were not assessed.
4. Keep evaluation fictional. Before real client use, obtain a separately approved design for encrypted databases, WAL/journals, temporary files, search indexes, staged and finalized originals, previews and exports. Define key custody, tenant boundaries, rotation, recovery and tested rollback. Verify with synthetic markers, wrong-key denial and backup/restore tests in a disposable office. No storage or key changes were made.

## Inspection commands

Run from the Phase 2 worktree. The expansion is a separate temporary copy. No package script was executed.

```sh
ls -lt /private/tmp/legal-for-today-*/*.pkg
P=/private/tmp/legal-for-today-2.0.11/Legal-for-Today-2.0.11-arm64.pkg
shasum -a 256 "$P"
pkgutil --check-signature "$P"
xar -tf "$P"
pkgutil --payload-files "$P"
A=$(mktemp -d /private/tmp/lft-audit.XXXXXX)
pkgutil --expand-full "$P" "$A/unpacked"
B="$A/unpacked/Payload/Applications/Legal for Today.app"
cat "$A/unpacked/PackageInfo" "$A/unpacked/Scripts/preinstall"
cat "$A/unpacked/Payload/Library/LaunchAgents/app.legalcopilot.standalone.test.plist"
file "$B/Contents/MacOS/Launcher"
codesign -dv "$B"
codesign -dv "$B/Contents/Resources/server/LegalCopilot"
codesign --verify --deep --strict "$B"
pkgutil --pkg-info app.legalcopilot.standalone.test
git show HEAD:static/index.html | shasum -a 256
shasum -a 256 "$B/Contents/Resources/server/_internal/static/index.html"
```

Python 3.12 read the first 16 bytes of the database files, counted files in objects and queried the corpus using sqlite3 with mode=ro&immutable=1. The WAL was empty. Do not use immutable mode as a current snapshot of an actively changing database.

## Follow-up • installed copy and Gatekeeper

The receipt file list resolves the earlier path discrepancy. The installed app is **/Applications/Legal Copilot Standalone Test.app**, version **2.0.10**. The 2.0.11 archive instead targets /Applications/Legal for Today.app. Check the legacy bundle path and same-identifier upgrade on a disposable machine before rollout. No upgrade was attempted here.

- `pkgutil --files app.legalcopilot.standalone.test | grep -m1 'Contents/MacOS/Launcher'` returned the legacy bundle path.
- `plutil -extract CFBundleShortVersionString raw '/Applications/Legal Copilot Standalone Test.app/Contents/Info.plist'` returned 2.0.10.
- `spctl --assess --type install --verbose=4 "$P"` initially encountered a sandbox code-signing error. On the host it exited 3, rejected, with “no usable signature”. Do not distribute this package as a trusted installer. No security setting was changed.

## December 26 owner preview (historical)

The review runs the uncommitted Phase 2 worktree on `feature/phase2-users-ui` at 3ae09dfe48b36247604f9f5446758f052620a427. The launcher checked the loaded app module path, presence of the new desktop account handler, the case navigation marker in the served HTML, and byte equality of the served stylesheet. SHA-256 values at launch follow.

| File | SHA-256 |
| --- | --- |
| app.py | c1323a3beee368b438bff08c340b562bd8a0cebdbb500de2db5b8e34d638e1b1 |
| static/index.html | a43d137d65a18dbaa2000e328c9d136df29c31b111c7038e9e67ceab16271b1f |
| static/design-tokens.css | 051818e24a3c99a57fc5984c022c5f2794b35a4e15a73d2e85d5c9dd8a49d7f4 |

The preview uses fictional records and has no installer approval. The actual installed app and the archive were left unchanged.


## December 27 release check

The local 2.0.11 SHA-256 still matches the inspected package. No newer installer was found in the local build and release directories. The December 27 UI corrections are source changes only. The earlier preview hashes do not describe these changes. The signing, storage protection and product agreement gaps remain open. See [Arabic beta draft v0.1](BETA_AGREEMENT_AR_v0.1.md) for owner and qualified Egyptian lawyer review. This draft is unapproved and is not included in the installer.
