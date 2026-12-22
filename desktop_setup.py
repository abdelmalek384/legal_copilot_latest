"""Offline desktop preview manager. Never replace an installation or a recovery file."""
import base64
import json
import os
from pathlib import Path
import secrets

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from database_backup import create_backup_bundle, restore_backup_bundle, verify_backup_bundle
from database_runtime import DatabaseRuntime

KEY_NAMES = ("BACKUP_KEY", "MFA_ENCRYPTION_KEY", "RESEARCH_CONFIG_ENCRYPTION_KEY")


def _cipher(password, salt):
    raw = Scrypt(salt=salt, length=32, n=2**16, r=8, p=1).derive(password.encode())
    return Fernet(base64.urlsafe_b64encode(raw))


def _write_new(path, data):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())


def unlock(path, password):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 4096:
        raise ValueError("Invalid recovery file")
    data = path.read_bytes()
    keys = json.loads(_cipher(password, data[:16]).decrypt(data[16:]))
    if set(keys) != set(KEY_NAMES) or len(set(keys.values())) != len(KEY_NAMES):
        raise ValueError("Incomplete key set")
    for key in keys.values():
        Fernet(key.encode())
    return keys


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
    _write_new(root / "recovery.lck", salt + _cipher(recovery, salt).encrypt(json.dumps(keys).encode()))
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
    keys = unlock(recovery_file, password)
    restore_backup_bundle(bundle, Fernet(keys["BACKUP_KEY"].encode()), target)
    _write_new(target / "recovery.lck", recovery_file.read_bytes())


def configure(root, password):
    keys = unlock(root / "recovery.lck", password)
    os.environ.update(keys, COPILOT_CONTROL_DB=str(root / "control_plane.sqlite3"),
                      COPILOT_TENANT_DB_ROOT=str(root / "tenants"),
                      COPILOT_CORPUS_DB=str(root / "legal_corpus.sqlite3"),
                      COPILOT_OBJECT_STORAGE_ROOT=str(root / "objects"),
                      COPILOT_OBJECT_STORAGE_BACKEND="local", COPILOT_ALLOWED_HOSTS="127.0.0.1")
    import app
    app._database_runtime = None
    return app.app


def launch(root, password, *, on_ready=None):
    import threading
    import webbrowser
    import uvicorn
    application = configure(root, password)
    server = uvicorn.Server(uvicorn.Config(application, host="127.0.0.1", port=0, access_log=False,
                                          proxy_headers=False, log_config=None))
    def open_when_ready():
        import time
        for _ in range(300):
            if server.started:
                port = server.servers[0].sockets[0].getsockname()[1]
                url = f"http://127.0.0.1:{port}/"
                if on_ready is None:
                    webbrowser.open(url)
                else:
                    on_ready(url, server)
                return
            time.sleep(.1)
    threading.Thread(target=open_when_ready, daemon=True).start()
    server.run()


def main():
    if os.environ.get("COPILOT_ENV", "development").strip().lower() != "development" or os.getenv("COPILOT_DB"):
        raise SystemExit("Preview only")
    os.environ["COPILOT_ALLOWED_HOSTS"] = "127.0.0.1"
    from desktop_browser import run_setup
    from contextlib import ExitStack
    with ExitStack() as lease:
        selection = run_setup(lease)
        if selection:
            launch(*selection)


if __name__ == "__main__":
    main()
