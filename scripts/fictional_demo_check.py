#!/usr/bin/env python3
"""Validate every fictional fixture required by the local pilot and upload builder."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
LEGACY_EXPECTED = ("fictional_employment_notice.md", "fictional_contract_excerpt.md")
UPLOAD_EXPECTED = {
    "fictional_contract.txt": (
        "NOT A REAL CONTRACT",
        "not legal advice",
        "not evidence of Egyptian law",
    ),
    "fictional_correspondence.txt": (
        "NOT A REAL EMAIL",
        "synthetic placeholders",
        "do not contact these addresses",
    ),
    "fictional_judgment.txt": (
        "NOT A COURT JUDGMENT OR LEGAL PRECEDENT",
        "does not quote or summarize any real judgment or statute",
        "must never be cited as law or legal authority",
    ),
}


def _read_fixture(path: Path, *, expected: tuple[str, ...]) -> str:
    """Read a required fixture without following a final-component symlink."""
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"MISSING or unsafe fixture: {path}")
    text = path.read_text(encoding="utf-8")
    lowered = text.casefold()
    if len(text.strip()) < 100 or any(marker.casefold() not in lowered for marker in expected):
        raise ValueError(f"Fixture is missing required fictional-data disclaimers: {path.name}")
    return text


def validate_fixtures(root: Path = ROOT) -> list[tuple[Path, int]]:
    """Validate launcher and upload-generator source fixtures without app/database access."""
    fixture_root = Path(root) / "tests" / "fixtures"
    demo_root = fixture_root / "demo_firm"
    if fixture_root.is_symlink() or demo_root.is_symlink():
        raise ValueError("Fictional fixture directories must not be symlinks.")
    checks: list[tuple[Path, tuple[str, ...]]] = [
        (fixture_root / name, ("fictional", "not legal advice", "no legal force"))
        for name in LEGACY_EXPECTED
    ]
    checks.extend(
        (demo_root / name, markers)
        for name, markers in UPLOAD_EXPECTED.items()
    )
    validated = []
    for path, markers in checks:
        text = _read_fixture(path, expected=markers)
        validated.append((path, len(text)))
    return validated


def main() -> int:
    try:
        for path, size in validate_fixtures():
            print(f"OK: {path.relative_to(ROOT)} ({size} characters)")
    except (OSError, UnicodeError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    print("All fictional pilot and upload-fixture sources passed the integrity guard.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
