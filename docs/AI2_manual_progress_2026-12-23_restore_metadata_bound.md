# AI-2 manual progress — 2026-12-23: bound restore metadata validation

## Change
- Restore-side original-file inventory validation now reads at most the configured per-tenant metadata ceiling plus one row using SQLite fetchmany.
- The validator also enforces an aggregate metadata-row ceiling across tenant snapshots.
- Per-tenant or aggregate overflow raises DatabaseBundleError before file hashing or object inventory comparison can continue.
- The existing archive entry ceiling and object SHA-256/size checks remain unchanged.

## Regression coverage
- Exact aggregate limit accepted with synthetic purge tombstones.
- Per-tenant limit-plus-one rejected.
- Aggregate overflow across two synthetic tenants rejected.

## Verification status
- Source and tests were read back from the dedicated branch after writes.
- Repository Python tests were not run: the available GitHub connector exposes repository file operations but no mounted checkout/runtime.
- GitHub Actions were not used because of the billing restriction.
- No browser, AWS/S3, production, or witnessed backup/restore test was performed.

## Scope
This is a restore-path resource-bound correction. It does not change the archive format, tenant routing architecture, or AI-1 retrieval.

## Review
Branch: ai2/bound-restore-metadata-validation-20261223
Base: ai2/bound-backup-original-metadata-20261222
