"""Regression coverage for the local fictional fixture integrity guard."""
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.fictional_demo_check import validate_fixtures


class FictionalDemoCheckTests(unittest.TestCase):
    def _copy_fixtures(self, root: Path) -> None:
        source = Path(__file__).resolve().parent / "fixtures"
        shutil.copytree(source, root / "tests" / "fixtures")

    def test_validates_all_local_launcher_and_upload_builder_fixtures(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._copy_fixtures(root)
            results = validate_fixtures(root)
            self.assertEqual(len(results), 5)
            self.assertTrue(all(size >= 100 for _path, size in results))
            self.assertEqual(
                {path.name for path, _size in results},
                {
                    "fictional_employment_notice.md",
                    "fictional_contract_excerpt.md",
                    "fictional_contract.txt",
                    "fictional_correspondence.txt",
                    "fictional_judgment.txt",
                },
            )

    def test_missing_upload_source_fixture_fails_before_pilot_setup(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._copy_fixtures(root)
            missing = root / "tests" / "fixtures" / "demo_firm" / "fictional_judgment.txt"
            missing.unlink()
            with self.assertRaisesRegex(ValueError, "MISSING or unsafe fixture"):
                validate_fixtures(root)

    def test_symlinked_upload_fixture_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._copy_fixtures(root)
            fixture = root / "tests" / "fixtures" / "demo_firm" / "fictional_correspondence.txt"
            target = fixture.with_name("fictional_correspondence.real.txt")
            fixture.rename(target)
            try:
                fixture.symlink_to(target)
            except OSError as exc:
                target.rename(fixture)
                self.skipTest(f"file symlinks are unavailable: {exc}")
            with self.assertRaisesRegex(ValueError, "MISSING or unsafe fixture"):
                validate_fixtures(root)

    def test_symlinked_upload_fixture_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._copy_fixtures(root)
            fixture_dir = root / "tests" / "fixtures" / "demo_firm"
            target = fixture_dir.with_name("demo_firm_real")
            fixture_dir.rename(target)
            try:
                fixture_dir.symlink_to(target, target_is_directory=True)
            except OSError as exc:
                target.rename(fixture_dir)
                self.skipTest(f"directory symlinks are unavailable: {exc}")
            with self.assertRaisesRegex(ValueError, "must not be symlinks"):
                validate_fixtures(root)

    def test_upload_source_without_its_non_authority_disclaimer_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self._copy_fixtures(root)
            source = root / "tests" / "fixtures" / "demo_firm" / "fictional_judgment.txt"
            source.write_text(
                "FICTIONAL TEST DOCUMENT — NOT A COURT JUDGMENT OR LEGAL PRECEDENT\n"
                + "Invented simulated matter. " * 20,
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "required fictional-data disclaimers"):
                validate_fixtures(root)


if __name__ == "__main__":
    unittest.main()
