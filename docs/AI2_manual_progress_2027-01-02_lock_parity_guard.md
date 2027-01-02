# AI-2 progress — Python 3.12 dependency lock parity guard (2027-01-02)

## Scope
Added a standard-library regression test to detect divergence between exact direct pins in `requirements.txt` and generated pins in `requirements-py312.lock`. This is build reproducibility protection for the existing dependency workflow; it does not upgrade dependencies or change application behavior.

## Implementation
- Added `tests/test_python312_lock_parity.py`.
- Exact `==` requirements are compared against normalized package names and versions in the generated lock.
- Ranged requirements (for example `boto3>=...`) are intentionally excluded because the lock resolves them to a concrete version.
- The failure message directs maintainers to regenerate the lock using the documented Python 3.12 pip-tools command; hashes must not be hand-edited.

## Evidence and blockers
- Current mainline `requirements.txt` and `requirements-py312.lock` both pin `python-multipart==0.0.33`.
- The separate dependency-update branch changes the direct pin to 0.0.37 while its lock still pins 0.0.33. The guard is intended to fail on that branch until regeneration.
- A focused Python regex sanity check was run against pip-compile-style lock lines with trailing continuation backslashes; both direct and lock parsers extracted the expected version. This was not execution of the repository unittest.
- Exact repository test execution was not performed: this run did not establish a checkout/runtime for the repository test module. Python 3.12 and pip-tools were unavailable, so lock regeneration was not attempted.
- GitHub Actions were not used because of the billing restriction.

## Acceptance still required
1. Run `python -m unittest tests.test_python312_lock_parity -v` on a clean exact-head checkout.
2. Regenerate the lock on Python 3.12 with the prescribed pip-tools command when dependency upgrade is adopted.
3. Re-run the guard and the multipart regression module on the exact dependency-upgrade head.
4. Install from the regenerated lock in a clean Python 3.12 environment and run the existing document-upload/PDF regression suite.

No production data, secrets, client documents, or external storage were used.
