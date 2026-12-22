from http.client import HTTPConnection
import json
import os
from pathlib import Path
import tempfile
from threading import Thread
import unittest
from unittest.mock import patch

from desktop_browser import SetupServer, run_setup


class SetupBrowserTests(unittest.TestCase):
    def test_production_refusal(self):
        with patch.dict(os.environ, COPILOT_ENV="production"), self.assertRaises(SystemExit):
            run_setup()

    def test_bootstrap_gate_and_open(self):
        with tempfile.TemporaryDirectory() as temp, SetupServer() as server:
            root = Path(temp).resolve() / "Fixture"
            body = dict(action="new", root=str(root), firm="Fixture", owner="Owner",
                        email="owner@example.test", password="Fixture-Owner-2026!",
                        phrase="Fixture-Recovery-2026!", confirm="Fixture-Recovery-2026!")
            def request(method, **changes):
                headers = {"Content-Type":"application/json","X-Setup":server.token,
                           "Origin":"http://" + server.authority} | changes
                thread = Thread(target=server.handle_request)
                thread.start()
                conn = HTTPConnection(server.authority,timeout=10)
                try:
                    conn.request(method, "/", json.dumps(body) if method == "POST" else None, headers)
                    response = conn.getresponse()
                    data = response.read().decode()
                    self.assertNotIn(server.token, data)
                    self.assertNotIn(body["phrase"], data)
                    return response.status
                finally:
                    conn.close()
                    thread.join(6)
            self.assertEqual(request("GET"),200)
            for invalid in ({"Host":"other.test"}, {"Origin":"https://other.test"}, {"X-Setup":"wrong"}):
                self.assertEqual(request("POST",**invalid),403)
            self.assertFalse(root.exists())
            self.assertEqual(request("POST"),200)
            self.assertTrue(server.done)
            self.assertEqual(request("POST"),403)
            self.assertEqual(server.selection[0],root)
