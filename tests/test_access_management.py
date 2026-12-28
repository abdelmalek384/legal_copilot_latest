"""Isolated fictional office acceptance for R11."""
import json
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
import access_policy
import app
from tests import test_litigation_workflow as fixtures
from tools.audit_route_auth import audit_sources, default_sources
from tools.reminder_service import _still_authorized, _events_for_recipients, _active_recipients


class AccessTests(unittest.TestCase):
    setUp = fixtures.LitigationWorkflowTests.setUp
    tearDown = fixtures.LitigationWorkflowTests.tearDown
    _login = fixtures.LitigationWorkflowTests._login
    _mutate = staticmethod(fixtures.LitigationWorkflowTests._mutate)

    def member(self, role="lawyer"):
        email = role + "@example.test"
        uid = self.runtime.create_global_identity("Fixture", email, app.hash_pw(self.password_a))
        self.runtime.create_firm_membership(uid, self.firm_a, role)
        client = TestClient(app.app)
        self.addCleanup(client.close)
        self._login(client, email, self.password_a)
        self.db = self.runtime.firm_connection(self.runtime.resolve_context(self.user_a, self.firm_a))
        return uid, client

    def assign(self, uid, case, role="associate"):
        r = self._mutate(self.client_a, "post", f"/cases/{case}/members", json=dict(user_id=uid, role=role))
        self.assertEqual(r.status_code, 200, r.text)

    def save(self, uid, actions, version=0, **options):
        return self._mutate(self.client_a, "put", f"/admin/access/{uid}",
                            json=dict(expected_version=version, actions=actions, **options))

    def test_desktop_creation_is_new_identity_only_and_audited(self):
        body = dict(name="Example Member", email="local@example.test",
                    role="junior", password=self.password_b)

        def create(client, **change):
            return self._mutate(client, "post", "/users", json=body | change)

        self.assertEqual(create(self.client_a).status_code, 410)
        _, member = self.member()
        with patch.object(app, "_desktop_office", True), patch.object(
            app.app.state, "desktop_server", object(), create=True
        ):
            self.assertEqual(create(member).status_code, 403)
            self.assertEqual(create(self.client_a, role="admin").status_code, 422)
            self.assertEqual(create(self.client_a, password="weak").status_code, 422)
            self.assertEqual(create(self.client_a, email="Litigation-B@example.test").status_code, 409)
            result = create(self.client_a)
            self.assertEqual(result.status_code, 200, result.text)
            uid = result.json()["id"]
            self.assertEqual(create(self.client_b).status_code, 409)
            c = self.runtime.control_connection()
            memberships = c.execute(
                "SELECT firm_id,firm_role,requires_access_policy FROM firm_memberships WHERE user_id=?",
                (uid,),
            ).fetchall()
            self.assertEqual([tuple(row) for row in memberships], [(self.firm_a, "junior", 1)])
            event = c.execute(
                "SELECT detail_json FROM platform_security_events WHERE actor_user_id=? "
                "AND target_user_id=? AND firm_id=? AND event_type='membership_created'",
                (self.user_a, uid, self.firm_a),
            ).fetchone()
            self.assertEqual(json.loads(event[0]), {"method": "local_desktop", "firm_role": "junior"})
            self.assertNotIn(self.password_b, result.text)

    def test_guided_support_access_and_reassignment(self):
        with patch.object(app, "_desktop_office", True), patch.object(
            app.app.state, "desktop_server", object(), create=True
        ):
            created = self._mutate(self.client_a, "post", "/users", json=dict(
                name="Office support", email="support@example.test", role="junior", password=self.password_b))
        self.assertEqual(created.status_code, 200, created.text)
        uid = created.json()["id"]
        self.assign(uid, self.case_id, "junior")
        path = f"/admin/access/{uid}"
        state = self.client_a.get(path).json()
        self.assertFalse(state["effective_case_ids"])
        actions = ["cases.view", "clients.view", "tasks.view", "schedule.view",
                   "tasks.create", "tasks.edit", "schedule.create", "schedule.edit"]
        data = dict(expected_version=state["version"], scope="selected", case_ids=[self.case_id], actions=actions)
        preview = self._mutate(self.client_a, "post", path + "/preview", json=data)
        self.assertEqual(preview.status_code, 200, preview.text)
        self.assertEqual(preview.json()["effective_case_ids"], [self.case_id])
        self.assertEqual(self.client_a.get(path).json()["actions"], [])
        result = self._mutate(self.client_a, "put", path, json=data)
        self.assertEqual(result.status_code, 200, result.text)
        task = self._mutate(self.client_a, "post", f"/cases/{self.case_id}/tasks",
                            json=dict(title="Prepare calendar", assignee=uid))
        self.assertEqual(task.status_code, 200, task.text)
        with TestClient(app.app) as client:
            self._login(client, "support@example.test", self.password_b)
            self.assertEqual(client.get("/documents/library").status_code, 403)
            self.assertEqual(client.get("/cases/search", params={"member": self.user_a}).status_code, 403)
            self.assertEqual(client.get("/cases/search", params={"member": uid}).json()["total"], 1)
            other = self._mutate(self.client_a, "post", "/cases", json={"title": "Next"}).json()["id"]
            self.assign(uid, other, "junior")
            change = self.save(uid, actions, version=self.client_a.get(path).json()["version"], case_ids=[other])
            self.assertEqual(change.status_code, 200, change.text)
            self.assertEqual(client.get(f"/cases/{self.case_id}").status_code, 404)
            self.assertEqual(client.get(f"/cases/{other}").status_code, 200)
            self.assertEqual(self.save(uid, [], version=change.json()["version"]).status_code, 200)
            self.assertEqual(client.get("/cases/search").status_code, 403)

    def test_route_inventory(self):
        routes = audit_sources(default_sources())["routes"]
        self.assertEqual({r["handler"] for r in routes if r["authentication"] == "Depends(user)"},
                         set(access_policy.ROUTES))

    def test_selected_membership_filters_and_cached_session_revocation(self):
        uid, client = self.member()
        other = self._mutate(self.client_a, "post", "/cases", json={"title":"Hidden fixture"}).json()["id"]
        self.assign(uid, self.case_id, "lead")
        self.assign(uid, other)
        self.assertEqual(len(client.get("/cases").json()), 2)
        self.db.execute("INSERT INTO fees(case_id,amount) VALUES(?,17)", (self.case_id,))
        self.db.execute("INSERT INTO tasks(case_id,title,status) VALUES(?,'private','open')", (self.case_id,))
        self.db.commit()
        client_id = self.client_a.get(f"/cases/{self.case_id}").json()["client_id"]
        state = self.save(uid, ["cases.view", "clients.view"], client_ids=[client_id])
        self.assertEqual(state.status_code, 200, state.text)
        self.assertEqual(state.json()["effective_case_ids"], [self.case_id])
        self.assertEqual(client.get("/cases/search").json()["total"], 1)
        self.assertEqual(client.get("/cases").json()[0]["open_tasks"], 0)
        self.assertEqual(client.get(f"/cases/{other}").status_code, 404)
        detail = client.get(f"/cases/{self.case_id}").json()
        for field in ("fees", "tasks", "events"):
            self.assertEqual(detail[field], [])
        for path in ("/documents/search", "/research/conversations", "/invoices",
                     "/api/schedule/export.csv", f"/cases/{self.case_id}/docs/1/original",
                     f"/cases/{self.case_id}/docs/1/original/preview", "/documents/library"):
            self.assertEqual(client.get(path).status_code, 403, path)
        self.assertEqual(self._mutate(client, "post", "/ask", json={"q":"fixture"}).status_code, 403)
        self.assertEqual(self.save(uid, [], 1).status_code, 200)
        self.assertEqual(client.get("/cases").status_code, 403)
        self.assertEqual(client.get("/access/me").json()["actions"], [])
        self.assertEqual(self.save(uid, ["cases.view"], 1).status_code, 409)
        history = self.client_a.get(f"/admin/access/{uid}/history").json()
        self.assertEqual(json.loads(history[0]["before_json"])["version"], 1)
        self.assertEqual(history[0]["actor"], self.user_a)
        self.assertNotIn("Hidden fixture", str(history))

    def test_admin_only_no_cross_tenant_no_delegation_or_implicit_membership(self):
        uid, junior = self.member("junior")
        path = f"/admin/access/{uid}"
        self.assertEqual(self.client_b.get(path).status_code, 404)
        self.assertEqual(junior.get(path).status_code, 403)
        self.assertEqual(self._mutate(junior,"put",path,json={"expected_version":0}).status_code,403)
        self.assertEqual(self.save(self.user_a, []).status_code, 403)
        self.assertEqual(self.save(self.user_b, []).status_code, 404)
        for invalid in ("admin","confidential","research.approve","cases.view"):
            self.assertEqual(self.save(uid, ["cases.view",invalid]).status_code, 422)
        preview = self._mutate(self.client_a, "post", path+"/preview",
                               json={"scope":"all","actions":["cases.view"],"expected_version":0})
        self.assertEqual(preview.status_code,200,preview.text)
        self.assertEqual(preview.json()["version"],1)
        self.assertEqual(self.client_a.get(path).json()["version"],0)
        self.assertEqual(self.client_a.get(path+"/history").json(),[])
        self.assertEqual(self.save(uid, [], scope="all").status_code, 422)
        self.assertEqual(self.save(uid, [], scope="assigned", confirm_broad=True, case_ids=[1]).status_code, 422)
        self.assertEqual(self.save(uid, ["cases.view"], case_ids=[self.case_id]).json()["effective_case_ids"], [])
        self.assertEqual(junior.get(f"/cases/{self.case_id}").status_code, 404)
        self.assign(uid,self.case_id)
        self.assertEqual(junior.get(f"/cases/{self.case_id}").status_code,200)
        self.assertEqual(self._mutate(junior,"post",f"/cases/{self.case_id}/members",
                                     json=dict(user_id=uid,role="lead")).status_code,403)
        self.assertEqual(self._mutate(self.client_a,"put",f"/users/{self.user_a}/role",
                                     json={"role":"junior"}).status_code,422)

    def test_audit_rollback_and_default_denial(self):
        uid, client = self.member()
        control = self.runtime.control_connection()
        control.execute("UPDATE firm_memberships SET requires_access_policy=1 WHERE user_id=?", (uid,))
        control.commit()
        self.assertEqual(client.get("/cases").status_code,403)
        with patch.object(access_policy, "audit", side_effect=app.sqlite3.OperationalError("fixture")):
            self.assertEqual(self.save(uid, ["cases.view"], case_ids=[self.case_id]).status_code,503)
        self.assertEqual(client.get("/access/me").json()["version"],0)
        self.assertEqual(client.get("/cases").status_code,403)

    def test_reminder_delivery_rechecks_scope(self):
        uid, client = self.member()
        self.assign(uid,self.case_id)
        tid = self.db.execute("INSERT INTO tasks(case_id,title,assignee,due,status) VALUES(?,'fixture',?,'2026-12-23','open')",
                              (self.case_id, uid)).lastrowid
        self.db.commit()
        control = self.runtime.control_connection()
        delivery = dict(event_type="task", event_id=tid, recipient_user_id=uid, due_date="2026-12-23")
        self.assertEqual(self.save(uid, ["cases.view","tasks.view"],scope="assigned",confirm_broad=True).status_code,200)
        recipients = _active_recipients(control,self.firm_a)
        self.assertIn(uid,_events_for_recipients(self.db,recipients))
        self.assertEqual(self.save(uid, ["cases.view"],1,case_ids=[self.case_id]).status_code,200)
        self.assertNotIn(uid,_events_for_recipients(self.db,recipients))
        self.assertEqual(_still_authorized(self.db,control,self.firm_a,delivery)[1],"recipient_not_authorized")

    def test_client_snapshot_future_and_research_history(self):
        uid, client = self.member()
        self.assign(uid, self.case_id)
        client_id = self.client_a.get(f"/cases/{self.case_id}").json()["client_id"]
        actions = ["cases.view", "documents.view", "research.view", "research.create", "research.ai"]
        self.assertEqual(self.save(uid, actions, client_ids=[client_id]).status_code, 200)
        new = self._mutate(self.client_a, "post", "/cases",
                           json={"title":"Future fixture","client_id":client_id}).json()["id"]
        self.assign(uid, new)
        self.assertEqual(client.get(f"/cases/{new}").status_code, 404)
        self.assertEqual(self.save(uid, actions, 1, client_ids=[client_id],
                                   include_future=True, confirm_broad=True).status_code, 200)
        self.assertEqual(client.get(f"/cases/{new}").status_code, 200)
        cid = self._mutate(client, "post", "/research/conversations").json()["id"]
        url = f"/research/conversations/{cid}"
        with patch.object(app, "ask", return_value={"answer":"Fictional", "sources":[]}):
            sent = self._mutate(client, "post", url+"/messages",json={
                "message":"private title", "case_id":new, "scope":"firm_documents"})
            self.assertEqual(sent.status_code, 200, sent.text)
        self.assertEqual(len(client.get("/research/conversations").json()),1)
        self.assertEqual(self.save(uid, actions, 2, case_ids=[self.case_id]).status_code, 200)
        self.assertEqual(client.get(url).status_code, 404)
        self.assertEqual(client.get("/research/conversations").json(), [])
        self.assertEqual(client.get("/research/knowledge/reuse", params={
            "question":"fixture","case_id":new,"scope":"firm_documents"}).status_code,404)
        self.assertEqual(client.get("/documents/search",params={"case_id":new}).status_code,404)

    def test_backup_restore_preserves_policy_and_audit(self):
        from database_backup import create_backup_bundle, restore_backup_bundle
        from database_runtime import DatabaseRuntime
        uid, client = self.member()
        self.assign(uid,self.case_id)
        self.assertEqual(self.save(uid, ["cases.view"],case_ids=[self.case_id]).status_code,200)
        cipher = app.Fernet(app.Fernet.generate_key())
        bundle = create_backup_bundle(self.runtime, cipher, self.root/"backups", quiesced=True)
        paths = restore_backup_bundle(bundle, cipher, self.root/"restored")
        runtime = DatabaseRuntime(paths["control_plane"], paths["tenant_root"], paths["legal_corpus"])
        self.addCleanup(runtime.close_current_thread)
        runtime.initialize()
        c = runtime.firm_connection(runtime.resolve_context(uid, self.firm_a))
        self.assertEqual(access_policy.describe(c,uid,self.firm_a)["effective_case_ids"],[self.case_id])
        self.assertEqual(c.execute("SELECT count(*) FROM access_audit").fetchone()[0],2)
        with self.assertRaises(app.sqlite3.IntegrityError):
            c.execute("DELETE FROM access_audit")
        c.rollback()

    def test_admin_limits_confidential_and_last_manager(self):
        uid, admin = self.member("admin")
        item = self._mutate(self.client_a,"post","/documents/library",json={
            "location":"confidential","category":"contract","name":"Private","text":"Fictional"}).json()
        path = "/documents/library/" + str(item["id"])
        self.assertEqual(admin.get(path).status_code,200)
        limits = {"administration":False,"confidential":False,"expected_version":0}
        own = f"/admin/access/{self.user_a}/limits"
        other = f"/admin/access/{uid}/limits"
        self.assertEqual(self._mutate(self.client_a,"put",own,json=limits).status_code,403)
        saved = self._mutate(self.client_a,"put",other,json=limits)
        self.assertEqual(saved.status_code,200,saved.text)
        self.assertFalse(admin.get("/access/me").json()["confidential"])
        self.assertEqual(admin.get(path).status_code,404)
        self.assertEqual(admin.get("/documents/library").json()["items"],[])
        self.assertEqual(admin.get("/admin/access/catalog").status_code,403)
        self.assertEqual(self._mutate(admin,"put",own,json=limits).status_code,403)
        self.assertEqual(self._mutate(admin,"put",f"/users/{self.user_a}/role",
                                     json={"role":"lawyer"}).status_code,403)
        self.assertEqual(self.client_a.get(path).status_code,200)
        self.assertEqual(self._mutate(self.client_a,"put",other,json=dict(
            limits, expected_version=1,confirm_broad=True,confidential=True)).status_code,200)
        self.assertEqual(admin.get(path).status_code,200)
        self.assertEqual(admin.get("/admin/access/catalog").status_code,403)

    def test_grants_do_not_override_lead_or_assignment_or_export(self):
        uid, client = self.member()
        self.assign(uid, self.case_id)
        actions = ["cases.view","cases.edit","tasks.view","tasks.create","schedule.view",
                   "documents.view","finance.view","finance.create","research.view"]
        self.assertEqual(self.save(uid,actions,scope="all",confirm_broad=True).status_code,200)
        base = f"/cases/{self.case_id}"
        task = {"title":"Fixture"}
        self.assertEqual(self._mutate(client,"post",base+"/tasks",json=task).status_code,200)
        self.assertEqual(self._mutate(client,"post",base+"/tasks",json=task|{"assignee":uid}).status_code,403)
        self.assertEqual(self._mutate(client,"patch",base,json={"stage":"fixture"}).status_code,404)
        self.assertEqual(self._mutate(client,"post",base+"/fees",json={"title":"fee","amount":2,"paid":0}).status_code,404)
        self.assertEqual(client.get("/api/schedule/export.csv?start=2026-12-01&end=2026-12-23").status_code,403)
        self.assertEqual(client.get(base+"/docs/1/original").status_code,403)
        self.assertEqual(client.get(base+"/docs/1/original/preview").status_code,403)
        self.assertEqual(self._mutate(client,"post","/ask",json={"q":"fixture"}).status_code,403)
        self.assign(uid,self.case_id,"lead")
        self.assertEqual(self._mutate(client,"patch",base,json={"stage":"fixture"}).status_code,200)
        self.assertEqual(self.save(uid,actions+["tasks.assign","export"],1,
                                   scope="assigned",confirm_broad=True).status_code,200)
        self.assertEqual(self._mutate(client,"post",base+"/tasks",json=task|{"assignee":uid}).status_code,200)
        self.assertEqual(client.get("/api/schedule/export.csv?start=2026-12-01&end=2026-12-23").status_code,200)
