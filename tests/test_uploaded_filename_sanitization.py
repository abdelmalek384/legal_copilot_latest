"""Upload filename normalization rejects Unicode controls and bidi format markers."""
import unittest
import app

class UploadedFilenameSanitizationTests(unittest.TestCase):
    def test_removes_path_components(self):
        self.assertEqual(app._sanitize_uploaded_filename(r"C:\secret\matter.pdf"), "matter.pdf")

    def test_removes_bidi_format_controls(self):
        hostile = "report\u202eexe.pdf\u2066"
        self.assertEqual(app._sanitize_uploaded_filename(hostile), "reportexe.pdf")

    def test_removes_other_unicode_format_and_control_characters(self):
        hostile = "matter\u200b\x01\x7f.pdf"
        self.assertEqual(app._sanitize_uploaded_filename(hostile), "matter.pdf")

    def test_removes_unicode_line_and_paragraph_separators(self):
        hostile = "matter\u2028report\u2029.pdf"
        self.assertEqual(app._sanitize_uploaded_filename(hostile), "matterreport.pdf")

    def test_removes_windows_trailing_dots_and_spaces(self):
        self.assertEqual(app._sanitize_uploaded_filename("matter.pdf... "), "matter.pdf")
        self.assertEqual(app._sanitize_uploaded_filename("..."), "doc")

    def test_trims_and_caps_length(self):
        self.assertEqual(app._sanitize_uploaded_filename("  " + "x" * 250), "x" * 200)

    def test_long_upload_keeps_the_actual_document_extension(self):
        for ext in (".DOCX", ".pdf"):
            original = "ملف" * 80 + ext
            cleaned = app._sanitize_uploaded_filename("../" + original)
            self.assertEqual(cleaned, original[:200 - len(ext)] + ext)

    def test_empty_or_filtered_name_falls_back(self):
        self.assertEqual(app._sanitize_uploaded_filename("\u202e\u200b"), "doc")

if __name__ == "__main__":
    unittest.main()
