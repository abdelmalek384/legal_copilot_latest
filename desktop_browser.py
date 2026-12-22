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

PAGE = """<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">
<title>إعداد المكتب التجريبي</title>
<style>body{max-width:34rem;margin:3rem auto;padding:1rem;font:18px system-ui;color:#163044}
label,input,select,button{display:block;width:100%;box-sizing:border-box}
input,select,button{padding:.65rem;margin:.4rem 0 1rem;font:inherit}
button{background:#164f51;color:white;border:0} [hidden]{display:none}</style>
<h1>إعداد المكتب التجريبي</h1><p>استخدم بيانات خيالية فقط. احتفظ بنسخة منفصلة من recovery.lck وعبارة الاسترداد.</p>
<form id="setup" autocomplete="off"><label>العملية<select name="action" id="action">
<option value="open">فتح المكتب</option><option value="new">إنشاء مكتب</option>
<option value="backup">نسخ احتياطي بعد إيقاف كل عمليات الكتابة</option>
<option value="restore">استعادة في مجلد جديد</option></select></label>
<label>مسار مجلد المكتب الكامل (اتركه فارغاً للمجلد الافتراضي)<input name="root" dir="ltr"></label>
<section id="newFields" hidden><label>اسم المكتب<input name="firm"></label>
<label>اسم المدير<input name="owner"></label><label>البريد الإلكتروني<input name="email" type="email"></label>
<label>كلمة مرور المدير<input name="password" type="password"></label>
<label>تأكيد عبارة الاسترداد<input name="confirm" type="password"></label></section>
<section id="restoreFields" hidden><label>مسار ملف النسخة الاحتياطية<input name="bundle" dir="ltr"></label>
<label>مسار ملف recovery.lck<input name="vault" dir="ltr"></label></section>
<label>عبارة الاسترداد (مختلفة عن كلمة مرور المدير، 12 حرفاً على الأقل)<input name="phrase" type="password" required></label>
<button>متابعة</button></form><p role="status" id="result"></p>
<script nonce="NONCE">
const key=location.hash.slice(1);history.replaceState(null,"","/");
const form=document.querySelector("#setup"), action=document.querySelector("#action");
action.onchange=()=>{document.querySelector("#newFields").hidden=action.value!=="new";
document.querySelector("#restoreFields").hidden=action.value!=="restore";};
form.onsubmit=async e=>{e.preventDefault();const out=document.querySelector("#result");
if(action.value==="backup"&&!confirm("هل أوقفت التطبيق وكل عمليات الكتابة؟"))return;
const body=JSON.stringify(Object.fromEntries(new FormData(form)));
form.querySelectorAll('input[type=password]').forEach(el=>el.value="");
try{const r=await fetch("/",{method:"POST",credentials:"omit",headers:{"Content-Type":"application/json","X-Setup":key},body});
out.textContent=await r.text();if(r.ok)form.hidden=true;}catch{out.textContent="أعد تشغيل برنامج الإعداد";}};
</script></html>"""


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
    root = local_path(fields.get("root") or str(Path.home() / "LegalCopilotPreview"))
    if action == "new":
        if phrase != fields["confirm"]:
            raise ValueError("Recovery phrases differ")
        initialize(root, fields["firm"], fields["owner"], fields["email"], fields["password"], phrase)
    elif action == "backup":
        destination = root.parent / ("Backup-" + secrets.token_hex(8))
        with office_lock(root):
            bundle = backup(root, destination, phrase)
        return None, str(bundle)
    elif action == "restore":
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
    message = "جارٍ فتح التطبيق من " + str(root)
    if snapshot:
        message += " — نسخة ما قبل التحديث " + str(snapshot)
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
                         "base-uri 'none'; form-action 'none'; connect-src 'self'; "
                         f"style-src 'unsafe-inline'; script-src 'nonce-{nonce}'")
        self.end_headers()
        self.wfile.write(data)

    def valid_host(self):
        return not self.server.done and self.path == "/" and self.headers.get_all("Host") == [self.server.authority]

    def do_GET(self):
        if not self.valid_host():
            return self.reply(403, "")
        nonce = secrets.token_hex(16)
        self.reply(200, PAGE.replace("NONCE", nonce), nonce)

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
            with ExitStack() as lease:
                selection, message = execute(fields, lease)
                self.server.lease.enter_context(lease.pop_all())
        except BlockingIOError:
            return self.reply(409, "المكتب مفتوح بالفعل. أغلق التطبيق قبل النسخ أو التحديث.")
        except Exception:
            return self.reply(422, "تعذرت العملية. تحقق من البيانات والمسار وعبارة الاسترداد.")
        self.server.selection = selection
        self.server.done = True
        self.reply(200, message)


class SetupServer(TCPServer):
    allow_reuse_address = False

    def __init__(self):
        super().__init__(("127.0.0.1", 0), SetupHandler)
        self.authority = f"127.0.0.1:{self.server_address[1]}"
        self.token = secrets.token_urlsafe(32)
        self.lease = ExitStack()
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


def run_setup(lease=None):
    if os.getenv("COPILOT_ENV", "development").strip().lower() != "development" or os.getenv("COPILOT_DB"):
        raise SystemExit("Preview only")
    with SetupServer() as server:
        webbrowser.open("http://" + server.authority + "/#" + server.token)
        deadline = time.monotonic() + 600
        while not server.done and time.monotonic() < deadline:
            server.handle_request()
        if lease is not None:
            lease.enter_context(server.lease.pop_all())
        return server.selection
