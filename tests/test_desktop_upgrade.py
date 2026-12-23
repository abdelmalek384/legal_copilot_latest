import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from desktop_setup import initialize, recover, runtime_for
from desktop_upgrade import upgrade_office, office_lock
from database_runtime import DatabaseRuntime
from database_backup import _readonly
from contextlib import closing


class DesktopUpgradeTests(unittest.TestCase):
    def test_upgrade_0034_preserves_verified_rollback_and_locks(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = base / "fixture"
            old = base / "old"
            shutil.copytree(Path(__file__).resolve().parents[1] / "migrations", old)
            (old / "firm/0037_access_policy.sql").unlink()
            (old / "firm/0036_matter_processing_consent.sql").unlink()
            (old / "firm/0035_library_originals.sql").unlink()
            phrase = "Synthetic-Recovery-2026!"
            with patch("desktop_setup.DatabaseRuntime",
                       side_effect=lambda *args: DatabaseRuntime(*args, migrations_root=old)):
                initialize(root, "Fixture", "Owner", "owner@example.test", "Synthetic-Owner-2026!", phrase)
            def version(folder):
                with closing(_readonly(next((folder/"tenants").glob("*.sqlite3")))) as db:
                    return db.execute("SELECT max(version) FROM schema_migrations").fetchone()[0]
            with office_lock(root):
                with self.assertRaises(BlockingIOError), office_lock(root):
                    self.fail("second writer acquired lease")
                with patch("desktop_setup.backup", side_effect=OSError), self.assertRaises(OSError):
                    upgrade_office(root, phrase)
                self.assertEqual(version(root), 34)
                bundle = upgrade_office(root, phrase)
                self.assertEqual(version(root), 37)
                self.assertIsNone(upgrade_office(root, phrase))
                recover(bundle, root/"recovery.lck", phrase, base/"rollback")
                self.assertEqual(version(base/"rollback"), 34)
