"""One-time loopback bootstrap for the desktop preview, before a firm login exists."""
import hmac
from contextlib import ExitStack
from desktop_upgrade import office_lock, upgrade_office
from http.server import BaseHTTPRequestHandler
from socketserver import TCPServer
import json
import os
from pathlib import Path
import secrets
import time
import webbrowser

from desktop_setup import initialize, unlock, backup, recover

import desktop_profile

BASE = Path(__file__).resolve().parent
PAGE = (BASE / "desktop_wizard.html").read_text(encoding="utf-8").replace(
    "ICON_DATA", (BASE / "static/apple-touch-icon.png.b64").read_text().strip())


def default_root():
    return Path.home() / "LegalCopilotPreview"


def local_path(value):
    path = Path(value)
    if not path.is_absolute() or value.startswith(("//", "\\\\")) or ".." in path.parts:
        raise ValueError("Choose an absolute local path")
    if any(p.is_symlink() or p.is_junction() for p in (path, *path.parents)):
        raise ValueError("Linked paths are not supported")
    return path


def execute(fields, lease):
    phrase = fields["phrase"]
    action = fields["action"]
    root = local_path(fields.get("root") or str(default_root()))
    if action == "new":
        if phrase != fields["confirm"]:
            raise ValueError("Recovery phrases differ")
        initialize(root, fields["firm"], fields["owner"], fields["email"], fields["password"], phrase)
    elif action == "backup":
        destination = root.parent / ("Backup-" + secrets.token_hex(8))
        with office_lock(root):
            bundle = backup(root, destination, phrase)
        return None, "تم التحقق من النسخة • Backup verified. Restart the app / أعد تشغيل التطبيق\n" + str(bundle)
    elif action == "restore":
        root = default_root().parent / ("Restored-" + secrets.token_hex(8))
        recover(local_path(fields["bundle"]), local_path(fields["vault"]), phrase, root)
    elif action != "open":
        raise ValueError("Unknown action")
    unlock(root / "recovery.lck", phrase)
    for name in ("control_plane.sqlite3", "legal_corpus.sqlite3", "tenants", "objects"):
        item = local_path(str(root / name))
        if not item.exists():
            raise ValueError("Incomplete installation")
    lease.enter_context(office_lock(root))
    snapshot = upgrade_office(root, phrase)
    message = "جارٍ فتح المكتب • Opening office\n" + str(root / "recovery.lck")
    if snapshot:
        message += " — نسخة ما قبل التحديث • Pre-upgrade backup " + str(snapshot)
    return (root, phrase), message


class SetupHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, code, text, nonce=None):
        data = text.encode()
        self.send_response(code)
        self.send_header("Content-Type", ("text/html" if nonce else "text/plain") + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'; "
                         "img-src data:; base-uri 'none'; form-action 'none'; connect-src 'self'; "
                         f"style-src 'unsafe-inline'; script-src 'nonce-{nonce}'")
        self.end_headers()
        self.wfile.write(data)

    def valid_host(self):
        return not self.server.done and self.path == "/" and self.headers.get_all("Host") == [self.server.authority]

    def do_GET(self):
        if not self.valid_host():
            return self.reply(403, "")
        nonce = secrets.token_hex(16)
        self.reply(200, PAGE.replace("NONCE", nonce).replace("MODE", self.server.mode).replace("LANGUAGE", self.server.language), nonce)

    def do_POST(self):
        if (not self.valid_host() or self.headers.get("Origin") != "http://" + self.server.authority
                or self.headers.get("Content-Type") != "application/json"
                or not hmac.compare_digest(self.headers.get("X-Setup", "").encode(), self.server.token.encode())):
            return self.reply(403, "")
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 16384 or self.headers.get("Transfer-Encoding"):
                return self.reply(413, "")
            fields = json.loads(self.rfile.read(size))
            if not isinstance(fields, dict) or not all(isinstance(v, str) for v in fields.values()):
                raise ValueError
            mode = self.server.mode
            if fields["action"] not in self.server.actions:
                return self.reply(403, "")
            if mode in ("manage", "unlock"):
                fields["root"] = str(self.server.root)
            if fields["action"] == "new" and mode == "new":
                fields["root"] = str(default_root())
            language = fields.get("language", "ar")
            if language not in ("ar", "en"):
                raise ValueError
            with ExitStack() as lease:
                selection, message = execute(fields, lease)
                self.server.lease.enter_context(lease.pop_all())
            self.server.language = language
            if selection and "remember" in fields:
                remember = fields["remember"] == "yes"
                try:
                    desktop_profile.save(selection[0], selection[1] if remember else "", language)
                except Exception:
                    message += "\nتعذر الحفظ الآمن. ستحتاج لعبارة الاسترداد. • Secure storage unavailable. Unlock manually next time."
            if selection and mode == "manage":
                message = "تمت الاستعادة. أعد التشغيل • Restored. Restart the app.\n" + str(selection[0]) + "\n" + message.partition("\n")[2]
        except BlockingIOError:
            return self.reply(409, "المكتب مفتوح بالفعل. أغلق التطبيق قبل النسخ أو التحديث. Office already open. Quit it before retrying.")
        except Exception:
            return self.reply(422, "تعذرت العملية. تحقق من البيانات والمسار وعبارة الاسترداد. Check the details, path and recovery phrase.")
        self.server.selection = selection
        self.server.done = True
        if selection and self.server.handoff:
            self.send_response(200)
            self.send_header("X-Open-Office", "yes")
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(message.encode())
        else:
            self.reply(200, message)


class SetupServer(TCPServer):
    allow_reuse_address = False

    def __init__(self, mode="new", root=None, language="ar"):
        self.mode, self.root, self.language = mode, root, language
        self.actions = {"new": {"new", "open", "restore"}, "manage": {"backup", "restore"},
                        "unlock": {"open", "restore"}, "failure": {"open", "restore"}, "open": {"open", "restore"}}[mode]
        super().__init__(("127.0.0.1", 0), SetupHandler)
        self.authority = f"127.0.0.1:{self.server_address[1]}"
        self.token = secrets.token_urlsafe(32)
        self.lease = ExitStack()
        self.handoff = False
        self.done = False
        self.selection = None
        self.timeout = 1

    def server_close(self):
        if hasattr(self, "lease"):
            self.lease.close()
        super().server_close()

    def get_request(self):
        sock, addr = super().get_request()
        sock.settimeout(5)
        return sock, addr


def run_setup(lease=None, *, mode="new", root=None, language="ar"):
    if os.getenv("COPILOT_ENV", "development").strip().lower() != "development" or os.getenv("COPILOT_DB"):
        raise SystemExit("Preview only")
    with SetupServer(mode, root, language) as server:
        server.handoff = lease is not None
        if not webbrowser.open("http://" + server.authority + "/#" + server.token):
            raise RuntimeError("Browser unavailable")
        deadline = time.monotonic() + 600
        while not server.done and time.monotonic() < deadline:
            server.handle_request()
        if lease is not None:
            lease.enter_context(server.lease.pop_all())
            if server.selection:
                # Keep the authorized loopback port bound until Uvicorn takes over.
                lease.desktop_socket = lease.enter_context(server.socket.dup())
        return (*server.selection, server.language) if server.selection else None

def startup(lease, recovery=False):
    if recovery:
        return run_setup(lease, mode="failure")
    try:
        saved = desktop_profile.load()
        if saved:
            root, phrase, language = saved
            if not phrase:
                return run_setup(lease, mode="unlock", root=root, language=language)
            with ExitStack() as held:
                selection, _ = execute(dict(action="open", root=str(root), phrase=phrase), held)
                lease.enter_context(held.pop_all())
            return (*selection, language)
        mode = "unlock" if default_root().exists() else "new"
    except BlockingIOError:
        raise
    except Exception:
        mode = "failure"
    return run_setup(lease, mode=mode, root=default_root())
