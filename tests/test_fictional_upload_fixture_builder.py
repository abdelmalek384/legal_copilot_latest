"""Regression coverage for the local fictional DOCX upload-fixture builder."""
import tempfile
import unittest
from pathlib import Path

from docx import Document

from scripts.prepare_fictional_upload_fixtures import (
    FICTIONAL_BANNER,
    SAMPLES,
    prepare_fixtures,
)


class FictionalUploadFixtureBuilderTests(unittest.TestCase):
    def test_builds_uploadable_docx_files_with_explicit_fictional_disclaimers(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "uploads"
            generated = prepare_fixtures(output)
            self.assertEqual([path.name for path in generated], [item[1] for item in SAMPLES])
            for path in generated:
                document = Document(path)
                body = "\n".join(paragraph.text for paragraph in document.paragraphs)
                header = "\n".join(paragraph.text for paragraph in document.sections[0].header.paragraphs)
                footer = "\n".join(paragraph.text for paragraph in document.sections[0].footer.paragraphs)
                self.assertIn(FICTIONAL_BANNER, body)
                self.assertIn(FICTIONAL_BANNER, header)
                self.assertIn("never cite as law", footer.lower())
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size, 1000)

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
