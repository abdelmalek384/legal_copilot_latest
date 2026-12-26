"""Offline desktop preview manager. Never replace an installation or a recovery file."""
import base64
import json
import os
from pathlib import Path
import secrets

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from database_backup import write_new_recovery_file, create_backup_bundle, restore_backup_bundle, verify_backup_bundle
from database_runtime import DatabaseRuntime

KEY_NAMES = ("BACKUP_KEY", "MFA_ENCRYPTION_KEY", "RESEARCH_CONFIG_ENCRYPTION_KEY")


def _cipher(password, salt):
    raw = Scrypt(salt=salt, length=32, n=2**16, r=8, p=1).derive(password.encode())
    return Fernet(base64.urlsafe_b64encode(raw))


def _read_vault(path, password):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 4096:
        raise ValueError("Invalid recovery file")
    data = path.read_bytes()
    keys = json.loads(_cipher(password, data[:16]).decrypt(data[16:]))
    if set(keys) != set(KEY_NAMES) or len(set(keys.values())) != len(KEY_NAMES):
        raise ValueError("Incomplete key set")
    for key in keys.values():
        Fernet(key.encode())
    return keys, data


def unlock(path, password):
    return _read_vault(path, password)[0]


def runtime_for(root):
    return DatabaseRuntime(root / "control_plane.sqlite3", root / "tenants", root / "legal_corpus.sqlite3")


def initialize(root, firm, owner, email, password, recovery):
    from app import UserCreateIn, hash_pw, validate_password_strength
    user = UserCreateIn(name=owner.strip(), email=email.strip(), password=password, role="lawyer")
    validate_password_strength(recovery)
    if not firm.strip() or recovery == password or "@" not in user.email:
        raise ValueError("Invalid setup input")
    root.mkdir(mode=0o700, exist_ok=False)
    (root / "objects").mkdir(mode=0o700)
    salt = secrets.token_bytes(16)
    keys = {name: Fernet.generate_key().decode() for name in KEY_NAMES}
    write_new_recovery_file(root / "recovery.lck", salt + _cipher(recovery, salt).encrypt(json.dumps(keys).encode()))
    runtime = runtime_for(root)
    try:
        runtime.initialize()
        fid, _ = runtime.provision_firm(firm.strip())
        runtime.create_initial_firm_owner(fid, user.name, user.email, hash_pw(password))
    finally:
        runtime.close_current_thread()


def backup(root, destination, password):
    keys = unlock(root / "recovery.lck", password)
    cipher = Fernet(keys["BACKUP_KEY"].encode())
    destination.mkdir(mode=0o700, exist_ok=False)
    runtime = runtime_for(root)
    try:
        bundle = create_backup_bundle(runtime, cipher, destination, quiesced=True,
                                      object_storage_root=root / "objects")
        verify_backup_bundle(bundle, cipher)
        return bundle
    finally:
        runtime.close_current_thread()


def recover(bundle, recovery_file, password, target):
    keys, vault = _read_vault(recovery_file, password)
    restore_backup_bundle(bundle, Fernet(keys["BACKUP_KEY"].encode()), target,
                          recovery_vault=vault)


def configure(root, password):
    keys = unlock(root / "recovery.lck", password)
    os.environ.update(keys, COPILOT_CONTROL_DB=str(root / "control_plane.sqlite3"),
                      COPILOT_TENANT_DB_ROOT=str(root / "tenants"),
                      COPILOT_CORPUS_DB=str(root / "legal_corpus.sqlite3"),
                      COPILOT_OBJECT_STORAGE_ROOT=str(root / "objects"),
                      COPILOT_OBJECT_STORAGE_BACKEND="local", COPILOT_ALLOWED_HOSTS="127.0.0.1")
    import app
    app._desktop_office = True
    app._database_runtime = None
    return app.app


def launch(root, password, *, on_ready=None, language="ar", listener=None):
    import threading
    import webbrowser
    import uvicorn
    application = configure(root, password)
    server = uvicorn.Server(uvicorn.Config(application, host="127.0.0.1", port=0, access_log=False,
                                          proxy_headers=False, log_config=None))
    application.state.desktop_language = language
    application.state.desktop_server = server
    server.maintenance = False
    opened = threading.Event()

    def open_when_ready():
        import time
        for _ in range(300):
            if server.started:
                port = server.servers[0].sockets[0].getsockname()[1]
                url = f"http://127.0.0.1:{port}/"
                if listener is not None:
                    opened.set()
                elif on_ready is None:
                    try:
                        if not webbrowser.open(url):
                            return
                        opened.set()
                    finally:
                        if not opened.is_set():
                            server.should_exit = True
                else:
                    on_ready(url, server)
                    opened.set()
                return
            time.sleep(.1)
        server.should_exit = True
    threading.Thread(target=open_when_ready, daemon=True).start()
    server.run(sockets=[listener] if listener is not None else None)
    if not opened.is_set():
        raise RuntimeError("Local office did not start")
    return server.maintenance


def main():
    if os.environ.get("COPILOT_ENV", "development").strip().lower() != "development" or os.getenv("COPILOT_DB"):
        raise SystemExit("Preview only")
    os.environ["COPILOT_ALLOWED_HOSTS"] = "127.0.0.1"
    import sys
    from desktop_browser import run_setup, startup
    from contextlib import ExitStack
    try:
        with ExitStack() as lease:
            selection = startup(lease, "--recover" in sys.argv)
            if not selection:
                return
            root, phrase, language = selection
            maintenance = launch(root, phrase, language=language, listener=getattr(lease, "desktop_socket", None))
    except BlockingIOError:
        notify("المكتب مفتوح بالفعل. أغلقه ثم أعد المحاولة.\nOffice already running. Quit it before trying again.")
        return
    except (Exception, SystemExit):
        run_setup(mode="failure")
        notify("أعد تشغيل التطبيق بعد الاسترداد.\nRestart the app after recovery.")
        return
    if maintenance:
        if run_setup(mode="manage", root=root, language=language):
            notify("تمت الاستعادة في مجلد جديد. أعد التشغيل.\nRestored to a new folder. Restart the app.")


def notify(message):
    import sys
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, message, "Legal for Today", 0x30)
    elif sys.platform == "darwin":
        import subprocess
        subprocess.run(["/usr/bin/osascript", "-e", 'on run argv', "-e",
                        'display alert "Legal for Today" message (item 1 of argv)', "-e", "end run", message])


if __name__ == "__main__":
    main()
