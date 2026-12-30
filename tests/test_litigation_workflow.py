"""Fictional litigation-stage, hearing-history, and tenant-boundary tests."""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

import app
from database_runtime import DatabaseRuntime
from schema_profiles import apply_profile_migrations


ROOT = Path(__file__).resolve().parents[1]


class LitigationWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="legal-copilot-litigation-")
        self.root = Path(self.temp.name)
        self.env_names = (
            "COPILOT_DB", "COPILOT_CONTROL_DB", "COPILOT_TENANT_DB_ROOT",
            "COPILOT_CORPUS_DB", "COPILOT_OBJECT_STORAGE_ROOT",
            "COPILOT_OBJECT_STORAGE_BACKEND", "COPILOT_ENV", "ADMIN_TOKEN",
        )
        self.old_env = {name: os.environ.get(name) for name in self.env_names}
        for name in self.env_names:
            os.environ.pop(name, None)
        os.environ.update({
            "COPILOT_CONTROL_DB": str(self.root / "control.sqlite3"),
            "COPILOT_TENANT_DB_ROOT": str(self.root / "tenants"),
            "COPILOT_CORPUS_DB": str(self.root / "corpus.sqlite3"),
            "COPILOT_OBJECT_STORAGE_ROOT": str(self.root / "objects"),
            "COPILOT_OBJECT_STORAGE_BACKEND": "local",
            "COPILOT_ENV": "development",
            "ADMIN_TOKEN": "litigation-workflow-test-admin-token",
        })
        app._database_runtime = None
        self.runtime = DatabaseRuntime.from_env()
        self.runtime.initialize()
        self.firm_a, _ = self.runtime.provision_firm("Fictional Litigation Firm A")
        self.firm_b, _ = self.runtime.provision_firm("Fictional Litigation Firm B")
        self.password_a = "Litigation-Firm-A-Owner-2026!"
        self.password_b = "Litigation-Firm-B-Owner-2026!"
        self.user_a = self.runtime.create_initial_firm_owner(
            self.firm_a, "Fictional Owner A", "litigation-a@example.test", app.hash_pw(self.password_a)
        )
        self.user_b = self.runtime.create_initial_firm_owner(
            self.firm_b, "Fictional Owner B", "litigation-b@example.test", app.hash_pw(self.password_b)
        )
        self.client_a = TestClient(app.app)
        self.client_b = TestClient(app.app)
        self._login(self.client_a, "litigation-a@example.test", self.password_a)
        self._login(self.client_b, "litigation-b@example.test", self.password_b)
        created = self._mutate(self.client_a, "post", "/cases", json={
            "title": "Synthetic matter with explicit parties",
            "client": "Fictional Firm Client", "plaintiff": "Fictional Opposing Applicant",
            "defendant": "Fictional Firm Client",
        })
        self.assertEqual(created.status_code, 200, created.text)
        self.case_id = created.json()["id"]

    def tearDown(self):
        self.client_a.close()
        self.client_b.close()
        if app._database_runtime is not None:
            try:
                app._database_runtime.close_current_thread()
            except Exception:
                pass
        try:
            self.runtime.close_current_thread()
        except Exception:
            pass
        app._database_runtime = None
        for name, value in self.old_env.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
        self.temp.cleanup()

    def _login(self, client, email, password):
        response = client.post("/login", json={"email": email, "password": password})
        self.assertEqual(response.status_code, 200, response.text)

    @staticmethod
    def _mutate(client, method, url, **kwargs):
        headers = dict(kwargs.pop("headers", {}) or {})
        headers["X-CSRF-Token"] = client.cookies.get("lc_csrf", "")
        return getattr(client, method)(url, headers=headers, **kwargs)

    def _create_stage(self, stage_type, case_number, **extra):
        payload = {
            "stage_type": stage_type,
            "case_number": case_number,
            "case_year": "2026",
            "circuit": f"Synthetic {case_number} Circuit",
            "court": f"Synthetic {case_number} Court",
            **extra,
        }
        response = self._mutate(
            self.client_a, "post", f"/cases/{self.case_id}/litigation-stages", json=payload
        )
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def test_sidebar_and_sandboxed_previews(self):
        import io
        from docx import Document
        from pypdf import PdfWriter
        from unittest.mock import patch
        path = "/api/schedule/preferences"
        self.assertIs(self.client_a.get(path).json()["sidebar_expanded"], True)
        self._mutate(self.client_a, "put", path, json={"sidebar_expanded": False})
        self.assertIs(self.client_a.get(path).json()["sidebar_expanded"], False)
        self.assertIs(self.client_b.get(path).json()["sidebar_expanded"], True)
        doc = Document()
        doc.add_paragraph("<script>alert(1)</script> fictional sample document")
        pdf = PdfWriter()
        page = pdf.add_blank_page(width=300, height=300)
        from pypdf.generic import DecodedStreamObject, NameObject, DictionaryObject
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page["/Resources"][NameObject("/Font")] = DictionaryObject({NameObject("/F1"): font})
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf (fictional test document for preview with several additional words to exercise the retained file download and security checks for a fictional case) Tj ET")
        page[NameObject("/Contents")] = stream
        for name, write in [("sample.docx", doc.save), ("sample.pdf", pdf.write)]:
            buf = io.BytesIO()
            write(buf)
            with patch.object(app, "_mfa_required_for_user", return_value=False):
                upload = self._mutate(self.client_a, "post", f"/cases/{self.case_id}/upload",
                                      files={"file": (name, buf.getvalue())})
            self.assertEqual(upload.status_code, 200, upload.text)
            url = f"/cases/{self.case_id}/docs/{upload.json()['document_id']}/original/preview"
            preview = self.client_a.get(url)
            self.assertEqual(preview.status_code, 200, preview.text[:100])
            self.assertIn("sandbox", preview.headers["Content-Security-Policy"])
            self.assertIn("no-store", preview.headers["Cache-Control"])
            self.assertEqual(self.client_b.get(url).status_code, 404)
            if name.endswith(".docx"):
                self.assertIn("&lt;script&gt;", preview.text)
            else:
                self.assertEqual(preview.content, buf.getvalue())
                self.assertEqual(self.client_b.get(url, params={"page": 1}).status_code, 404)
                with patch.dict("sys.modules", {"pymupdf": None}):
                    self.assertEqual(self.client_a.get(url, params={"page": 1}).status_code, 503)
                import importlib.util
                if importlib.util.find_spec("pymupdf"):
                    image = self.client_a.get(url, params={"page": 1})
                    self.assertEqual(image.status_code, 200)
                    self.assertEqual(image.headers["x-page-count"], "1")
                    self.assertEqual(image.headers["content-type"], "image/png")
                    self.assertIn("no-store", image.headers["cache-control"])
                    self.assertEqual(self.client_a.get(url, params={"page": 2}).status_code, 422)
                    self.assertEqual(self.client_a.get(url).content, buf.getvalue())


    def test_junior_permissions_and_explicit_consent(self):
        from unittest.mock import patch
        path = "/admin/research-config"
        uid = self.runtime.create_global_identity("Fixture","junior-ai@example.test",app.hash_pw("Junior-AI-2026!"))
        self.runtime.create_firm_membership(uid,self.firm_a,"junior")
        with TestClient(app.app) as junior, patch.object(app,"_llm_open") as transport:
            self._login(junior,"junior-ai@example.test","Junior-AI-2026!")
            self.assertEqual(junior.get(path).status_code,403)
            self.assertEqual(junior.get("/research/reviews").status_code,403)
            self.assertEqual(self._mutate(junior,"post","/research/knowledge",
                json=dict(question="fixture",answer="fiction",sources=[{"id":7}])).status_code,403)
            self.assertEqual(self._mutate(junior,"post",path+"/test").status_code,403)
            settings = dict(provider="local",endpoint="http://127.0.0.1:11434/v1/chat/completions")
            for invalid in ("true",1,"yes"):
                result = self._mutate(self.client_a,"put",path,json=settings | {"external_processing_approved":invalid})
                self.assertEqual(result.status_code,422)
            self.assertEqual(self._mutate(self.client_a,"put",path,json=settings).status_code,200)
            self.assertEqual(self._mutate(self.client_a,"post",path+"/test").status_code,409)
            transport.assert_not_called()

    def test_provider_rotation_and_nonadmin_denial(self):
        from unittest.mock import patch
        path = "/admin/research-config"
        uid = self.runtime.create_global_identity("Fixture","ai@example.test",app.hash_pw("Fixture-AI-2026!"))
        self.runtime.create_firm_membership(uid,self.firm_a,"lawyer")
        with TestClient(app.app) as lawyer:
            self._login(lawyer,"ai@example.test","Fixture-AI-2026!")
            self.assertEqual(lawyer.get(path).status_code, 403)
            self.assertEqual(self._mutate(lawyer,"put",path,json={"provider":"offline"}).status_code,403)
            self.assertEqual(self._mutate(lawyer,"post",path+"/test").status_code,403)
        key = app.Fernet.generate_key()
        c = self.runtime.firm_connection(self.runtime.resolve_context(self.user_a,self.firm_a))
        with patch.dict(os.environ, RESEARCH_CONFIG_ENCRYPTION_KEY=key.decode()):
            for token in ("fictional-first", "fictional-replacement"):
                saved = self._mutate(self.client_a, "put", path, json=dict(provider="claude",
                    endpoint="https://api.anthropic.com/v1/messages", api_key=token, model="fixture"))
                self.assertEqual(saved.status_code,200,saved.text)
                self.assertNotIn(token, saved.text + self.client_a.get(path).text)
                encrypted = c.execute("SELECT encrypted_api_key FROM firm_research_config").fetchone()[0]
                self.assertNotIn(token, encrypted)
                self.assertEqual(app.Fernet(key).decrypt(encrypted.encode()).decode(), token)
            self.assertEqual(c.execute("SELECT count(*) FROM security_audit_events "
                                       "WHERE event='research_key_rotated'").fetchone()[0], 1)

    def test_matter_consent_is_separate_revocable_and_firm_scoped(self):
        from unittest.mock import patch
        path = "/admin/research-config"
        config = dict(provider="local", model="fixture", external_processing_approved=True,
                      endpoint="http://127.0.0.1:11434/v1/chat/completions")

        def save(**extra):
            return self._mutate(self.client_a, "put", path, json=config | extra)

        def request(client):
            cid = self._mutate(client, "post", "/research/conversations").json()["id"]
            return self._mutate(client, "post", f"/research/conversations/{cid}/messages",
                                json=dict(message="fictional question", case_id=self.case_id,
                                          scope="firm_documents"))

        hit = dict(cos=1, score=1, ref="fixture", text="fictional owner@example.test",
                   case_id=self.case_id, verified=False, in_force=False)
        with patch.dict(os.environ, COPILOT_ENV="development"), patch.object(
                app, "_desktop_office", True), patch.object(app, "search", return_value=[hit]), patch.object(
                app, "_llm_open") as transport:
            os.environ.pop("LLM_FIRM_DATA_PROCESSING_APPROVED", None)
            transport.return_value.read.return_value = b'{"choices":[{"message":{"content":"fictional [1]"}}]}'
            self.assertEqual(save(matter_processing_approved="true").status_code, 422)
            self.assertEqual(save(matter_processing_approved=True, external_processing_approved=False).status_code, 422)
            self.assertEqual(save().status_code, 200)
            self.assertEqual(request(self.client_a).status_code, 200)
            transport.assert_not_called()
            self.assertEqual(save(matter_processing_approved=True).status_code, 200)
            self.assertFalse(self.client_b.get(path).json()["matter_processing_approved"])
            self.assertEqual(request(self.client_b).status_code, 404)
            with patch.dict(os.environ, LLM_FIRM_DATA_PROCESSING_APPROVED="0"):
                self.assertEqual(request(self.client_a).status_code, 200)
            with patch.object(app, "_desktop_office", False):
                self.assertEqual(request(self.client_a).status_code, 200)
            transport.assert_not_called()
            self.assertEqual(request(self.client_a).status_code, 200)
            transport.assert_called_once()
            self.assertNotIn(b"owner@example.test", transport.call_args.args[0].data)
            self.assertEqual(save(matter_processing_approved=False).status_code, 200)
            self.assertEqual(request(self.client_a).status_code, 200)
            transport.assert_called_once()
            self.assertEqual(self.client_a.get(path).json()["monthly_used"], 1)
            c = self.runtime.firm_connection(self.runtime.resolve_context(self.user_a, self.firm_a))
            events = [r[0] for r in c.execute(
                "SELECT event FROM security_audit_events WHERE event LIKE 'matter_processing_%' ORDER BY id")]
            self.assertEqual(events, ["matter_processing_approved", "matter_processing_revoked"])

    def test_provider_consent_quota_and_credentials(self):
        from unittest.mock import patch
        path = "/admin/research-config"
        def save(**extra):
            config = dict(provider="claude", model="fixture", monthly_limit=1,
                          endpoint="https://api.anthropic.com/v1/messages")
            return self._mutate(self.client_a, "put", path, json=config | extra)
        def request():
            cid = self._mutate(self.client_a, "post", "/research/conversations").json()["id"]
            response = self._mutate(self.client_a, "post", f"/research/conversations/{cid}/messages",
                                    json={"message":"fictional question"})
            self.assertEqual(response.status_code, 200, response.text)
        hit = dict(cos=1, score=1, ref="fixture", text="fictional", verified=True,
                   source_status=app.STATUS_VERIFIED, in_force=True)
        with patch.dict(os.environ, RESEARCH_CONFIG_ENCRYPTION_KEY=app.Fernet.generate_key().decode()), \
                patch.object(app, "search", return_value=[hit]), \
                patch.object(app, "_safe_llm_endpoint", return_value=True), \
                patch.object(app, "_llm_open") as transport:
            transport.return_value.read.return_value = b'{"content":[{"text":"fictional [1]"}]}'
            self.assertEqual(save(endpoint="http://169.254.169.254/").status_code, 422)
            self.assertEqual(save(api_key="fictional-key").status_code, 200)
            request()
            transport.assert_not_called()
            self.assertEqual(save(external_processing_approved=True).status_code, 200)
            self.assertNotIn("encrypted_api_key", self.client_a.get(path).text)
            self.assertFalse(self.client_b.get(path).json()["api_key_masked"])
            request()
            request()
            transport.assert_called_once()
            self.assertEqual(json.loads(transport.call_args.args[0].data)["system"], app.SYS)
            self.assertEqual(transport.call_args.args[0].get_header("X-api-key"), "fictional-key")
            self.assertEqual(self.client_a.get(path).json()["monthly_used"], 1)
            from concurrent.futures import ThreadPoolExecutor
            from datetime import date
            with patch.object(app, "_cairo_today", return_value=date(2099, 1, 1)):
                with ThreadPoolExecutor(max_workers=2) as pool:
                    futures = [pool.submit(request) for _ in range(2)]
                    for future in futures:
                        future.result()
                self.assertEqual(transport.call_count, 2)
                self.assertEqual(self.client_a.get(path).json()["monthly_used"], 1)
            self.assertFalse(save(remove_key=True).json()["api_key_masked"])

    def test_handoff_live_responses(self):
        from tools.phase2_contracts import export
        spec = export()
        def matches(value, schema):
            if "anyOf" in schema:
                return any(matches(value, child) for child in schema["anyOf"])
            if "const" in schema:
                return value == schema["const"]
            if "enum" in schema:
                return value in schema["enum"]
            if schema["type"] == "object":
                return (isinstance(value, dict) and set(schema.get("required", ())) <= value.keys()
                        and all(matches(value[k], v) for k,v in schema.get("properties",{}).items() if k in value))
            if schema["type"] == "array":
                return isinstance(value,list) and all(matches(item,schema["items"]) for item in value)
            return type(value) is {"integer":int,"boolean":bool,"null":type(None),"string":str}[schema["type"]]
        requests = [
            ("post","/cases",dict(title="Fixture matter",client="Fictional client")),
            ("post","/documents/library",dict(location="confidential",category="contract",name="Fixture",text="fictional")),
            ("post","/research/conversations",{}),
            ("post",f"/cases/{self.case_id}/tasks",dict(title="Fixture",due="2026-01-01")),
        ]
        requests += [("get",url,None) for url in (
            "/session","/cases","/cases/search?q=Fixture",f"/cases/{self.case_id}",
            "/research/conversations","/research/reviews","/clients","/users","/admin/research-config",
            "/api/schedule/preferences","/reminder-preferences","/documents/library",
            "/api/schedule?start=2026-01-01&end=2026-01-31","/setup/health","/setup/first-run",
            "/firm/profile","/invitations","/documents/search","/documents/search-text?q=fixture&include_library=true")]
        requests.append(("post","/logout",{}))
        for method,url,body in requests:
            with self.subTest(url=url):
                response = (self.client_a.get(url) if method=="get" else
                            self._mutate(self.client_a,method,url,json=body))
                self.assertIn(response.status_code,(200,201),response.text[:100])
                path = url.partition("?")[0].replace(f"/cases/{self.case_id}", "/cases/{cid}")
                contract = spec["paths"][path][method]["responses"][str(response.status_code)]
                self.assertTrue(matches(response.json(),contract["content"]["application/json"]["schema"]),url)

    def test_transfer_existing_original(self):
        import io
        import hashlib
        from docx import Document
        from unittest.mock import patch
        doc = Document()
        doc.add_paragraph("fictional searchable original for transfer")
        data = io.BytesIO()
        doc.save(data)
        def post(path, **fields):
            return self._mutate(self.client_a,"post",path,**fields)
        dest = post("/cases", json={"title":"New fixture"}).json()["id"]
        with patch.object(app, "_mfa_required_for_user", return_value=False):
            uploaded = post(f"/cases/{self.case_id}/upload", files={"file":("fixture.docx",data.getvalue())})
        did = uploaded.json()["document_id"]
        before = f"/cases/{self.case_id}/docs/{did}"
        after = f"/cases/{dest}/docs/{did}"
        body = dict(expected_version=1,destination_case=dest,expected_sha256=hashlib.sha256(data.getvalue()).hexdigest())
        self.assertEqual(post(before+"/transfer",json=body | {"expected_version":2}).status_code,409)
        result = post(before+"/transfer",json=body)
        self.assertEqual(result.status_code,200,result.text)
        history = self.client_a.get(after+"/transfer").json()
        self.assertEqual(history["version"],2)
        self.assertEqual(history["events"][0]["source_case"],self.case_id)
        self.assertEqual(self.client_b.get(after+"/transfer").status_code,404)
        self.assertEqual(self.client_a.get(before+"/original").status_code,404)
        self.assertEqual(self.client_a.get(after+"/original").content,data.getvalue())
        self.assertEqual(self.client_a.get("/documents/search-text?q=searchable").json()["items"][0]["case_id"],dest)
        self.assertEqual(post(after+"/original/legal-hold",json={"reason":"fixture retention"}).status_code,200)
        self.assertEqual(post(after+"/transfer",json=body | {"expected_version":2,"destination_case":self.case_id}).status_code,409)

    def test_library_original_move_and_backup(self):
        import hashlib
        import io
        from docx import Document
        from database_backup import create_backup_bundle, restore_backup_bundle
        from original_file_storage import LocalPrivateObjectStore
        doc = Document()
        doc.add_paragraph("fictional preserved library original")
        stream = io.BytesIO()
        doc.save(stream)
        data = stream.getvalue()
        client = self._mutate(self.client_a,"post","/clients",json={"name":"Library fixture"}).json()
        path = f"/documents/library/upload?location=client&client_id={client['id']}&category=contract"
        upload = self._mutate(self.client_a,"post",path,files={"file": ("sample.docx",data)})
        self.assertEqual(upload.status_code,201,upload.text)
        record = upload.json()
        self.assertEqual(record["sha256"],hashlib.sha256(data).hexdigest())
        url = "/documents/library/" + str(record["id"])
        original = url + "/original"
        self.assertEqual(self.client_a.get(original).content,data)
        self.assertEqual(self.client_b.get(original).status_code,404)
        self.assertIn("sandbox",self.client_a.get(original+"/preview").headers["Content-Security-Policy"])
        move = self._mutate(self.client_a,"put",url+"/location",json=dict(
            location="confidential",category="contract",expected_version=1))
        self.assertEqual(move.json()["version"],2)
        self.assertEqual(self.client_a.get(original).content,data)
        self.assertEqual(self.client_a.get(url).json()["original_sha256"],record["sha256"])
        uid = self.runtime.create_global_identity("Fixture","storage@example.test",app.hash_pw("Storage-Fixture-2026!"))
        self.runtime.create_firm_membership(uid,self.firm_a,"lawyer")
        with TestClient(app.app) as lawyer:
            self._login(lawyer,"storage@example.test","Storage-Fixture-2026!")
            self.assertEqual(lawyer.get(url+"/history").status_code,403)
            self.assertEqual(len(self.client_a.get(url+"/history").json()["events"]),2)
            self.assertEqual(lawyer.get(original).status_code,404)
            self.assertEqual(lawyer.get(original+"/preview").status_code,404)
            self.assertEqual(self._mutate(lawyer,"post","/documents/library/upload?location=confidential&category=contract",
                                          files={"file":("sample.docx",data)}).status_code,403)
        key = app.Fernet(app.Fernet.generate_key())
        bundle = create_backup_bundle(self.runtime,key,self.root/"backup",quiesced=True,
                                      object_storage_root=self.root/"objects")
        restored = restore_backup_bundle(bundle,key,self.root/"restored")
        runtime = DatabaseRuntime(restored["control_plane"],restored["tenant_root"],restored["legal_corpus"])
        try:
            runtime.initialize()
            c = runtime.firm_connection(runtime.resolve_context(self.user_a,self.firm_a))
            oid = c.execute("SELECT object_id FROM library_originals").fetchone()[0]
            self.assertEqual(c.execute("SELECT COUNT(*) FROM library_events").fetchone()[0],2)
            with LocalPrivateObjectStore(restored["object_storage"]).open(self.firm_a,oid) as handle:
                self.assertEqual(handle.read(),data)
        finally:
            runtime.close_current_thread()
        blob = self.root/"objects"/f"firm-{self.firm_a}"/(oid+".blob")
        blob.write_bytes(b"changed")
        blocked = self._mutate(self.client_a,"put",url+"/location",json=dict(
            location="case",case_id=self.case_id,category="contract",expected_version=2))
        self.assertEqual(blocked.status_code,503)
        self.assertEqual(self.client_a.get(url).json()["version"],2)
        self.assertEqual(self.client_a.get(original).status_code,503)

    def test_library_text_import_and_combined_search(self):
        import io
        from docx import Document
        doc = Document()
        doc.add_paragraph("fictional library evidence")
        data = io.BytesIO()
        doc.save(data)
        path = "/documents/library/import-text?location=confidential&category=contract"
        result = self._mutate(self.client_a, "post", path, files={"file":("test.docx", data.getvalue())})
        self.assertEqual(result.status_code,201,result.text)
        self.assertFalse(result.json()["original_file_retained"])
        self.assertFalse(result.json()["verified"])
        query = "/documents/search-text?q=fictional&include_library=true"
        self.assertEqual(self.client_a.get(query).json()["library_items"][0]["id"], result.json()["id"])
        self.assertEqual(self.client_b.get(query).json()["library_items"], [])
        self.assertEqual(self._mutate(self.client_a, "post", path, files={"file":("bad.docx", b"broken")}).status_code,422)

    def test_retained_scanned_library_pdf_keeps_unverified_status(self):
        from unittest.mock import patch

        path = f"/documents/library/upload?location=case&category=contract&case_id={self.case_id}"
        data = b"%PDF-1.4\nSynthetic scanner fixture"
        with patch.object(app, "extract", return_value="[[PDF_PAGE:1]]"), \
             patch.object(app, "ocr_pdf_text", return_value="[[PDF_PAGE:1]]\nSynthetic receipt R-307"):
            saved = self._mutate(self.client_a, "post", path, files={"file": ("scan.pdf", data)})
        self.assertEqual(saved.status_code, 201, saved.text)
        self.assertFalse(saved.json()["verified"])
        self.assertEqual(saved.json()["text_status"], "ocr_unverified")
        detail = "/documents/library/" + str(saved.json()["id"])
        self.assertTrue(self.client_a.get(detail).json()["ocr_unverified"])
        self.assertEqual(self.client_a.get(detail + "/original").content, data)
        self.assertEqual(self.client_b.get(detail).status_code, 404)

    def test_library_questions_retrieve_exact_bilingual_passages_and_conflicts(self):
        import io
        from docx import Document

        doc = Document()
        doc.add_paragraph("Fictional. " * 60)
        doc.add_paragraph("Mira's father is Sami. والد ميرا هو سامي.")
        doc.add_paragraph("Mira must deliver 3 crates on Friday.")
        data = io.BytesIO()
        doc.save(data)
        path = f"/documents/library/upload?location=case&category=contract&case_id={self.case_id}"
        saved = self._mutate(self.client_a, "post", path, files={"file": ("family.docx", data.getvalue())})
        self.assertEqual(saved.status_code, 201, saved.text)
        detail = "/documents/library/" + str(saved.json()["id"])
        source = self.client_a.get(detail).json()
        self.assertTrue(source["can_copy"])

        def lookup(question):
            response = self._mutate(self.client_a, "post", "/research/library-passages",
                                    json=dict(case_id=self.case_id, scope="firm_documents", q=question))
            self.assertEqual(response.status_code, 200, response.text)
            return response.json()

        for q, phrase in [("Who is Mira's father?", "Sami"), ("من هو والد ميرا؟", "سامي"),
                          ("متى يجب تسليم الصناديق؟", "Friday")]:
            hit = lookup(q)[0]
            self.assertEqual(hit["id"], saved.json()["id"])
            start = hit["offset"]
            self.assertEqual(hit["text"], source["text"][start:start + 500])
            self.assertIn(phrase, hit["text"])
        self.assertIn("Friday", lookup("When will goods be delivered?")[0]["text"])
        self.assertEqual(lookup("What hospital issued the certificate?"), [])
        for index in range(7):
            text = "Contract amount 100." if index < 6 else "Disputed amount 200."
            result = self._mutate(self.client_a, "post", "/documents/library", json=dict(
                name=f"Exhibit{index}.txt", location="case", case_id=self.case_id,
                category="contract", text=text))
            self.assertTrue(result.is_success, result.text)
        excerpts = [hit["text"] for hit in lookup("Compare contract and disputed amounts.")]
        self.assertIn("Contract amount 100.", excerpts)
        self.assertIn("Disputed amount 200.", excerpts)
        self.assertLessEqual(len(excerpts), 5)

    def test_quick_research_dates_and_comparison(self):
        endpoint = "/research/library-passages"
        case = self.case_id
        data = dict(location="case", case_id=case, category="contract")
        bodies = ["Invalid 31/02/2027. Due ٢٠/٠٢/٢٠٢٧.", "Payment due 2027-03-01."]
        refs = []
        for i, text in enumerate(bodies):
            response = self._mutate(self.client_a, "post", "/documents/library",
                                    json=dict(data, name=f"Dates{i}.txt", text=text))
            self.assertEqual(response.status_code, 201, response.text)
            refs.append("library:" + str(response.json()["id"]))

        def request(action, documents, actor=None):
            return self._mutate(actor or self.client_a, "post", endpoint,
                                json=dict(q="dates", action=action, scope="documents",
                                          case_id=case, documents=documents))

        dates = request("dates", refs).json()
        self.assertEqual({r["literal"] for r in dates}, {"٢٠/٠٢/٢٠٢٧", "2027-03-01"})
        self.assertEqual([r["text"] for r in request("compare", refs[::-1]).json()], bodies[::-1])
        for invalid in ([], refs[:1], [refs[0]] * 2):
            self.assertEqual(request("compare", invalid).status_code, 422)
        for action in ("dates", "compare"):
            self.assertEqual(request(action, refs, self.client_b).status_code, 404)

    def test_subject_specific_family_excerpts(self):
        story = "Louis was an orphan. Henry was the son of artist Alice Hill."
        r = self._mutate(self.client_a, "post", "/documents/library", json=dict(
            name="story.txt", location="case", case_id=self.case_id, category="contract", text=story))
        self.assertTrue(r.is_success, r.text)

        def passages(question):
            response = self._mutate(self.client_a, "post", "/research/library-passages",
                                    json=dict(case_id=self.case_id, scope="firm_documents", q=question, focused=True))
            self.assertEqual(response.status_code, 200, response.text)
            return [hit["text"].strip() for hit in response.json()]

        self.assertEqual(passages("Who is Louis's father?"), ["Louis was an orphan."])
        self.assertEqual(passages("Who was Henry's dad?"), ["Henry was the son of artist Alice Hill."])
        self.assertEqual(len(passages("Are Louis and Henry orphans? Who is their father?")), 2)
        self.assertEqual(passages("Who is Helen's father?"), [])
        self.assertEqual(passages("Who is her father?"), [])
        self.assertEqual(passages("What is Henry's telephone number?"), [])

    def test_filtered_calendar_and_workbench(self):
        for note in ("جلسة الإثبات", "Other"):
            result = self._mutate(self.client_a, "post", f"/cases/{self.case_id}/sessions",
                                  json={"date": "2031-03-04", "note": note})
            self.assertEqual(result.status_code, 200, result.text)
        for preview in ("true", "false"):
            data = self.client_a.get("/api/schedule", params=dict(start="2031-03-01", end="2031-03-31",
                activity_types="hearing", search="الإثبات", month_preview=preview)).json()
            self.assertEqual(data["total"], 1)
            self.assertEqual(data["items"][0]["official_note"], "جلسة الإثبات")
        for order in ("work", "due", "title", "client"):
            response = self.client_a.get("/cases/search", params={"order": order})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertIn(self.case_id, [case["id"] for case in response.json()["items"]])

    def test_scoped_files_and_history_after_removing_access(self):
        def post(actor, path, **data):
            result = self._mutate(actor, "post", path, json=data)
            self.assertIn(result.status_code, (200, 201), result.text)
            return result.json()

        path = "/documents/library"
        cid = self.case_id
        doc = post(self.client_a, path, location="case", case_id=cid, category="contract",
                   name="Fixture.txt", text="Orchid delivery Friday")
        detail = f"{path}/{doc['id']}"
        post(self.client_a, path, location="confidential", category="contract",
             name="Restricted.txt", text="Orchid private Monday")
        post(self.client_a, f"/cases/{cid}/docs", name="Exhibit.txt", text="Orchid delivery Friday")
        uid = self.runtime.create_global_identity("Fixture", "files@example.test", app.hash_pw("Files-Fixture-2026!"))
        self.runtime.create_firm_membership(uid, self.firm_a, "lawyer")
        post(self.client_a, f"/cases/{cid}/members", user_id=uid, role="associate")
        files = path+"?mode=text&q=Orchid"
        indexed = "/documents/search?text_only=true&q=Orchid"
        self.assertEqual(self.client_b.get(files).json()["items"], [])
        self.assertEqual(self.client_b.get(detail).status_code, 404)
        with TestClient(app.app) as lawyer:
            self._login(lawyer, "files@example.test", "Files-Fixture-2026!")
            self.assertEqual([x["id"] for x in lawyer.get(files).json()["items"]], [doc["id"]])
            self.assertEqual(lawyer.get(indexed).json()["total"], 1)
            question = dict(q="When is Orchid delivery?", case_id=cid, scope="firm_documents")
            endpoint = "/research/library-passages"
            hits = post(lawyer, endpoint, **question)
            self.assertEqual([hit["text"] for hit in hits], ["Orchid delivery Friday"] * 2)
            self.assertEqual({hit["kind"] for hit in hits}, {"case", "library"})
            office = dict(scope="office", q="Orchid")
            self.assertEqual(len(post(lawyer, endpoint, **office)), 2)
            selected = dict(scope="documents", q="Orchid", documents=[f"library:{doc['id']}"])
            self.assertEqual(len(post(lawyer, endpoint, **selected)), 1)
            self.assertEqual(self._mutate(self.client_b, "post", endpoint, json=selected).status_code, 404)
            self.assertEqual(hits[0]["id"], doc["id"])
            cross = self._mutate(self.client_b, "post", endpoint, json=question)
            self.assertIn(cross.status_code, (403, 404))
            base = "/research/conversations"
            chat = base + "/" + str(post(lawyer, base)["id"])
            post(lawyer, chat+"/messages", message="Orchid delivery Friday", scope="firm_documents", case_id=cid)
            turn = lawyer.get(chat).json()["messages"][-1]
            self.assertTrue(turn["sources"])
            self.assertNotIn("Monday", str(turn))
            removed = self._mutate(self.client_a, "delete", f"/cases/{cid}/members/{uid}")
            self.assertEqual(removed.status_code, 200, removed.text)
            self.assertEqual(post(lawyer, endpoint, **office), [])
            for action in ("compare", "dates"):
                denied = dict(selected, action=action, documents=[f"{r['kind']}:{r['id']}" for r in hits])
                self.assertEqual(self._mutate(lawyer, "post", endpoint, json=denied).status_code, 404)
            self.assertEqual(self._mutate(lawyer, "post", endpoint, json=selected).status_code, 404)
            revoked = self._mutate(lawyer, "post", endpoint, json=question)
            self.assertIn(revoked.status_code, (403, 404))
            self.assertEqual(lawyer.get(files).json()["items"], [])
            self.assertEqual(lawyer.get(indexed).json()["total"], 0)
            self.assertEqual(lawyer.get(detail).status_code, 404)
            self.assertEqual(lawyer.get(chat).status_code, 404)
            self.assertEqual(lawyer.get(base).json(), [])
            denied = self._mutate(lawyer, "post", chat+"/messages",
                                  json=dict(message="Orchid", scope="firm_documents", case_id=cid))
            self.assertEqual(denied.status_code, 404)

    def test_library_permissions_and_movement(self):
        path = "/documents/library"
        def save(url, **body):
            return self._mutate(self.client_a, "post" if url == path else "put", url, json=body)
        client = self._mutate(
            self.client_a, "post", "/clients", json={"name": "Fictional independent client"}).json()
        result = save(path, location="client", client_id=client["id"], category="contract",
                      name="fixture", text="إثبات تجريبي")
        self.assertEqual(result.status_code, 201, result.text)
        detail = path + "/" + str(result.json()["id"])
        self.assertEqual(self.client_b.get(detail).status_code, 404)
        self.assertEqual(len(self.client_a.get(path, params={"q":"اثبات","category":"contract"}).json()["items"]), 1)
        params = {"client_id": client["id"], "general": True}
        self.assertEqual([row["id"] for row in self.client_a.get(path, params=params).json()["items"]],
                         [result.json()["id"]])
        self.assertEqual(self.client_b.get(path, params=params).json()["items"], [])
        move = detail + "/location"
        self.assertEqual(save(move, location="case", case_id=self.case_id, category="pleading",
                              expected_version=1).status_code, 200)
        self.assertEqual(self.client_a.get(path, params={"general": True}).json()["items"], [])
        self.assertEqual(self._mutate(self.client_a,"delete",f"/cases/{self.case_id}").status_code,409)
        self.assertEqual(save(move, location="confidential", category="contract",
                              expected_version=1).status_code, 409)
        uid = self.runtime.create_global_identity("Fixture","library@example.test",app.hash_pw("Library-Fixture-2026!"))
        self.runtime.create_firm_membership(uid,self.firm_a,"lawyer")
        c = self.runtime.firm_connection(self.runtime.resolve_context(self.user_a,self.firm_a))
        c.execute("INSERT INTO members(case_id,user_id,role) VALUES(?,?,'lead')",(self.case_id,uid))
        c.commit()
        with TestClient(app.app) as lawyer:
            self._login(lawyer,"library@example.test","Library-Fixture-2026!")
            self.assertEqual(lawyer.get(detail).json()["text"], "إثبات تجريبي")
            target = dict(location="confidential", category="contract", expected_version=2)
            self.assertEqual(self._mutate(lawyer,"put",move,json=target).status_code,403)
            self.assertEqual(save(move, **target).status_code, 200)
            self.assertEqual(lawyer.get(detail).status_code,404)
            self.assertEqual(lawyer.get(path).json()["items"], [])

    def test_review_queue_and_matter_reuse(self):
        def post(url, **body):
            return self._mutate(self.client_a, "post", url, json=body)
        docs = f"/cases/{self.case_id}/docs"
        did = post(docs, name="fixture.txt", text="fictional document evidence").json()["document_id"]
        chunk = self.client_a.get("/documents/search-text?q=fictional").json()["items"][0]["chunk_id"]
        review = f"{docs}/{did}/chunks/{chunk}/review"
        queue = "/research/reviews"
        body = dict(question="المستند التجريبي", answer="draft", case_id=self.case_id,
                    scope="firm_documents", sources=[{"id": chunk}])
        self.assertEqual(post(queue, **body).status_code, 422)
        self.assertEqual(post(review, outcome="accepted").status_code, 201)
        def submit():
            result = post(queue, **body)
            self.assertEqual(result.status_code, 201, result.text)
            return queue + "/" + str(result.json()["id"]) + "/decision"
        url = submit()
        self.assertEqual(len(self.client_a.get(queue, params={"case_id":self.case_id}).json()), 1)
        self.assertEqual(self.client_b.get(queue, params={"case_id":self.case_id}).status_code, 404)
        self.assertEqual(post(url, action="reject", reason="incorrect").json()["status"], "rejected")
        self.assertEqual(post(url, action="approve").status_code, 409)
        url = submit()
        self.assertEqual(post(url, action="approve", answer="corrected").status_code, 200)
        cid = post("/research/conversations").json()["id"]
        def message(text):
            return post(f"/research/conversations/{cid}/messages", message=text,
                        scope="firm_documents", case_id=self.case_id).json()
        direct = "/research/knowledge/reuse"
        params = dict(question=body["question"], scope="firm_documents")
        self.assertEqual(self.client_a.get(direct, params=params).status_code, 422)
        params["case_id"] = self.case_id
        self.assertEqual(self.client_b.get(direct, params=params).status_code, 404)
        self.assertFalse(self.client_a.get(direct, params=params | {"scope":"verified_corpus"}).json()["reused"])
        self.assertEqual(self.client_a.get(direct, params=params).json()["answer"], "corrected")
        result = message("من فضلك المستند التجريبي")
        self.assertEqual(result["answer"], "corrected")
        self.assertFalse(result["sources"][0]["verified"])
        self.assertTrue(message("كرر الإجابة")["reused"])
        kid = result["knowledge_id"]
        self.assertEqual(post(f"/research/knowledge/{kid}/revoke").status_code, 200)
        self.assertFalse(self.client_a.get(direct, params=params).json()["reused"])
        self.assertEqual(post(submit(), action="approve", answer="corrected").status_code, 200)
        self.assertTrue(self.client_a.get(direct, params=params).json()["reused"])
        self.assertEqual(post(review, outcome="needs_recheck").status_code, 201)
        self.assertFalse(self.client_a.get(direct, params=params).json()["reused"])
        self.assertFalse(message("كرر الإجابة").get("reused"))

    def test_fictional_contract_reuse(self):
        import io
        from docx import Document
        from unittest.mock import patch

        def post(path, **body):
            response = self._mutate(self.client_a, "post", path, json=body)
            self.assertIn(response.status_code, (200, 201), response.text)
            return response.json()

        scope = dict(scope="firm_documents", case_id=self.case_id)
        docs = f"/cases/{self.case_id}/docs"
        text = "fictional رقم العقد A17، تاريخ العقد 2026-01-05، الجلسة 2027-01-15، تم السداد 1200 جنيه"

        doc = Document()
        doc.add_paragraph(text)
        data = io.BytesIO()
        doc.save(data)
        upload = self._mutate(self.client_a, "post", f"/cases/{self.case_id}/upload",
                              files={"file": ("contract-a.docx", data.getvalue())})
        self.assertEqual(upload.status_code, 200, upload.text)
        did = upload.json()["document_id"]
        original = f"{docs}/{did}/original"
        self.assertEqual(self.client_a.get(original).content, data.getvalue())
        chunk = self.client_a.get("/documents/search-text?q=fictional").json()["items"][0]["chunk_id"]
        review = f"{docs}/{did}/chunks/{chunk}/review"
        post(review, outcome="accepted")
        for question, answer in (("ما رقم العقد؟", "A17"), ("تاريخ العقد", "2026-01-05"),
                                 ("هل الجلسة 2027-01-15", "نعم"),
                                 ("هل تم السداد 1200 جنيه", "نعم")):
            item = post("/research/reviews", question=question, answer=answer,
                        sources=[{"id": chunk}], **scope)
            post(f"/research/reviews/{item['id']}/decision", action="approve", answer=answer)

        endpoint = "/research/knowledge/reuse"

        def direct(question, **options):
            return self.client_a.get(endpoint, params=dict(question=question, **scope, **options))

        for question in ("من فضلك، ما رَقْم العَقْد؟", "فضلاً، ما رقم العقد؟", "رقم العقد رجاءً"):
            with self.subTest(question=question):
                result = direct(question).json()
                self.assertEqual(result.get("answer"), "A17")
                self.assertEqual(str(result["sources"][0]["id"]), str(chunk))
                self.assertFalse(result["sources"][0]["verified"])
        self.assertEqual(direct("هل تم السداد ١٢٠٠ جنيه").json()["answer"], "نعم")
        self.assertTrue(direct("هل الجلسة 2027-01-15").json()["reused"])
        self.assertFalse(direct("هل الجلسة 2027-01-16").json()["reused"])
        for change in ("12000", "-1200", "1200.5"):
            self.assertFalse(direct(f"هل تم السداد {change} جنيه").json()["reused"])
        self.assertFalse(direct("هل لم يتم السداد 1200 جنيه").json()["reused"])
        with self.subTest(date="historical"):
            self.assertEqual(direct("رقم العقد", as_of="2020-01-01").json(), {"reused": False})
        with self.subTest(date="invalid"):
            self.assertEqual(direct("رقم العقد", as_of="2020-02-31").status_code, 422)
        self.assertEqual(self.client_b.get(endpoint, params=dict(question="رقم العقد", **scope)).status_code, 404)

        cid = post("/research/conversations")["id"]
        url = f"/research/conversations/{cid}/messages"
        other = post("/cases", title="Fictional contract B")["id"]
        post(f"/cases/{other}/docs", name="contract-b.txt", text="رقم العقد B29، المبلغ 900 جنيه")
        self.assertFalse(self.client_a.get(endpoint, params=dict(
            question="رقم العقد", scope="firm_documents", case_id=other)).json()["reused"])
        with patch.object(app, "LLM") as provider:
            self.assertEqual(post(url, message="ما رقم العقد؟", **scope)["answer"], "A17")
            self.assertEqual(post(url, message="وما تاريخه؟", **scope)["answer"], "2026-01-05")
            self.assertFalse(post(url, message="رقم العقد", as_of="2020-01-01", **scope).get("reused"))

            def check_denied(client):
                for path, params in ((endpoint, dict(question="رقم العقد", **scope)),
                                     (original, {}), (f"/research/conversations/{cid}", {})):
                    response = client.get(path, params=params)
                    self.assertIn(response.status_code, (403, 404), path)
                    self.assertNotIn(b"A17", response.content)

            check_denied(self.client_b)
            for role in ("lawyer", "junior"):
                email = f"outsider-{role}@example.test"
                uid = self.runtime.create_global_identity("Fixture", email, app.hash_pw(self.password_a))
                self.runtime.create_firm_membership(uid, self.firm_a, role)
                with TestClient(app.app) as outsider:
                    self._login(outsider, email, self.password_a)
                    check_denied(outsider)
            post(review, outcome="needs_recheck")
            self.assertFalse(direct("رقم العقد").json()["reused"])
            empty = post("/research/conversations")["id"]
            result = post(f"/research/conversations/{empty}/messages",
                          message="ما هو رقم الطلب التجريبي؟", scope="verified_corpus")
            self.assertTrue(result["abstained"])
            self.assertEqual(result["sources"], [])
            provider.assert_not_called()

    def test_arabic_scoped_research_scenarios(self):
        from unittest.mock import patch
        def post(path, **body):
            return self._mutate(self.client_a,"post","/research/"+path,json=body)
        hit = dict(id=7,source_status=app.STATUS_VERIFIED,verified=True,text="fixture",
                   citation="fictional fixture",document_version_id=4)
        with patch.object(app,"search",return_value=[hit]), patch.object(app,"ask",return_value={"answer":"fallback"}):
            for field in ("رقم","موعد"):
                result = post("knowledge",question=f"ما هو {field} الطلب التجريبي ١٢؟",
                              answer=field,sources=[{"id":7}])
                self.assertEqual(result.status_code,201,result.text)
            cid = post("conversations").json()["id"]
            def send(message, **options):
                return post(f"conversations/{cid}/messages",message=message,**options).json()["answer"]
            self.assertEqual(send("من فضلك، ما رقم الطَّلَب التجريبي 12؟"),"رقم")
            self.assertEqual(send("وما موعده؟"),"موعد")
            self.assertEqual(send("وما رقمه؟",case_id=self.case_id),"fallback")
            for q in ("رقم الطلب التجريبي 13", "ليس رقم الطلب التجريبي 12", "رقم الطلب التجريبي -12"):
                self.assertFalse(self.client_a.get("/research/knowledge/reuse",params={"question":q}).json()["reused"])
            self.assertIsNone(app._knowledge_followup("وما رقمه؟","موعد الطلب والملف"))
            self.assertEqual(app._knowledge_terms("متى موعد الجلسة؟"),app._knowledge_terms("ما موعد الجلسه؟"))

    def test_knowledge_review_reuse_and_evidence_change(self):
        from unittest.mock import patch
        def post(path, **kwargs):
            return self._mutate(self.client_a, "post", "/research/" + path, **kwargs)
        question = "إجراء تجريبي افتراضي"
        body = dict(question=question, answer="fictional", sources=[{"id": 7}])
        hit = dict(id=7, source_status=app.STATUS_VERIFIED, verified=True, text="fixture", citation="fixture", document_version_id=4)
        with patch.object(app, "search", return_value=[hit]), patch.object(app, "ask") as ask:
            response = post("knowledge", json=body)
            self.assertEqual(response.status_code, 201, response.text)
            kid = response.json()["id"]
            self.assertTrue(post(f"knowledge/{kid}/feedback?helpful=true").json()["ok"])
            body["answer"] = "corrected"
            self.assertEqual(post("knowledge", json=body).json()["id"], kid)
            cid = post("conversations").json()["id"]
            result = post(f"conversations/{cid}/messages", json={"message":"هل اجراء تَجريبي افتراضي؟"})
            self.assertEqual(result.json()["answer"], "corrected")
            ask.assert_not_called()
            def reuse(client):
                return client.get("/research/knowledge/reuse", params={"question":question}).json()["reused"]
            self.assertFalse(reuse(self.client_b))
            hit["citation"] = "fixture as of another day"
            self.assertTrue(reuse(self.client_a))
            hit["text"] = "changed"
            self.assertFalse(reuse(self.client_a))
            hit["text"] = "fixture"
            self.assertFalse(reuse(self.client_a))
            post("knowledge", json=body)
            self.assertTrue(post(f"knowledge/{kid}/revoke").json()["ok"])
            self.assertFalse(reuse(self.client_a))

    def test_existing_firm_database_migration_preserves_case_sessions_documents_and_membership(self):
        old_migrations = self.root / "old-migrations"
        shutil.copytree(ROOT / "migrations", old_migrations)
        # Model the actual pre-Phase-2 historical schema as a strict prefix.
        for migration in (old_migrations / "firm").glob("*.sql"):
            if int(migration.name[:4]) > 24:
                migration.unlink()
        database_root = self.root / "legacy-database"
        paths = (
            database_root / "control.sqlite3",
            database_root / "tenants",
            database_root / "corpus.sqlite3",
        )
        legacy = DatabaseRuntime(*paths, migrations_root=old_migrations)
        legacy.initialize()
        firm_id, _ = legacy.provision_firm("Fictional Legacy Firm")
        user_id = legacy.create_initial_firm_owner(
            firm_id, "Fictional Legacy Owner", "legacy-litigation@example.test", "test-hash"
        )
        context = legacy.resolve_context(user_id, firm_id)
        tenant = legacy.firm_connection(context)
        case_id = tenant.execute(
            "INSERT INTO cases(title,client,stage,firm_id,case_number,case_year,court,circuit) "
            "VALUES(?,?,?,?,?,?,?,?)",
            ("Existing synthetic matter", "Existing client", "existing phase", firm_id,
             "OLD-17", "2024", "Existing fictional court", "Existing circuit"),
        ).lastrowid
        tenant.execute("INSERT INTO members(case_id,user_id,role) VALUES(?,?,'lead')", (case_id, user_id))
        tenant.execute(
            "INSERT INTO sessions(case_id,date,note,done) VALUES(?,?,?,0)",
            (case_id, "2024-06-15", "Existing hearing note",),
        )
        tenant.execute(
            "INSERT INTO docs(case_id,name,firm_id,extraction_status) VALUES(?,?,?,'text_extracted')",
            (case_id, "existing-fictional-document.txt", firm_id),
        )
        tenant.commit()
        legacy.close_current_thread()

        upgraded = DatabaseRuntime(*paths, migrations_root=ROOT / "migrations")
        upgraded.initialize()
        upgraded_context = upgraded.resolve_context(user_id, firm_id)
        tenant = upgraded.firm_connection(upgraded_context)
        apply_profile_migrations(tenant, "firm", ROOT / "migrations")
        self.assertIn(25, {row[0] for row in tenant.execute("SELECT version FROM schema_migrations")})
        case_row = tenant.execute("SELECT * FROM cases WHERE id=?", (case_id,)).fetchone()
        session = tenant.execute("SELECT * FROM sessions WHERE case_id=?", (case_id,)).fetchone()
        self.assertEqual(case_row["title"], "Existing synthetic matter")
        self.assertEqual(case_row["case_number"], "OLD-17")
        self.assertEqual(case_row["stage"], "existing phase")
        self.assertEqual(case_row["plaintiff"], "")
        self.assertEqual(case_row["defendant"], "")
        self.assertEqual(session["date"], "2024-06-15")
        self.assertEqual(session["note"], "Existing hearing note")
        self.assertIsNone(session["litigation_stage_id"])
        self.assertEqual(session["decision"], "")
        self.assertEqual(tenant.execute("SELECT COUNT(*) FROM case_litigation_stages").fetchone()[0], 0)
        self.assertEqual(tenant.execute("SELECT COUNT(*) FROM docs WHERE case_id=?", (case_id,)).fetchone()[0], 1)
        self.assertTrue(tenant.execute(
            "SELECT 1 FROM members WHERE case_id=? AND user_id=?", (case_id, user_id)
        ).fetchone())
        upgraded.close_current_thread()

    def test_multiple_proceedings_preserve_each_stage_and_explicit_parties(self):
        first = self._create_stage("first_instance", "FI-001")
        appeal = self._create_stage("appeal", "AP-002")
        cassation = self._create_stage("cassation", "CA-003")
        additional = self._create_stage("other", "OT-004", proceeding_name="Synthetic interim proceeding")

        detail = self.client_a.get(f"/cases/{self.case_id}")
        self.assertEqual(detail.status_code, 200, detail.text)
        body = detail.json()
        self.assertEqual(body["plaintiff"], "Fictional Opposing Applicant")
        self.assertEqual(body["defendant"], "Fictional Firm Client")
        self.assertEqual(
            [stage["stage_type"] for stage in body["litigation_stages"]],
            ["first_instance", "appeal", "cassation", "other"],
        )
        self.assertEqual(
            [stage["stage_order"] for stage in body["litigation_stages"]], [1, 2, 3, 4]
        )
        self.assertEqual(
            [stage["case_number"] for stage in body["litigation_stages"]],
            ["FI-001", "AP-002", "CA-003", "OT-004"],
        )
        self.assertEqual(body["litigation_stages"][3]["proceeding_name"], "Synthetic interim proceeding")
        self.assertEqual([first["id"], appeal["id"], cassation["id"], additional["id"]],
                         [stage["id"] for stage in body["litigation_stages"]])

    def test_multiple_hearings_decisions_notes_and_newest_first_compatibly_extend_sessions_api(self):
        stage = self._create_stage("first_instance", "FI-010")
        first = self._mutate(self.client_a, "post", f"/cases/{self.case_id}/sessions", json={
            "date": "2026-03-10", "note": "First fictional hearing", "litigation_stage_id": stage["id"],
        })
        second = self._mutate(self.client_a, "post", f"/cases/{self.case_id}/sessions", json={
            "date": "2026-04-12", "note": "Second fictional hearing", "decision": "Synthetic procedural order",
            "litigation_stage_id": stage["id"],
        })
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(first.json(), {"ok": True})
        self.assertEqual(second.status_code, 200, second.text)

        sessions = self.client_a.get(f"/cases/{self.case_id}/sessions")
        self.assertEqual(sessions.status_code, 200, sessions.text)
        self.assertEqual([item["date"] for item in sessions.json()], ["2026-04-12", "2026-03-10"])
        self.assertTrue(all(item["litigation_stage_id"] == stage["id"] for item in sessions.json()))
        self.assertEqual(sessions.json()[0]["decision"], "Synthetic procedural order")
        self.assertEqual(sessions.json()[0]["note"], "Second fictional hearing")

        legacy = self._mutate(self.client_a, "post", f"/cases/{self.case_id}/sessions", json={
            "date": "2026-02-01", "note": "Unassigned historical hearing",
        })
        self.assertEqual(legacy.status_code, 200, legacy.text)
        latest = self.client_a.get(f"/cases/{self.case_id}/sessions").json()
        self.assertEqual(latest[-1]["date"], "2026-02-01")
        self.assertIsNone(latest[-1]["litigation_stage_id"])
        self.assertEqual(latest[-1]["decision"], "")

    def test_adjournment_keeps_previous_hearing_and_records_history(self):
        stage = self._create_stage("appeal", "AP-020")
        original = self._mutate(self.client_a, "post", f"/cases/{self.case_id}/sessions", json={
            "date": "2026-05-01", "note": "Initial hearing note", "decision": "Initial decision note",
            "litigation_stage_id": stage["id"],
        })
        self.assertEqual(original.status_code, 200, original.text)
        session_id = next(item["id"] for item in self.client_a.get(
            f"/cases/{self.case_id}/sessions"
        ).json() if item["date"] == "2026-05-01")
        from datetime import date, timedelta
        future = (date.today() + timedelta(days=10)).isoformat()
        denied = self._mutate(
            self.client_a, "post", f"/cases/{self.case_id}/sessions/{session_id}/adjournments",
            json={"next_date": "2000-01-01", "reason": "Past date"},
        )
        self.assertEqual(denied.status_code, 422)
        adjourned = self._mutate(
            self.client_a, "post", f"/cases/{self.case_id}/sessions/{session_id}/adjournments",
            json={"next_date": future, "reason": "Synthetic adjournment reason", "note": "Next hearing note"},
        )
        self.assertEqual(adjourned.status_code, 201, adjourned.text)
        self.assertEqual(adjourned.json()["previous_session_id"], session_id)
        self.assertNotEqual(adjourned.json()["session"]["id"], session_id)

        sessions = self.client_a.get(f"/cases/{self.case_id}/sessions").json()
        by_id = {item["id"]: item for item in sessions}
        old = by_id[session_id]
        next_hearing = by_id[adjourned.json()["session"]["id"]]
        self.assertEqual(old["date"], "2026-05-01")
        self.assertEqual(old["note"], "Initial hearing note")
        self.assertEqual(old["decision"], "Initial decision note")
        self.assertEqual(old["status"], "adjourned")
        self.assertEqual(old["adjourned_to_session_id"], next_hearing["id"])
        self.assertEqual(next_hearing["date"], future)
        self.assertEqual(next_hearing["note"], "Next hearing note")
        self.assertEqual(next_hearing["litigation_stage_id"], stage["id"])

        blocked = self._mutate(self.client_a, "patch", f"/cases/{self.case_id}/sessions/{session_id}",
                               json={"note": "Must not overwrite history"})
        self.assertEqual(blocked.status_code, 409)
        query = "/api/schedule?start=2026-05-01&end=2026-05-01&activity_types=hearing"
        active = self.client_a.get(query).json()["items"]
        self.assertNotIn(session_id, [row["id"] for row in active])
        past = self.client_a.get(query + "&status=adjourned").json()["items"]
        self.assertIn(session_id, [row["id"] for row in past])
        moved = self.client_a.get(f"/api/schedule?start={future}&end={future}&activity_types=hearing")
        self.assertIn(next_hearing["id"], [row["id"] for row in moved.json()["items"]])

        history = self.client_a.get(f"/cases/{self.case_id}/sessions/{session_id}/history")
        self.assertEqual(history.status_code, 200, history.text)
        self.assertEqual(history.json()["events"][0]["event_type"], "adjourned")
        self.assertEqual(history.json()["events"][0]["reason"], "Synthetic adjournment reason")
        self.assertEqual(history.json()["events"][0]["related_session_id"], next_hearing["id"])
        tenant = self.runtime.firm_connection(self.runtime.resolve_context(self.user_a, self.firm_a))
        with self.assertRaisesRegex(Exception, "hearing history is immutable"):
            tenant.execute(
                "UPDATE case_hearing_history SET reason='changed' WHERE session_id=?", (session_id,)
            )
        tenant.rollback()

    def test_stage_and_hearing_access_obey_case_membership_and_tenant_scope(self):
        stage = self._create_stage("first_instance", "FI-030")
        outsider_id = self.runtime.create_global_identity(
            "Fictional Case Outsider", "litigation-outsider@example.test", app.hash_pw("Litigation-Outsider-2026!")
        )
        self.runtime.create_firm_membership(outsider_id, self.firm_a, "lawyer")
        outsider = TestClient(app.app)
        try:
            self._login(outsider, "litigation-outsider@example.test", "Litigation-Outsider-2026!")
            hidden = outsider.get(f"/cases/{self.case_id}/litigation-stages")
            self.assertEqual(hidden.status_code, 404, hidden.text)
            denied = self._mutate(
                outsider, "post", f"/cases/{self.case_id}/litigation-stages", json={"stage_type": "appeal"}
            )
            self.assertEqual(denied.status_code, 404, denied.text)
        finally:
            outsider.close()

        cross_tenant = self.client_b.get(f"/cases/{self.case_id}/litigation-stages")
        self.assertEqual(cross_tenant.status_code, 404, cross_tenant.text)
        denied_hearing = self._mutate(
            self.client_b, "post", f"/cases/{self.case_id}/sessions", json={
                "date": "2026-07-01", "note": "Cross-tenant attempt", "litigation_stage_id": stage["id"],
            }
        )
        self.assertEqual(denied_hearing.status_code, 404, denied_hearing.text)

    def test_case_deletion_cascades_hearing_history_after_case_audit_snapshot(self):
        stage = self._create_stage("first_instance", "FI-040")
        self._mutate(self.client_a, "post", f"/cases/{self.case_id}/sessions", json={
            "date": "2026-07-01", "note": "Fictional retained hearing", "litigation_stage_id": stage["id"],
        })
        deleted = self._mutate(self.client_a, "delete", f"/cases/{self.case_id}")
        self.assertEqual(deleted.status_code, 200, deleted.text)
        tenant = self.runtime.firm_connection(self.runtime.resolve_context(self.user_a, self.firm_a))
        self.assertEqual(tenant.execute(
            "SELECT COUNT(*) FROM case_litigation_stages WHERE case_id=?", (self.case_id,)
        ).fetchone()[0], 0)
        self.assertEqual(tenant.execute(
            "SELECT COUNT(*) FROM case_hearing_history WHERE case_id=?", (self.case_id,)
        ).fetchone()[0], 0)
        audit = tenant.execute(
            "SELECT related_counts_json FROM case_deletion_audit WHERE case_id=?", (self.case_id,)
        ).fetchone()
        self.assertIsNotNone(audit)

    def test_schedule_rejects_foreign_references(self):
        path = f"/cases/{self.case_id}"
        meeting = self._mutate(self.client_a, "post", path + "/meetings", json={
            "title":"Fixture", "starts_at":"2026-01-01T08:00", "ends_at":"2026-01-01T09:00"})
        url = path + "/meetings/" + str(meeting.json()["id"])
        for changes in ({"assignee":self.user_b}, {"starts_at":None}):
            self.assertEqual(self._mutate(self.client_a, "patch", url, json=changes).status_code,422)
        task = self._mutate(self.client_a, "post", path + "/tasks", json={"title":"Fixture"}).json()
        prep = path + "/schedule-preparation/task/" + str(task["id"])
        self.assertEqual(self._mutate(self.client_a,"put",prep,json={"contact_ids":[999]}).status_code,404)

    def test_calendar_preview_counts_authorized_rows_and_expands_beyond_one_page(self):
        db = self.runtime.firm_connection(self.runtime.resolve_context(self.user_a, self.firm_a))
        db.executemany("INSERT INTO tasks(case_id,title,due) VALUES(?,?,'2030-01-06')",
                       [(self.case_id, f"Review {n}") for n in range(503)])
        db.commit()
        query = "/api/schedule?start=2030-01-06&end=2030-01-06&activity_types=task&limit=500"
        preview = self.client_a.get(query + "&month_preview=true").json()
        self.assertEqual(preview["total"], 503)
        self.assertEqual([r["day_count"] for r in preview["items"]], [503, 503])
        self.assertEqual(self.client_b.get(query + "&month_preview=true").json()["total"], 0)
        self.assertEqual(self.client_a.get(query + "&month_preview=true&offset=1").status_code, 422)
        rows = self.client_a.get(query).json()["items"] + self.client_a.get(query + "&offset=500").json()["items"]
        self.assertEqual([r["title"] for r in rows], [f"Review {n}" for n in reversed(range(503))])
        self.assertEqual(self.client_a.get(query + "&offset=600").json()["total"], 503)
        self.assertEqual([r["id"] for r in rows[:2]], [r["id"] for r in preview["items"]])
        self.assertNotIn("page_total", rows[0])

    def test_complete_private_schedule_export(self):
        import csv
        from io import StringIO
        c = self.runtime.firm_connection(self.runtime.resolve_context(self.user_a, self.firm_a))
        c.executemany("INSERT INTO tasks(case_id,title,due) VALUES(?,?,'2026-08-01')",
                      [(self.case_id, f"=fixture{i}") for i in range(501)])
        c.execute("INSERT INTO schedule_meetings(case_id,created_by,title,starts_at,ends_at,notes) "
                  "VALUES(?,?,'Fixture','2026-08-31T18:00','2026-08-31T19:00','PRIVATE meeting')",
                  (self.case_id, self.user_a))
        c.commit()
        path = f"/api/schedule/export.csv?start=2026-08-01&end=2026-08-31&case_ids={self.case_id}&activity_types=meeting&activity_types=task"
        response = self.client_a.get(path)
        self.assertEqual(response.status_code, 200, response.text[:100])
        rows = list(csv.DictReader(StringIO(response.text)))
        self.assertEqual(len(rows), 502)
        self.assertNotIn("PRIVATE", response.text)
        self.assertTrue(rows[-1]["title"].startswith("'="))
        self.assertEqual(self.client_b.get(path).status_code, 404)

    def test_schedule_filters_preferences_views_and_preparation_privacy(self):
        self._mutate(self.client_a, "post", f"/cases/{self.case_id}/tasks", json={"title":"Synthetic task", "due":"2026-08-10"})
        self._mutate(self.client_a, "post", f"/cases/{self.case_id}/sessions", json={"date":"2026-08-11", "note":"Official hearing note"})
        schedule = self.client_a.get("/api/schedule?start=2026-08-01&end=2026-08-31&case_ids=" + str(self.case_id))
        self.assertEqual(schedule.status_code, 200, schedule.text)
        self.assertEqual([x["activity_date"] for x in schedule.json()["items"]], ["2026-08-11", "2026-08-10"])
        self.assertLessEqual(len(self.client_a.get("/api/schedule?start=2026-08-01&end=2026-08-31&limit=1").json()["items"]),1)
        pref = self._mutate(self.client_a,"put","/api/schedule/preferences",json={"preferred_view":"list","density":"compact","font_size":18,"sidebar_expanded":False})
        self.assertEqual(pref.json()["sidebar_expanded"],0)
        saved = self._mutate(self.client_a,"post","/api/schedule/views",json={"name":"Synthetic August","filters":{"start":"2026-08-01","end":"2026-08-31"},"pinned":True})
        self.assertEqual(saved.status_code,201,saved.text)
        self.assertEqual(self._mutate(self.client_a,"put",f"/api/schedule/views/{saved.json()['id']}",json={"name":"Synthetic August Updated","filters":{},"pinned":False}).status_code,200)
        task_id = schedule.json()["items"][1]["id"]
        prep = self._mutate(self.client_a,"put",f"/cases/{self.case_id}/schedule-preparation/task/{task_id}",json={"personal_notes":"PRIVATE synthetic note","shared_notes":"Shared synthetic prep","checklist":[{"text":"Review fictional exhibit","done":False}]})
        self.assertEqual(prep.status_code,200,prep.text)
        self.assertNotIn("PRIVATE synthetic note", self.client_a.get("/api/schedule?start=2026-08-01&end=2026-08-31").text)
        outsider_id = self.runtime.create_global_identity("Synthetic outsider","schedule-outsider@example.test",app.hash_pw("Schedule-Outsider-2026!"))
        self.runtime.create_firm_membership(outsider_id,self.firm_a,"lawyer")
        outsider=TestClient(app.app)
        try:
            self._login(outsider,"schedule-outsider@example.test","Schedule-Outsider-2026!")
            self.assertEqual(outsider.get(f"/cases/{self.case_id}/schedule-preparation/task/{task_id}").status_code,404)
        finally: outsider.close()

    def test_preparation_rejects_cross_case_or_cross_firm_document_links(self):
        response=self._mutate(self.client_a,"post",f"/cases/{self.case_id}/docs",json={"name":"fictional.txt","text":"Fictional document body"})
        self.assertIn(response.status_code,(200,201),response.text)
        doc_id=response.json().get("id") or response.json().get("document_id")
        task=self._mutate(self.client_a,"post",f"/cases/{self.case_id}/tasks",json={"title":"Synthetic task"}).json()
        result=self._mutate(self.client_b,"put",f"/cases/{self.case_id}/schedule-preparation/task/{task.get('id',1)}",json={"document_ids":[doc_id]})
        self.assertEqual(result.status_code,404)

    def test_meeting_contact_followup_and_print_export_contracts(self):
        meeting=self._mutate(self.client_a,"post",f"/cases/{self.case_id}/meetings",json={"title":"Synthetic client meeting","starts_at":"2026-09-01T10:00:00Z","ends_at":"2026-09-01T11:00:00Z","priority":"high"})
        self.assertEqual(meeting.status_code,201,meeting.text)
        mid=meeting.json()["id"]
        self.assertEqual(self.client_a.get(f"/cases/{self.case_id}/meetings").status_code,200)
        self.assertEqual(self._mutate(self.client_a,"patch",f"/cases/{self.case_id}/meetings/{mid}",json={"status":"completed"}).status_code,200)
        contact=self._mutate(self.client_a,"post",f"/cases/{self.case_id}/schedule-contacts",json={"name":"Synthetic witness"})
        self.assertEqual(contact.status_code,201,contact.text)
        self.assertEqual(self.client_a.get(f"/cases/{self.case_id}/schedule-contacts").status_code,200)
        task=self._mutate(self.client_a,"post",f"/cases/{self.case_id}/tasks",json={"title":"Follow up","due":"2026-09-02","follow_up_of_type":"meeting","follow_up_of_id":mid})
        self.assertEqual(task.status_code,200,task.text)
        csv_response=self.client_a.get("/api/schedule/export.csv?start=2026-09-01&end=2026-09-30&activity_types=meeting")
        self.assertEqual(csv_response.status_code,200,csv_response.text)
        sheet=self.client_a.get("/api/hearings/print.html?start=2026-09-01&end=2026-09-30")
        self.assertEqual(sheet.status_code,200,sheet.text); self.assertIn("dir='rtl'",sheet.text); self.assertIn("A4 landscape",sheet.text)
        self.assertEqual(self._mutate(self.client_a,"delete",f"/cases/{self.case_id}/schedule-contacts/{contact.json()['id']}").status_code,200)
        self.assertEqual(self._mutate(self.client_a,"delete",f"/cases/{self.case_id}/meetings/{mid}").status_code,200)


if __name__ == "__main__":
    unittest.main()
