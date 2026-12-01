#!/usr/bin/env python3
"""Build upload-ready DOCX and PDF copies of the checked-in fictional demo text fixtures.

The generated files are local rehearsal material only. They are written under
runtime-data (ignored by Git) and existing outputs are never overwritten.
"""
from __future__ import annotations

import argparse
import sys
import textwrap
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
PDF_SAMPLE_NAME = "fictional_pdf_sample.pdf"
PDF_SAMPLE_TEXT = (
    "FICTIONAL TEST PDF - NO LEGAL FORCE - NOT LEGAL ADVICE",
    "DOCUMENT ID: DEMO-PDF-001",
    "Purpose: local upload and PDF text-extraction acceptance only.",
    "Fictional parties: Example Horizon LLC and Demo River Establishment.",
    "Matter: supply of forty sample office chairs.",
    "Fictional date: 2026-02-10.",
    "Invented demonstration amount: EGP 48,000.",
    "This file contains fabricated names, events, dates and amounts.",
    "It is not a contract, court record, legal advice, or evidence of Egyptian law.",
    "Never cite this file as law, legal authority, or a real case document.",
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


def _pdf_escape(value: str) -> str:
    """Escape an ASCII text string for a PDF literal string."""
    try:
        value.encode("ascii")
    except UnicodeEncodeError as exc:
        raise ValueError("The synthetic PDF writer accepts ASCII text only.") from exc
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _build_pdf(target: Path) -> None:
    """Write a deterministic one-page text PDF without adding a runtime dependency."""
    lines: list[str] = []
    for paragraph in PDF_SAMPLE_TEXT:
        lines.extend(textwrap.wrap(paragraph, width=88, break_long_words=False, break_on_hyphens=False) or [""])
    lines = lines[:45]

    commands = ["BT", "/F1 10 Tf", "50 740 Td", "14 TL"]
    for index, line in enumerate(lines):
        if index:
            commands.append("T*")
        commands.append(f"({_pdf_escape(line)}) Tj")
    commands.append("ET")
    stream = ("\n".join(commands) + "\n").encode("ascii")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>"
        ),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"endstream",
    ]

    payload = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(payload))
        payload.extend(f"{number} 0 obj\n".encode("ascii"))
        payload.extend(obj)
        payload.extend(b"\nendobj\n")

    xref_offset = len(payload)
    payload.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    payload.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        payload.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    payload.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode("ascii")
    )
    # Exclusive creation prevents overwriting a user-selected local fixture.
    created = False
    try:
        with target.open("xb") as handle:
            created = True
            handle.write(payload)
            handle.flush()
    except Exception:
        if created:
            target.unlink(missing_ok=True)
        raise


def prepare_fixtures(output_dir: Path = DEFAULT_OUTPUT_DIR) -> list[Path]:
    """Create three uploadable DOCX files and one text PDF; never overwrite outputs."""
    sources = [(filename, output_name, _load_source(filename)) for filename, output_name in SAMPLES]
    output_dir = Path(output_dir).expanduser()
    if output_dir.exists() and output_dir.is_symlink():
        raise ValueError("Output directory must not be a symlink.")
    output_dir.mkdir(parents=True, exist_ok=True)
    targets = [output_dir / output_name for _, output_name, _ in sources]
    pdf_target = output_dir / PDF_SAMPLE_NAME
    targets.append(pdf_target)
    if any(path.exists() or path.is_symlink() for path in targets):
        raise FileExistsError(
            "At least one generated fixture already exists; move it aside before preparing a fresh set."
        )
    created: list[Path] = []
    try:
        for (source_name, _output_name, text), target in zip(sources, targets):
            _build_docx(text, source_name, target)
            created.append(target)
        _build_pdf(pdf_target)
        created.append(pdf_target)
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
    print("Fictional DOCX and PDF upload fixtures are ready. Use them only with local fictional test data.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
