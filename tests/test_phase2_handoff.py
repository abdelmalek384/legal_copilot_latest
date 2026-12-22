import re
import unittest
from pathlib import Path

from app import app
from tools.phase2_contracts import export


class HandoffTests(unittest.TestCase):
    def test_documented_operations_exist(self):
        document = Path(__file__).resolve().parents[1] / "docs" / "ANTIGRAVITY_PHASE2.md"
        operations = set(re.findall(r"^\| (GET|POST|PUT|DELETE|PATCH) (\S+) ",
                                    document.read_text(encoding="utf-8"), re.MULTILINE))
        routes = {(method, route.path) for route in app.routes for method in getattr(route, "methods", ())}
        self.assertIn(("POST", "/research/reviews"), operations)
        self.assertIn(("PUT", "/documents/library/{document_id}/location"), operations)
        self.assertFalse(operations - routes, operations - routes)
        schema = export()
        documented = {(m.upper(),path) for path,methods in schema["paths"].items() for m in methods}
        self.assertEqual(operations, documented)
        for method, path in operations:
            operation = schema["paths"][path][method.lower()]
            live = app.openapi()["paths"][path][method.lower()]
            for field in ("parameters","requestBody"):
                self.assertEqual(operation.get(field),live.get(field))
            success = [v for k,v in operation["responses"].items() if k.startswith("2")]
            self.assertTrue(success)
            for response in success:
                for media in response["content"].values():
                    self.assertTrue(media["schema"],path)

    def test_exported_security_matches_route_dependencies(self):
        paths = export()["paths"]
        public = set()
        for route in app.routes:
            if getattr(route, "path", None) not in paths:
                continue
            for method in route.methods:
                if method.lower() not in paths[route.path]:
                    continue
                security = paths[route.path][method.lower()]["security"]
                if not security:
                    public.add((method, route.path))
                    continue
                self.assertTrue(any(d.call.__name__ == "user" for d in route.dependant.dependencies),
                                route.path)
                self.assertIn("officeSession", security[0])
                self.assertEqual("csrf" in security[0], method != "GET")
        self.assertEqual(public, {("POST", path) for path in (
            "/login", "/invitations/accept/new", "/account/recovery/request", "/account/recovery/consume")})
