"""Read-only reconciliation for tenant original-file metadata and local blobs.

This module intentionally reports anomalies instead of deleting or repairing data.
A reviewer must resolve findings under an application-wide write quiescence window.
"""
from __future__ import annotations

import hashlib
import os
import re
import sqlite3
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping

_OBJECT_ID = re.compile(r"^[0-9a-f]{32}$")
_FIRM_DIR = re.compile(r"^firm-([1-9][0-9]*)$")
_MAX_RECONCILIATION_OBJECT_BYTES = 15_000_000
_MAX_RECONCILIATION_TOTAL_OBJECT_BYTES = 1_000_000_000
_MAX_RECONCILIATION_TENANT_DATABASES = 1_000
_MAX_RECONCILIATION_METADATA_ROWS = 100_000
_MAX_RECONCILIATION_TOTAL_METADATA_ROWS = 100_000
_MAX_RECONCILIATION_OBJECT_ENTRIES = 100_000
_MAX_RECONCILIATION_FINDINGS = 10_000

# Cache capability detection before tests or callers instrument os.open/os.stat.
# Runtime monkeypatching must not make a supported OS primitive appear unavailable.
_HAS_OPEN_DIR_FD = os.open in getattr(os, "supports_dir_fd", set())
_HAS_STAT_FOLLOW_SYMLINKS = os.stat in getattr(os, "supports_follow_symlinks", set())


class _ObjectSizeLimitExceeded(ValueError):
    """An object exceeded the hard reconciliation read ceiling."""


@dataclass(frozen=True)
class TenantDatabase:
    """A trusted firm ID and database path resolved from the control-plane catalog."""

    firm_id: int
    path: Path


@dataclass(frozen=True)
class ReconciliationFinding:
    code: str
    firm_id: int | None
    object_id: str | None
    detail: str


@dataclass(frozen=True)
class ReconciliationReport:
    checked_databases: int
    checked_metadata_rows: int
    checked_objects: int
    findings: tuple[ReconciliationFinding, ...]

    @property
    def clean(self) -> bool:
        return not self.findings


def _read_only_connection(path: Path) -> sqlite3.Connection:
    if path.is_symlink() or not path.is_file():
        raise ValueError("tenant database must be an existing regular non-symlink file")
    uri = path.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True, timeout=30)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only=ON")
    return connection


def _open_directory_chain(path: Path) -> int:
    """Open every directory component from the filesystem root without following links."""
    if (
        not getattr(os, "O_DIRECTORY", 0)
        or not getattr(os, "O_NOFOLLOW", 0)
        or not _HAS_OPEN_DIR_FD
        or not _HAS_STAT_FOLLOW_SYMLINKS
    ):
        raise ValueError("reconciliation requires no-follow directory-descriptor operations")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    current_fd = os.open(path.anchor, flags)
    try:
        for component in path.parts[1:]:
            next_fd = os.open(component, flags, dir_fd=current_fd)
            os.close(current_fd)
            current_fd = next_fd
        return current_fd
    except Exception:
        os.close(current_fd)
        raise


def _hash_file_at(
    directory_fd: int, name: str, expected_identity: tuple[int, int], *, max_bytes: int = _MAX_RECONCILIATION_OBJECT_BYTES
) -> tuple[str, int]:
    """Hash one regular, single-link object whose namespace identity remains stable."""
    digest = hashlib.sha256()
    size = 0
    flags = (
        os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0)
        | getattr(os, "O_CLOEXEC", 0)
    )
    descriptor = None
    try:
        descriptor = os.open(name, flags, dir_fd=directory_fd)
        metadata = os.fstat(descriptor)
        if (
            not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1
            or (metadata.st_dev, metadata.st_ino) != expected_identity
        ):
            raise ValueError("object changed between inventory check and open")
        byte_limit = min(_MAX_RECONCILIATION_OBJECT_BYTES, max_bytes)
        if metadata.st_size > byte_limit:
            raise _ObjectSizeLimitExceeded("object exceeds reconciliation size limit")
        handle = os.fdopen(descriptor, "rb", closefd=True)
        descriptor = None
        with handle:
            while True:
                read_size = min(1024 * 1024, byte_limit - size + 1)
                block = handle.read(read_size)
                if not block:
                    break
                size += len(block)
                if size > byte_limit:
                    raise _ObjectSizeLimitExceeded("object exceeds reconciliation size limit")
                digest.update(block)
            current = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
            if (
                not stat.S_ISREG(current.st_mode) or current.st_nlink != 1
                or (current.st_dev, current.st_ino) != expected_identity
            ):
                raise ValueError("object name changed during reconciliation hash")
    except _ObjectSizeLimitExceeded:
        raise
    except ValueError:
        raise
    except OSError as exc:
        raise ValueError("object cannot be safely read") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
    return digest.hexdigest(), size


