"""Local-only acceptance entry point. No hosted deployment configuration is consumed."""
import os
import sys
from pathlib import Path


def isolated_environment():
    if os.environ.get("COPILOT_ENV", "development").lower().strip() != "development" or os.getenv("COPILOT_DB"):
        raise SystemExit("Hosted configuration is not accepted by the standalone test edition")
    os.umask(0o077)
    restriction = os.getenv("LLM_FIRM_DATA_PROCESSING_APPROVED")
    for name in list(os.environ):
        if name.startswith(("COPILOT_", "LLM_", "REMINDER_", "IDENTITY_", "MFA_")) or name in {
            "BACKUP_KEY", "ADMIN_TOKEN", "RESEARCH_CONFIG_ENCRYPTION_KEY", "ALLOW_UNLINKED_LEGACY_LAW_SEARCH"
        }:
            del os.environ[name]
    if restriction is not None and restriction.strip() != "1":
        os.environ["LLM_FIRM_DATA_PROCESSING_APPROVED"] = "0"
    os.environ.update(COPILOT_ALLOWED_HOSTS="127.0.0.1", COPILOT_ENV="development")


def smoke(live=False):
    import tempfile
    import io
    import json
    from zoneinfo import ZoneInfo
    from docx import Document
    from fastapi.testclient import TestClient
    from desktop_setup import initialize, backup, recover, configure
    from desktop_browser import PAGE
    with tempfile.TemporaryDirectory() as folder:
        base = Path(folder).resolve()
        root = base / "office"
        phrase = "Test-Recovery-Only-123!"
        password = "Test-Office-Only-123!"
        email = "owner@example.test"
        initialize(root, "Fixture", "Owner", email, password, phrase)
        from desktop_upgrade import office_lock, upgrade_office
        with office_lock(root):
            upgrade_office(root, phrase)
        if live:
            from desktop_setup import launch
            from urllib.request import ProxyHandler, build_opener
            checked = []
            def check(url, server):
                try:
                    with build_opener(ProxyHandler({})).open(url, timeout=10) as response:
                        checked.append(response.status == 200 and b"<html" in response.read().lower())
                finally:
                    server.should_exit = True
            launch(root, phrase, on_ready=check)
            if checked != [True]:
                raise RuntimeError("Loopback server check failed")
        configure(root, phrase)
        import app
        with TestClient(app.app, base_url="http://127.0.0.1") as client:
            client.get("/").raise_for_status()
            client.post("/login", json=dict(email=email, password=password)).raise_for_status()
            headers = {"X-CSRF-Token":client.cookies["lc_csrf"]}
            cid = client.post("/research/conversations", headers=headers).json()["id"]
            reply = client.post(f"/research/conversations/{cid}/messages", headers=headers,
                                json={"message":"ما هو رقم الطلب التجريبي؟"})
            reply.raise_for_status()
            if not reply.json().get("abstained"):
                raise RuntimeError("Expected abstention with no sources")
            doc = Document()
            doc.add_paragraph("Fictional standalone office document")
            buf = io.BytesIO()
            doc.save(buf)
            result = client.post("/documents/library/upload?location=confidential&category=contract",
                                 files={"file":("sample.docx",buf.getvalue())}, headers=headers)
            if result.is_error:
                app.extract("sample.docx", buf.getvalue())
                raise RuntimeError(result.text[:400])
            result.raise_for_status()
            original = "/documents/library/" + str(result.json()["id"]) + "/original"
            if client.get(original).content != buf.getvalue():
                raise RuntimeError("Original bytes differ")
            if client.get("/admin/research-config").json()["provider"] != "offline":
                raise RuntimeError("Unexpected provider")
        bundle = backup(root, base / "bundles", phrase)
        recover(bundle, root / "recovery.lck", phrase, base / "restored")
        if not PAGE or not ZoneInfo("Africa/Cairo"):
            raise RuntimeError("Missing runtime resource")
        print(json.dumps({"standalone":"passed","frozen":bool(getattr(sys,"frozen",False)),
                          "python":sys.version.split()[0]}))


if __name__ == "__main__":
    isolated_environment()
    if sys.argv[1:] in (["--self-test"], ["--live-test"]):
        smoke(sys.argv[1] == "--live-test")
    else:
        from desktop_setup import main, notify
        try:
            main()
        except Exception:
            notify("تعذر فتح التطبيق أو المتصفح. تحقق من التثبيت والمتصفح الافتراضي.\nStartup failed. Check the installation and default browser.")
            raise
