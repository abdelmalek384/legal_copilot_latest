"""Tenant-aware SQLite connection routing for the separate-database runtime.

This module is not an authentication layer. Callers MUST pass a firm ID that
has already been resolved from the authenticated identity and an active,
server-validated membership. DatabaseRuntime performs that validation before
requesting a connection. Never pass a request-supplied firm ID directly.
"""
from __future__ import annotations

import os
import sqlite3
import stat
import threading
from pathlib import Path
from typing import Callable

from tenant_catalog import TenantCatalogError, resolve_tenant_database


def _path_has_symlink_component(path: str | Path) -> bool:
    """Detect symlinks in existing path components without following them."""
    candidate = Path(path).expanduser()
    if not candidate.is_absolute():
        candidate = Path.cwd() / candidate
    # macOS exposes its canonical /private/var tree through the
    # system /var symlink. DatabaseRuntime accepts only this exact OS alias;
    # normalize it here too so the tenant router does not reject a path that
    # passed the runtime's configuration gate. Arbitrary symlinked parents
    # remain rejected below.
    var_alias = Path("/var")
    if (
        os.name == "posix"
        and Path("/private/var").is_dir()
        and (candidate == var_alias or candidate.is_relative_to(var_alias))
    ):
        try:
            var_mode = os.lstat(var_alias).st_mode
        except FileNotFoundError:
            var_mode = None
        except OSError:
            return True
        if var_mode is not None and stat.S_ISLNK(var_mode):
            try:
                canonical_var = var_alias.resolve(strict=True)
            except (OSError, RuntimeError):
                return True
            if canonical_var == Path("/private/var"):
                candidate = canonical_var.joinpath(*candidate.parts[2:])

    current = Path(candidate.anchor)
    for component in candidate.parts[1:]:
        current = current / component
        try:
            mode = os.lstat(current).st_mode
            is_junction = getattr(current, "is_junction", None)
            junction = bool(is_junction()) if callable(is_junction) else False
        except FileNotFoundError:
            break
        except OSError:
            return True
        if stat.S_ISLNK(mode) or junction:
            return True
    return False


class TenantConnectionError(RuntimeError):
    """Raised when a tenant database connection cannot be safely selected."""


CatalogConnectionFactory = Callable[[], sqlite3.Connection]


