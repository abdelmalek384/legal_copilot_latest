#!/usr/bin/env python3
"""Build upload-ready DOCX copies of the checked-in fictional demo text fixtures.

The generated files are local rehearsal material only. They are written under
runtime-data (ignored by Git) and existing outputs are never overwritten.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from docx import Document

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "tests" / "fixtures" / "demo_firm"
DEFAULT_OUTPUT_DIR = ROOT / "runtime-data" / "fictional-upload-fixtures"
FICTIONAL_BANNER = "FICTIONAL TEST MATERIAL — NO LEGAL FORCE — NOT LEGAL ADVICE"
SAMPLES = (
    ("fictional_contract.txt", "fictional_contract.docx"),
    ("fictional_correspondence.txt", "fictional_correspondence.docx"),
    ("fictional_judgment.txt", "fictional_judgment.docx"),
)


def _load_source(filename: str) -> str:
    source = FIXTURE_DIR / filename
    if source.is_symlink() or not source.is_file():
        raise ValueError(f"Required fictional source fixture is missing or unsafe: {filename}")
    text = source.read_text(encoding="utf-8")
    first_line = text.splitlines()[0].strip() if text.splitlines() else ""
    if (
        len(text.strip()) < 100
        or not first_line.startswith("FICTIONAL TEST DOCUMENT")
        or "fictional" not in text.casefold()
    ):
        raise ValueError(f"Source fixture does not carry the expected fictional-data marker: {filename}")
    return text


def _build_docx(text: str, source_name: str, target: Path) -> None:
    document = Document()
    document.core_properties.title = f"Fictional upload fixture — {source_name}"
    document.core_properties.subject = "Fictional software testing only; not legal advice or authority"
    section = document.sections[0]
    header = section.header.paragraphs[0]
    header.add_run(FICTIONAL_BANNER).bold = True
    footer = section.footer.paragraphs[0]
    footer.add_run("Synthetic example only — never cite as law, legal advice, or a real record.")
    document.add_paragraph(FICTIONAL_BANNER, style="Title")
    for line in text.splitlines():
        document.add_paragraph(line)
    # Exclusive creation is deliberate: never replace a user-created local file.
    with target.open("x+b") as handle:
        try:
            document.save(handle)
            handle.flush()
        except Exception:
            handle.close()
            target.unlink(missing_ok=True)
            raise


def prepare_fixtures(output_dir: Path = DEFAULT_OUTPUT_DIR) -> list[Path]:
    """Create three uploadable DOCX files; refuse symlinks and existing outputs."""
    sources = [(filename, output_name, _load_source(filename)) for filename, output_name in SAMPLES]
    output_dir = Path(output_dir).expanduser()
    if output_dir.exists() and output_dir.is_symlink():
        raise ValueError("Output directory must not be a symlink.")
    output_dir.mkdir(parents=True, exist_ok=True)
    targets = [output_dir / output_name for _, output_name, _ in sources]
    if any(path.exists() or path.is_symlink() for path in targets):
        raise FileExistsError(
            "At least one generated fixture already exists; move it aside before preparing a fresh set."
        )
    created: list[Path] = []
    try:
        for (source_name, _output_name, text), target in zip(sources, targets):
            _build_docx(text, source_name, target)
            created.append(target)
    except Exception:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return targets


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Output directory (default: runtime-data/fictional-upload-fixtures); existing files are never overwritten.",
    )
    args = parser.parse_args(argv)
    try:
        for path in prepare_fixtures(args.output_dir):
            print(path)
    except (OSError, ValueError) as exc:
        print(f"Could not prepare fictional upload fixtures: {exc}", file=sys.stderr)
        return 2
    print("Fictional DOCX upload fixtures are ready. Use them only with local fictional test data.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
