"""Exclusive same-volume restore publication using directory handles on Windows."""
from contextlib import ExitStack
import ctypes as ct
import os
from pathlib import PureWindowsPath


class RenameInfo(ct.Structure):
    _fields_ = [("flags", ct.c_uint32), ("parent", ct.c_void_p),
                ("length", ct.c_uint32), ("name", ct.c_uint16)]


def rename_buffer(parent_handle, leaf):
    path = PureWindowsPath(leaf)
    if (not leaf or path.name != leaf or path.is_reserved() or leaf.rstrip(" .") != leaf
            or any(ch in leaf for ch in '/\\:*?"<>|\0') or any(ord(ch) < 32 for ch in leaf)):
        raise ValueError("Restore destination must be a plain directory name")
    name = leaf.encode("utf-16-le")
    buffer = ct.create_string_buffer(ct.sizeof(RenameInfo) + len(name))
    info = RenameInfo.from_buffer(buffer)
    info.flags = 0  # ReplaceIfExists is false.
    info.parent = parent_handle
    info.length = len(name)
    ct.memmove(ct.addressof(buffer) + RenameInfo.name.offset, name, len(name))
    return buffer


def publish(staged, destination, parent):
    if os.name != "nt" or destination.parent != parent or not parent.is_absolute():
        raise ValueError("Invalid Windows publication parent")
    relative = staged.relative_to(parent)
    if not relative.parts or ".." in relative.parts or parent.drive.startswith("\\\\"):
        raise ValueError("Unsupported staging path")
    from ctypes import wintypes as w
    kernel = ct.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, ct.c_void_p, w.DWORD, w.DWORD, w.HANDLE]
    create.restype = w.HANDLE
    close = kernel.CloseHandle
    close.argtypes = [w.HANDLE]
    close.restype = w.BOOL
    rename = kernel.SetFileInformationByHandle
    rename.argtypes = [w.HANDLE, ct.c_int, ct.c_void_p, w.DWORD]
    rename.restype = w.BOOL

    class FileInfo(ct.Structure):
        _fields_ = [("attributes", w.DWORD), ("times", w.FILETIME * 3),
                    ("volume", w.DWORD), ("size", w.DWORD * 2), ("links", w.DWORD),
                    ("high", w.DWORD), ("low", w.DWORD)]

    inspect = kernel.GetFileInformationByHandle
    inspect.argtypes = [w.HANDLE, ct.POINTER(FileInfo)]
    inspect.restype = w.BOOL
    with ExitStack() as stack:
        def pin(path, access):
            before = path.lstat()
            if before.st_file_attributes & 0x400:
                raise ValueError("Reparse point in restore path")
            # OPEN_EXISTING, BACKUP_SEMANTICS, OPEN_REPARSE_POINT, no FILE_SHARE_DELETE.
            handle = create(str(path), access | 0x80, 3, None, 3, 0x02200000, None)
            if handle == ct.c_void_p(-1).value:
                raise ct.WinError(ct.get_last_error())
            stack.callback(close, handle)
            info = FileInfo()
            if not inspect(handle, ct.byref(info)):
                raise ct.WinError(ct.get_last_error())
            index = (info.high << 32) | info.low
            if (info.attributes & 0x410 != 0x10 or not index
                    or (info.volume, index) != (before.st_dev, before.st_ino)):
                raise ValueError("Restore directory identity changed")
            return handle, info.volume

        for ancestor in reversed(parent.parents):
            if ancestor != ancestor.parent:
                pin(ancestor, 0)
        target, volume = pin(parent, 0x04)  # FILE_ADD_SUBDIRECTORY
        for step in reversed(staged.parents):
            if step != parent and step.is_relative_to(parent):
                pin(step, 0)
        source, source_volume = pin(staged, 0x10000)  # DELETE for rename
        if source_volume != volume:
            raise ValueError("Cross-volume publication refused")
        buffer = rename_buffer(target, destination.name)
        if not rename(source, 3, buffer, ct.sizeof(buffer)):
            raise ct.WinError(ct.get_last_error())
