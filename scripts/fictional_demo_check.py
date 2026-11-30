#!/usr/bin/env python3
"""Quick integrity check for fictional pilot fixture files; no app/database calls."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
EXPECTED = ("fictional_employment_notice.md", "fictional_contract_excerpt.md")

for name in EXPECTED:
    path = FIXTURES / name
    if not path.is_file():
        raise SystemExit(f"MISSING fixture: {path}")
    text = path.read_text(encoding="utf-8")
    lowered = text.lower()
    if len(text.strip()) < 100 or "fictional" not in lowered or "not legal advice" not in lowered or "no legal force" not in lowered:
        raise SystemExit(f"Fixture must be long enough and carry an explicit fictional/not-legal-advice/no-legal-force disclaimer: {name}")
    print(f"OK: {name} ({len(text)} characters)")
print("Fictional fixture integrity check complete.")