class TenantSQLiteConnectionRouter:
    """Resolve provisioned firm databases from the control-plane catalog.

    Connections are cached per thread and firm, but the catalog is revalidated
    on every call so disabled, missing, or unprovisioned tenants fail closed.
    The catalog connection is always closed by this router after resolution.
    """

    def __init__(
        self,
        catalog_connection_factory: CatalogConnectionFactory,
        storage_root: str | Path,
        *,
        timeout: float = 30.0,
    ) -> None:
        if not callable(catalog_connection_factory):
            raise TypeError("catalog_connection_factory must be callable")
        if str(storage_root).strip() == "":
            raise ValueError("storage_root must be a non-empty path")
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        self._catalog_connection_factory = catalog_connection_factory
        self._storage_root = Path(storage_root)
        self._timeout = float(timeout)
        self._local = threading.local()

    def _revoke_cached_connection(self, firm_id: int) -> None:
        connections = getattr(self._local, "connections", None)
        cached = connections.pop(firm_id, None) if connections else None
        if cached is not None:
            try:
                # The cache tuple ends with the connection; the preceding
                # fields are the trusted path and its captured file identity.
                cached[-1].close()
            except sqlite3.Error:
                pass

    def revoke_firm_connection(self, trusted_firm_id: int) -> None:
        """Close this thread's cached connection after authorization is revoked."""
        self._validate_firm_id(trusted_firm_id)
        self._revoke_cached_connection(trusted_firm_id)

    @staticmethod
    def _validate_firm_id(firm_id: int) -> None:
        if isinstance(firm_id, bool) or not isinstance(firm_id, int) or firm_id <= 0:
            raise ValueError("trusted firm_id must be a positive integer")

    def connection_for_firm(self, trusted_firm_id: int) -> sqlite3.Connection:
        """Return a thread-local connection for a pre-authorized firm context.

        This method does not authenticate the caller or validate membership.
        The trusted argument is a security precondition, not a substitute for
        request authorization.
        """
        self._validate_firm_id(trusted_firm_id)
        try:
            catalog = self._catalog_connection_factory()
        except Exception as exc:
            # A catalog-open failure is also a failed revalidation. Do not leave
            # a previously cached connection available for later reuse.
            self._revoke_cached_connection(trusted_firm_id)
            raise TenantConnectionError(
                "Tenant catalog is unavailable; refusing cached tenant storage"
            ) from exc

        try:
            try:
                path = resolve_tenant_database(catalog, trusted_firm_id, self._storage_root)
            except (TenantCatalogError, sqlite3.Error) as exc:
                # A disabled or invalid catalog entry must also revoke any
                # connection already cached for this firm on the current thread.
                self._revoke_cached_connection(trusted_firm_id)
                raise TenantConnectionError(
                    "Tenant database is not available through the trusted catalog"
                ) from exc
        finally:
            catalog.close()

        # Capture the identity of the catalog-resolved file. A same-path file
        # replacement must revoke a cached handle rather than leave this process
        # reading/writing an unlinked database belonging to a previous inode.
        if _path_has_symlink_component(path):
            self._revoke_cached_connection(trusted_firm_id)
            raise TenantConnectionError(
                "Tenant database path contains a symbolic-link component"
            )
        try:
            metadata = path.stat()
            if not stat.S_ISREG(metadata.st_mode):
                raise TenantConnectionError("Tenant database path is not a regular file")
            file_identity = (metadata.st_dev, metadata.st_ino)
        except OSError as exc:
            self._revoke_cached_connection(trusted_firm_id)
            raise TenantConnectionError(
                "Tenant database file identity cannot be verified"
            ) from exc

        # Check permissions before returning even a cached connection. If an
        # operator changes the file mode after the connection was opened, revoke
        # the cached handle rather than silently continuing with an exposed DB.
        if os.name == "posix":
            database_mode = stat.S_IMODE(metadata.st_mode)
            if metadata.st_nlink != 1:
                self._revoke_cached_connection(trusted_firm_id)
                raise TenantConnectionError(
                    "Tenant database file must not have hard-link aliases"
                )
            if database_mode & 0o077:
                self._revoke_cached_connection(trusted_firm_id)
                raise TenantConnectionError(
                    "Tenant database file permissions allow group/other access"
                )

        # SQLite sidecars can contain sensitive pages too. Check them before
        # returning a cached connection or opening a new one.
        for suffix in ("-wal", "-shm", "-journal"):
            sidecar = Path(str(path) + suffix)
            try:
                sidecar_metadata = os.lstat(sidecar)
            except FileNotFoundError:
                continue
            except OSError as exc:
                self._revoke_cached_connection(trusted_firm_id)
                raise TenantConnectionError(
                    "Tenant SQLite sidecar metadata cannot be verified"
                ) from exc
            if stat.S_ISLNK(sidecar_metadata.st_mode):
                self._revoke_cached_connection(trusted_firm_id)
                raise TenantConnectionError(
                    "Tenant SQLite sidecar must not be a symbolic link"
                )
            if not stat.S_ISREG(sidecar_metadata.st_mode):
                self._revoke_cached_connection(trusted_firm_id)
                raise TenantConnectionError(
                    "Tenant SQLite sidecar must be a regular file"
                )
            if sidecar_metadata.st_nlink != 1:
                self._revoke_cached_connection(trusted_firm_id)
                raise TenantConnectionError(
                    "Tenant SQLite sidecar must not be hard-linked"
                )
            if os.name != "posix":
                continue
            sidecar_mode = stat.S_IMODE(sidecar_metadata.st_mode)
            if sidecar_mode & 0o077:
                self._revoke_cached_connection(trusted_firm_id)
                raise TenantConnectionError(
                    "Tenant SQLite sidecar permissions allow group/other access"
                )

        connections = getattr(self._local, "connections", None)
        if connections is None:
            connections = {}
            self._local.connections = connections

        cached = connections.get(trusted_firm_id)
        if cached is not None:
            cached_path, cached_identity, connection = cached
            if cached_path == path:
                if cached_identity != file_identity:
                    self._revoke_cached_connection(trusted_firm_id)
                    raise TenantConnectionError(
                        "Tenant database file was replaced while a connection was cached"
                    )
                return connection
            self._revoke_cached_connection(trusted_firm_id)

        connection = None
        try:
            connection = sqlite3.connect(str(path), timeout=self._timeout, uri=True)
            connection.row_factory = sqlite3.Row
            journal_mode = connection.execute("PRAGMA journal_mode").fetchone()
            if journal_mode is None or str(journal_mode[0]).lower() != "wal":
                raise TenantConnectionError(
                    "Tenant database must use WAL journal mode; provision or repair it while quiesced"
                )
            connection.execute("PRAGMA foreign_keys=ON")
            if connection.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
                raise TenantConnectionError(
                    "Tenant database foreign-key enforcement could not be enabled"
                )
            try:
                profile = connection.execute(
                    "SELECT profile FROM database_profile WHERE singleton=1"
                ).fetchone()
            except sqlite3.Error as exc:
                raise TenantConnectionError(
                    "Tenant database is missing its required firm profile binding"
                ) from exc
            if profile is None or profile[0] != "firm":
                raise TenantConnectionError(
                    "Tenant database is not bound to the firm schema profile"
                )
            profile_triggers = {
                row[0]: row[1] for row in connection.execute(
                    "SELECT name, sql FROM sqlite_master WHERE type='trigger' "
                    "AND name IN ('database_profile_no_update','database_profile_no_delete')"
                )
            }

            def has_immutable_profile_guard(sql: str | None, operation: str) -> bool:
                if not isinstance(sql, str):
                    return False
                normalized = " ".join(sql.lower().split())
                return (
                    f"before {operation} on database_profile" in normalized
                    and "raise(abort" in normalized
                    and "database profile binding is immutable" in normalized
                )

            if (
                not has_immutable_profile_guard(
                    profile_triggers.get("database_profile_no_update"), "update"
                )
                or not has_immutable_profile_guard(
                    profile_triggers.get("database_profile_no_delete"), "delete"
                )
            ):
                raise TenantConnectionError(
                    "Tenant database profile binding lacks effective immutable guards"
                )
            try:
                binding = connection.execute(
                    "SELECT firm_id FROM tenant_database_binding WHERE singleton=1"
                ).fetchone()
            except sqlite3.Error as exc:
                raise TenantConnectionError(
                    "Tenant database is missing its required firm ID binding"
                ) from exc
            if binding is None or binding[0] != trusted_firm_id:
                raise TenantConnectionError(
                    "Tenant database is bound to a different firm"
                )
            binding_triggers = {
                row[0]: row[1] for row in connection.execute(
                    "SELECT name, sql FROM sqlite_master WHERE type='trigger' "
                    "AND name IN ('tenant_database_binding_no_update','tenant_database_binding_no_delete')"
                )
            }

            def has_immutable_binding_guard(sql: str | None, operation: str) -> bool:
                if not isinstance(sql, str):
                    return False
                normalized = " ".join(sql.lower().split())
                return (
                    f"before {operation} on tenant_database_binding" in normalized
                    and "raise(abort" in normalized
                    and "tenant database firm binding is immutable" in normalized
                )

            if (
                not has_immutable_binding_guard(
                    binding_triggers.get("tenant_database_binding_no_update"), "update"
                )
                or not has_immutable_binding_guard(
                    binding_triggers.get("tenant_database_binding_no_delete"), "delete"
                )
            ):
                raise TenantConnectionError(
                    "Tenant database firm binding lacks effective immutable guards"
                )
        except (sqlite3.Error, TenantConnectionError) as exc:
            if connection is not None:
                try:
                    connection.close()
                except sqlite3.Error:
                    pass
            if isinstance(exc, TenantConnectionError):
                raise
            raise TenantConnectionError(
                "Tenant database is unavailable; refusing fallback to shared storage"
            ) from exc

        # Close the validation/open race: re-check both the database inode
        # and every sensitive SQLite sidecar after SQLite has opened the file.
        # The pre-open checks alone leave a window in which an operator or
        # concurrent process could replace the database or expose a WAL file.
        try:
            if _path_has_symlink_component(path):
                raise TenantConnectionError(
                    "Tenant database path changed to a symbolic link while opening or traverses a symlinked parent"
                )
            current = path.stat()
            if (not stat.S_ISREG(current.st_mode)
                    or (current.st_dev, current.st_ino) != file_identity):
                raise TenantConnectionError(
                    "Tenant database file changed while opening; refusing cached connection"
                )
            if os.name == "posix":
                if stat.S_IMODE(current.st_mode) & 0o077:
                    raise TenantConnectionError(
                        "Tenant database file permissions changed while opening"
                    )
                if current.st_nlink != 1:
                    raise TenantConnectionError(
                        "Tenant database file gained a hard-link alias while opening"
                    )
            for suffix in ("-wal", "-shm", "-journal"):
                sidecar = Path(str(path) + suffix)
                try:
                    sidecar_stat = os.lstat(sidecar)
                except FileNotFoundError:
                    continue
                except OSError as exc:
                    raise TenantConnectionError(
                        "Tenant SQLite sidecar metadata cannot be verified after opening"
                    ) from exc
                if stat.S_ISLNK(sidecar_stat.st_mode):
                    raise TenantConnectionError(
                        "Tenant SQLite sidecar changed to a symbolic link while opening"
                    )
                if not stat.S_ISREG(sidecar_stat.st_mode):
                    raise TenantConnectionError(
                        "Tenant SQLite sidecar changed to a non-regular file while opening"
                    )
                if os.name == "posix":
                    if stat.S_IMODE(sidecar_stat.st_mode) & 0o077:
                        raise TenantConnectionError(
                            "Tenant SQLite sidecar permissions changed while opening"
                        )
                    if sidecar_stat.st_nlink != 1:
                        raise TenantConnectionError(
                            "Tenant SQLite sidecar gained a hard-link alias while opening"
                        )
        except OSError as exc:
            connection.close()
            raise TenantConnectionError(
                "Tenant database storage state cannot be verified after opening"
            ) from exc
        except TenantConnectionError:
            connection.close()
            raise
        connections[trusted_firm_id] = (path, file_identity, connection)
        return connection

    def close_current_thread(self) -> None:
        """Close all tenant connections owned by the current thread."""
        connections = getattr(self._local, "connections", None)
        if connections is None:
            return
        errors = []
        for cached in connections.values():
            connection = cached[-1]
            try:
                connection.close()
            except sqlite3.Error as exc:
                errors.append(exc)
        del self._local.connections
        if errors:
            raise TenantConnectionError(
                f"Failed to close {len(errors)} tenant database connection(s)"
            ) from errors[0]
