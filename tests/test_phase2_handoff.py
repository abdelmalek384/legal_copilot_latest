import re
import unittest
from pathlib import Path

from app import app


class HandoffTests(unittest.TestCase):
    def test_documented_operations_exist(self):
        document = Path(__file__).resolve().parents[1] / "docs" / "ANTIGRAVITY_PHASE2.md"
        operations = set(re.findall(r"^\| (GET|POST|PUT|DELETE|PATCH) (\S+) ",
                                    document.read_text(encoding="utf-8"), re.MULTILINE))
        routes = {(method, route.path) for route in app.routes for method in getattr(route, "methods", ())}
        self.assertIn(("POST", "/research/reviews"), operations)
        self.assertIn(("PUT", "/documents/library/{document_id}/location"), operations)
        self.assertFalse(operations - routes, operations - routes)
