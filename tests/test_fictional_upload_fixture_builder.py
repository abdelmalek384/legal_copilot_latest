"""Regression coverage for the local fictional DOCX and PDF upload-fixture builder."""
import tempfile
import unittest
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from scripts.prepare_fictional_upload_fixtures import (
    FICTIONAL_BANNER,
    PDF_SAMPLE_NAME,
    PDF_SAMPLE_TEXT,
    SAMPLES,
    prepare_fixtures,
)


class FictionalUploadFixtureBuilderTests(unittest.TestCase):
    def test_builds_uploadable_docx_files_with_explicit_fictional_disclaimers(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "uploads"
            generated = prepare_fixtures(output)
            expected_names = [item[1] for item in SAMPLES] + [PDF_SAMPLE_NAME]
            self.assertEqual([path.name for path in generated], expected_names)
            for path in generated:
                if path.suffix.lower() != ".docx":
                    continue
                document = Document(path)
                body = "\n".join(paragraph.text for paragraph in document.paragraphs)
                header = "\n".join(paragraph.text for paragraph in document.sections[0].header.paragraphs)
                footer = "\n".join(paragraph.text for paragraph in document.sections[0].footer.paragraphs)
                self.assertIn(FICTIONAL_BANNER, body)
                self.assertIn(FICTIONAL_BANNER, header)
                self.assertIn("never cite as law", footer.lower())
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size, 1000)

    def test_generated_pdf_is_one_page_extractable_and_clearly_fictional(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "uploads"
            generated = prepare_fixtures(output)
            pdf_path = output / PDF_SAMPLE_NAME
            self.assertIn(pdf_path, generated)
            reader = PdfReader(str(pdf_path), strict=True)
            self.assertEqual(len(reader.pages), 1)
            extracted = reader.pages[0].extract_text() or ""
            for marker in PDF_SAMPLE_TEXT:
                self.assertIn(marker, extracted)
            self.assertGreater(pdf_path.stat().st_size, 300)

    def test_existing_pdf_fixture_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "uploads"
            output.mkdir()
            existing = output / PDF_SAMPLE_NAME
            existing.write_bytes(b"operator-owned PDF fixture")
            with self.assertRaises(FileExistsError):
                prepare_fixtures(output)
            self.assertEqual(existing.read_bytes(), b"operator-owned PDF fixture")
            self.assertEqual(list(output.iterdir()), [existing])

    def test_existing_fixture_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "uploads"
            output.mkdir()
            existing = output / SAMPLES[0][1]
            existing.write_bytes(b"operator file")
            with self.assertRaises(FileExistsError):
                prepare_fixtures(output)
            self.assertEqual(existing.read_bytes(), b"operator file")
            self.assertEqual(list(output.iterdir()), [existing])


if __name__ == "__main__":
    unittest.main()
