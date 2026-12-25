# AI-2 manual progress — local backup inventory bounds (2026-12-25)

## Change
Bounded `database_backup._scan_original_object_root`:
- Maximum 1,000 firm namespace directories.
- Maximum 1,000,000 object entries.
- Counts are checked during directory iteration; limit-plus-one raises `DatabaseBundleError` immediately.
- No partial inventory is returned.
- Existing descriptor-relative, no-follow, inode-identity, regular-file, and single-link checks remain in place.

## Synthetic regressions authored
- Exactly-at-object-limit inventory accepted.
- Object limit plus one rejected.
- Namespace limit plus one rejected.

## Validation
- GitHub read-back is required after writes.
- Python repository tests and isolated syscall harness were not run; no mounted checkout or supported Python runtime is exposed by the GitHub connector.
- GitHub Actions were not used.
- Browser/mobile, provider, production, and witnessed backup/restore acceptance were not performed.

## Status
Implementation and regression authoring are complete; runtime and operational acceptance remain unverified. Pilot remains NOT READY.
