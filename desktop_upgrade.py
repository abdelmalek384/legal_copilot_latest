"""Single-writer desktop maintenance. Hosted fleet migrations remain separate."""
from contextlib import closing, contextmanager
import os
from pathlib import Path
import secrets
import stat
from tempfile import TemporaryDirectory

from database_backup import _readonly
from tools.migrate_tenant_fleet import _pending_versions, build_plan, apply_fleet


@contextmanager
def office_lock(root):
    """Hold the office lease across upgrade and serving, including backup-only runs."""
    path = root / ".office.lock"
    if path.is_symlink() or path.is_junction():
        raise ValueError("Unsafe lock file")
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags, 0o600), "r+b") as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Unsafe lock file")
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise BlockingIOError("Office already open") from exc
        yield


def upgrade_office(root, phrase):
    """Validate history before writes, and verify one encrypted backup before any migration."""
    from desktop_setup import backup, runtime_for, unlock
    unlock(root / "recovery.lck", phrase)
    migrations = Path(__file__).resolve().parent / "migrations"
    control = root / "control_plane.sqlite3"
    pending = []
    for profile, database in (("control_plane", control), ("legal_corpus", root / "legal_corpus.sqlite3")):
        with closing(_readonly(database)) as db:
            pending.extend(_pending_versions(db, migrations, profile))
    for path in (root / "tenants").glob("*.sqlite3"):
        with closing(_readonly(path)) as db:
            pending.extend(_pending_versions(db, migrations, "firm"))
    snapshot = None
    if pending:
        snapshot = backup(root, root.parent / ("BeforeUpgrade-" + secrets.token_hex(8)), phrase)
    runtime = runtime_for(root)
    try:
        runtime.initialize()
        plan = build_plan(control, root / "tenants", migrations)
        if plan["pending_database_count"]:
            if not snapshot:
                raise RuntimeError("Upgrade requires a verified backup")
            with TemporaryDirectory(dir=root) as scratch:
                result = apply_fleet(control, root / "tenants", migrations, scratch,
                                     confirm_workers_stopped=True)
                if not result["all_targets_migrated"]:
                    raise RuntimeError("Incomplete office upgrade")
            if build_plan(control, root / "tenants", migrations)["pending_database_count"]:
                raise RuntimeError("Office migration validation failed")
    finally:
        runtime.close_current_thread()
    return snapshot
