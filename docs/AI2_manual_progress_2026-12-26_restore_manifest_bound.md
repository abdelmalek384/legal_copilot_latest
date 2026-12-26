# AI-2 manual progress — restore manifest size bound (2026-12-26)

## Change
- Added a 4 MiB maximum for the ZIP member named `manifest.json`.
- `_safe_archive_members` rejects an oversized manifest (and a directory entry named `manifest.json`) during archive preflight, before `extractall`, file hashing, or JSON decoding.
- Existing archive-wide entry and expanded-size limits remain unchanged.
- This bounds the manifest's in-memory JSON parse and the tenant/file inventory collections derived from it.

## Synthetic regressions authored
- Exactly-at-limit manifest accepted by archive preflight.
- Limit-plus-one manifest rejected during preflight.

## Validation
- GitHub read-back is required after writes.
- Repository Python tests and an isolated harness were not run; no mounted checkout or supported Python runtime is available through the GitHub connector.
- GitHub Actions were not used.
- No AWS/S3, browser/mobile, production, or backup/restore acceptance was performed.

## Status
Source implementation and regression authoring are complete. Runtime and operational acceptance remain unverified. Pilot remains NOT READY.
