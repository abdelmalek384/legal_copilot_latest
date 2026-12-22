from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree

from tools.package_managed_client import IDENTIFIER, mac_payload, windows_payload, validate


class ManagedClientTests(unittest.TestCase):
    def test_invalid_inputs(self):
        for origin in ("http://a.test", "https://x:y@a.test", "https://a.test?q=secret", "https://a.test\n"):
            with self.assertRaises(ValueError):
                validate(origin, "1.2.3")
        with self.assertRaises(ValueError):
            validate("https://a.test", "1.2.3; command")

    def test_windows_config(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            windows_payload(root, "https://fixture.example.test", "1.2.3")
            tree = ElementTree.parse(root / "managed.wxs")
            self.assertIsNotNone(tree.find(".//{*}MajorUpgrade"))
            self.assertEqual(len(tree.findall(".//{*}File")),2)
            self.assertIn("https://fixture.example.test/", (root / "Legal Copilot.url").read_text())

    @unittest.skipUnless(sys.platform == "darwin", "requires native package tools")
    def test_native_unsigned_fixture(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            command = mac_payload(root, "https://fixture.example.test", "1.2.3")
            agent = root / "root/Library/LaunchAgents" / (IDENTIFIER + ".plist")
            self.assertTrue(plistlib.loads(agent.read_bytes())["RunAtLoad"])
            subprocess.run(["sh", "-n", str(root / "scripts/preinstall")], check=True)
            package = root / "fixture.pkg"
            subprocess.run(command + [str(package)], check=True)
            files = subprocess.check_output(["pkgutil","--payload-files",str(package)],text=True)
            self.assertIn("Legal Copilot.webloc", files)
            self.assertIn(IDENTIFIER + ".plist", files)