def reconcile_original_file_storage(
    object_root: str | Path,
    tenant_databases: Iterable[TenantDatabase],
) -> ReconciliationReport:
    """Compare firm-scoped metadata with object inventory without changing either.

    The caller must supply database paths resolved through the trusted tenant catalog.
    The report includes missing/corrupt objects, staged crash windows, orphaned files,
    unsafe paths, and unexpected files. No automatic deletion or repair is performed.
    """
    raw_root = Path(object_root).expanduser()
    if raw_root.is_symlink():
        raise ValueError("object storage root must not be a symbolic link")
    root = raw_root.resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError("object storage root must be an existing directory")

    findings: list[ReconciliationFinding] = []

    def record_finding(finding: ReconciliationFinding) -> None:
        if len(findings) >= _MAX_RECONCILIATION_FINDINGS:
            raise ValueError(
                "reconciliation findings exceed the hard limit; inventory is incomplete"
            )
        findings.append(finding)

    scanned_entries = 0

    def count_inventory_entry() -> None:
        nonlocal scanned_entries
        scanned_entries += 1
        if scanned_entries > _MAX_RECONCILIATION_OBJECT_ENTRIES:
            raise ValueError(
                "object inventory exceeds reconciliation entry limit; inventory is incomplete"
            )

    expected: dict[tuple[int, str, str], tuple[str, int, str]] = {}
    checked_rows = 0
    remaining_metadata_rows = _MAX_RECONCILIATION_TOTAL_METADATA_ROWS
    checked_objects = 0
    remaining_object_bytes = _MAX_RECONCILIATION_TOTAL_OBJECT_BYTES
    seen_firms: set[int] = set()
    checked_databases = 0

    for tenant in tenant_databases:
        if checked_databases >= _MAX_RECONCILIATION_TENANT_DATABASES:
            raise ValueError("tenant database inventory exceeds reconciliation limit; inventory is incomplete")
        checked_databases += 1
        if isinstance(tenant.firm_id, bool) or not isinstance(tenant.firm_id, int) or tenant.firm_id <= 0:
            raise ValueError("tenant firm ID must be a positive integer")
        if tenant.firm_id in seen_firms:
            raise ValueError("duplicate tenant firm ID in reconciliation input")
        seen_firms.add(tenant.firm_id)
        connection = _read_only_connection(Path(tenant.path))
        try:
            binding = connection.execute(
                "SELECT firm_id FROM tenant_database_binding WHERE singleton=1"
            ).fetchone()
            if binding is None or int(binding["firm_id"]) != tenant.firm_id:
                record_finding(ReconciliationFinding(
                    "tenant_binding_mismatch", tenant.firm_id, None,
                    "database binding does not match the trusted catalog firm ID",
                ))
                continue
            tables = {row[0] for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            if "original_file_objects" not in tables:
                record_finding(ReconciliationFinding(
                    "missing_storage_schema", tenant.firm_id, None,
                    "firm database has no original_file_objects table",
                ))
                continue
            tenant_row_limit = min(
                _MAX_RECONCILIATION_METADATA_ROWS, remaining_metadata_rows
            )
            cursor = connection.execute(
                "SELECT object_id,storage_backend,sha256,byte_size,state,purged_at,purged_by_user_id,purge_reason "
                "FROM original_file_objects ORDER BY object_id"
            )
            try:
                rows = cursor.fetchmany(tenant_row_limit + 1)
            finally:
                cursor.close()
            if len(rows) > tenant_row_limit:
                if remaining_metadata_rows < _MAX_RECONCILIATION_METADATA_ROWS:
                    raise ValueError(
                        "total metadata inventory exceeds reconciliation limit; "
                        "inventory is incomplete"
                    )
                raise ValueError(
                    f"tenant {tenant.firm_id} metadata inventory exceeds reconciliation limit; "
                    "inventory is incomplete"
                )
            checked_rows += len(rows)
            remaining_metadata_rows -= len(rows)
            for row in rows:
                object_id = row["object_id"]
                if row["storage_backend"] != "local":
                    record_finding(ReconciliationFinding(
                        "backend_mismatch", tenant.firm_id,
                        str(object_id) if isinstance(object_id, str) else None,
                        "metadata does not identify the local filesystem backend",
                    ))
                    continue
                if not isinstance(object_id, str) or not _OBJECT_ID.fullmatch(object_id):
                    record_finding(ReconciliationFinding(
                        "invalid_object_id", tenant.firm_id, str(object_id),
                        "metadata contains a non-canonical opaque object ID",
                    ))
                    continue
                if row["purged_at"] is not None:
                    if row["purged_by_user_id"] is None or not str(row["purge_reason"] or "").strip():
                        record_finding(ReconciliationFinding(
                            "invalid_purge_tombstone", tenant.firm_id, object_id,
                            "purged metadata is missing its actor or reason",
                        ))
                    # Tombstones deliberately have no retained binary; any remaining
                    # file will be reported as an orphan during the inventory scan.
                    continue
                state = row["state"]
                if state not in {"staged", "ready", "quarantined"}:
                    record_finding(ReconciliationFinding(
                        "invalid_object_state", tenant.firm_id, object_id,
                        "metadata contains an unsupported storage state",
                    ))
                    continue
                expected[(tenant.firm_id, object_id, "blob")] = (
                    str(row["sha256"]), int(row["byte_size"]), state
                )
                if state == "staged":
                    expected[(tenant.firm_id, object_id, "staged")] = (
                        str(row["sha256"]), int(row["byte_size"]), state
                    )
        finally:
            connection.close()

    observed: set[tuple[int, str, str]] = set()
    directory_flags = (
        os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        | getattr(os, "O_CLOEXEC", 0)
    )
    root_metadata = os.stat(root, follow_symlinks=False)
    if not stat.S_ISDIR(root_metadata.st_mode):
        raise ValueError("object storage root must be a real directory")
    root_fd = _open_directory_chain(root)
    try:
        opened_root = os.fstat(root_fd)
        if (opened_root.st_dev, opened_root.st_ino) != (root_metadata.st_dev, root_metadata.st_ino):
            raise ValueError("object storage root changed during reconciliation")
    except Exception:
        os.close(root_fd)
        raise
    try:
        with os.scandir(root_fd) as root_entries:
            for root_entry in root_entries:
                count_inventory_entry()
                root_name = root_entry.name
                match = _FIRM_DIR.fullmatch(root_name)
                if not match:
                    record_finding(ReconciliationFinding(
                        "unexpected_root_entry", None, None,
                        f"unexpected entry in object root: {root_name}",
                    ))
                    continue
                firm_id = int(match.group(1))
                try:
                    firm_fd = os.open(root_name, directory_flags, dir_fd=root_fd)
                except OSError:
                    record_finding(ReconciliationFinding(
                        "unsafe_firm_directory", firm_id, None,
                        "firm object namespace is not a real no-follow directory",
                    ))
                    continue
                try:
                    if not stat.S_ISDIR(os.fstat(firm_fd).st_mode):
                        record_finding(ReconciliationFinding(
                            "unsafe_firm_directory", firm_id, None,
                            "firm object namespace is not a regular directory",
                        ))
                        continue
                    if firm_id not in seen_firms:
                        record_finding(ReconciliationFinding(
                            "unknown_firm_namespace", firm_id, None,
                            "object namespace has no supplied trusted tenant database",
                        ))
                    with os.scandir(firm_fd) as object_entries:
                        for object_entry in object_entries:
                            count_inventory_entry()
                            object_name = object_entry.name
                            try:
                                metadata_stat = os.stat(
                                    object_name, dir_fd=firm_fd, follow_symlinks=False
                                )
                            except OSError:
                                record_finding(ReconciliationFinding(
                                    "unsafe_object_entry", firm_id, object_name,
                                    "object entry changed or could not be inspected safely",
                                ))
                                continue
                            if not stat.S_ISREG(metadata_stat.st_mode) or metadata_stat.st_nlink != 1:
                                record_finding(ReconciliationFinding(
                                    "unsafe_object_entry", firm_id, object_name,
                                    "object entry is a symlink, hardlink, or non-regular file",
                                ))
                                continue
                            suffix = ".blob" if object_name.endswith(".blob") else ".staged" if object_name.endswith(".staged") else None
                            object_id = object_name[:-len(suffix)] if suffix else object_name
                            if suffix is None or not _OBJECT_ID.fullmatch(object_id):
                                record_finding(ReconciliationFinding(
                                    "unexpected_object_file", firm_id, object_name,
                                    "object filename does not match the opaque storage format",
                                ))
                                continue
                            key = (firm_id, object_id, suffix[1:])
                            observed.add(key)
                            checked_objects += 1
                            metadata = expected.get(key)
                            if metadata is None:
                                record_finding(ReconciliationFinding(
                                    "orphaned_object", firm_id, object_id,
                                    "object file has no matching metadata in the firm's database",
                                ))
                                continue
                            digest, size, state = metadata
                            try:
                                actual_digest, actual_size = _hash_file_at(
                                    firm_fd, object_name,
                                    (metadata_stat.st_dev, metadata_stat.st_ino),
                                    max_bytes=remaining_object_bytes,
                                )
                            except _ObjectSizeLimitExceeded:
                                if remaining_object_bytes < _MAX_RECONCILIATION_OBJECT_BYTES:
                                    raise ValueError(
                                        "total object bytes exceed reconciliation read limit; inventory is incomplete"
                                    )
                                record_finding(ReconciliationFinding(
                                    "object_size_limit_exceeded", firm_id, object_id,
                                    "stored object exceeds the hard reconciliation read ceiling",
                                ))
                                continue
                            except ValueError:
                                record_finding(ReconciliationFinding(
                                    "unreadable_object", firm_id, object_id,
                                    "object could not be read safely for integrity verification",
                                ))
                                continue
                            remaining_object_bytes -= actual_size
                            if actual_digest != digest or actual_size != size:
                                record_finding(ReconciliationFinding(
                                    "object_integrity_mismatch", firm_id, object_id,
                                    "stored bytes do not match metadata SHA-256 and byte size",
                                ))
                            if suffix == ".staged" and state != "staged":
                                record_finding(ReconciliationFinding(
                                    "unexpected_staged_copy", firm_id, object_id,
                                    "staged bytes remain although metadata is not in staged state",
                                ))
                            if suffix == ".staged" and state == "staged":
                                record_finding(ReconciliationFinding(
                                    "staged_upload_requires_review", firm_id, object_id,
                                    "staged bytes and staged metadata remain; verify whether upload finalization was interrupted",
                                ))
                            if suffix == ".blob" and state == "staged":
                                record_finding(ReconciliationFinding(
                                    "finalized_object_state_not_committed", firm_id, object_id,
                                    "final blob exists but metadata still says staged; inspect upload crash window",
                                ))
                finally:
                    os.close(firm_fd)
    finally:
        os.close(root_fd)

    for (firm_id, object_id, suffix), (_, _, state) in expected.items():
        if (firm_id, object_id, suffix) in observed:
            continue
        if suffix == "staged":
            # A staged record may already have its final blob after a crash between
            # filesystem finalization and the metadata state transition.
            if (firm_id, object_id, "blob") in observed:
                continue
        if suffix == "blob" and state == "staged" and (firm_id, object_id, "staged") in observed:
            continue
        record_finding(ReconciliationFinding(
            "missing_object", firm_id, object_id,
            f"metadata state '{state}' has no expected {suffix} file",
        ))

    findings.sort(key=lambda item: (
        item.firm_id if item.firm_id is not None else 0,
        item.code, item.object_id or "",
    ))
    return ReconciliationReport(
        checked_databases=checked_databases,
        checked_metadata_rows=checked_rows,
        checked_objects=checked_objects,
        findings=tuple(findings),
    )
