import tempfile
import unittest
from pathlib import Path
from cryptography.fernet import InvalidToken
from desktop_setup import initialize, unlock, backup, recover, runtime_for


class DesktopTests(unittest.TestCase):
    def test_encrypted_setup_recovery_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root, target = base / "source", base / "restored"
            phrase = "Fictional-Recovery-2026!"
            args = (root, "Fixture", "Owner", "fixture@example.test", "Owner-Example-2026!", phrase)
            initialize(*args)
            vault = root / "recovery.lck"
            keys = unlock(vault, phrase)
            self.assertEqual(len(set(keys.values())), 3)
            with self.assertRaises(InvalidToken):
                unlock(vault, "incorrect")
            with self.assertRaises(FileExistsError):
                initialize(*args)
            bundle = backup(root, base / "backup", phrase)
            recover(bundle, vault, phrase, target)
            self.assertEqual(unlock(target / "recovery.lck", phrase), keys)
            runtime = runtime_for(target)
            try:
                runtime.initialize()
                row = runtime.control_connection().execute("SELECT email_display FROM users").fetchone()
                self.assertEqual(row[0], "fixture@example.test")
            finally:
                runtime.close_current_thread()
