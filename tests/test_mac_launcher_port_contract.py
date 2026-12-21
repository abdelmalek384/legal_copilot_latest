from __future__ import annotations

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "start_mac.command"


class MacLauncherPortContractTests(unittest.TestCase):
    def test_launcher_keeps_localhost_binding_and_default_port(self):
        text = LAUNCHER.read_text(encoding="utf-8")
        self.assertIn('COPILOT_PORT="${COPILOT_PORT:-8000}"', text)
        self.assertIn('--host 127.0.0.1 --port "${COPILOT_PORT}"', text)
        self.assertIn('http://127.0.0.1:${COPILOT_PORT}', text)

    def test_launcher_runs_fictional_fixture_check_before_database_initialization(self):
        text = LAUNCHER.read_text(encoding="utf-8")
        self.assertIn("python scripts/fictional_demo_check.py", text)
        self.assertLess(text.index("python scripts/fictional_demo_check.py"), text.index("DatabaseRuntime.from_env().initialize()"))

    def test_launcher_validates_port_range_before_server_start(self):
        text = LAUNCHER.read_text(encoding="utf-8")
        match = re.search(r'^if ! python -c "([^"]+)"; then$', text, re.MULTILINE)
        self.assertIsNotNone(match, "launcher must run its Python port validator")
        validation = match.group(1)
        self.assertIn("p.isascii() and p.isdigit()", validation)
        self.assertIn("1 <= int(p,10) <= 65535", validation)
        self.assertIn('COPILOT_PORT must be a number between 1 and 65535.', text)
        self.assertLess(match.start(), text.index('python -m uvicorn app:app'))

        for port in ("1", "8000", "65535"):
            with self.subTest(port=port):
                env = {**os.environ, "COPILOT_PORT": port}
                result = subprocess.run([sys.executable, "-c", validation], env=env, check=False)
                self.assertEqual(result.returncode, 0)

        for port in ("0", "65536", "abc", "1.5", "+1", " 8000", "٨٠٠٠"):
            with self.subTest(port=port):
                env = {**os.environ, "COPILOT_PORT": port}
                result = subprocess.run([sys.executable, "-c", validation], env=env, check=False)
                self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
