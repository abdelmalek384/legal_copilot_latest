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
    if "fictional" not in text.lower() or len(text.strip()) < 100:
        raise SystemExit(f"Fixture failed fictional-content sanity check: {name}")
    print(f"OK: {name} ({len(text)} characters)")
print("Fictional fixture integrity check complete.")
