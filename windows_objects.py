"""Local NTFS originals. All child opens use one component relative to a live handle."""
import ctypes as c
from contextlib import contextmanager, ExitStack
import hashlib
import os
from pathlib import PureWindowsPath
import re

from windows_publication import rename_buffer

P, U, H = c.c_void_p, c.c_uint32, c.c_uint16
DELETE = 0x10000
READ, WRITE = 1, 2
OPEN, CREATE, OPEN_IF = 1, 2, 3


class UnicodeString(c.Structure):
    _fields_ = [('length', H), ('capacity', H), ('text', P)]


class Attributes(c.Structure):
    _fields_ = [('length', U), ('root', P), ('name', c.POINTER(UnicodeString)),
                ('flags', U), ('security', P), ('quality', P)]


class Info(c.Structure):
    _fields_ = [('attributes', U), ('times', U*6), ('volume', U),
                ('high', U), ('low', U), ('links', U), ('index_high', U), ('index_low', U)]


def components(path):
    path = PureWindowsPath(path)
    if not path.is_absolute() or not re.fullmatch(r'[A-Za-z]:', path.drive):
        raise ValueError('Local drive required')
    for part in path.parts[1:]:
        rename_buffer(0, part)
    return path.parts


def validate(info, directory):
    if info.attributes & 0x400 or bool(info.attributes & 16) != directory:
        raise OSError('Reparse point or incorrect object type')
    if not directory and info.links != 1:
        raise OSError('Single-link original required')
    index = info.index_high << 32 | info.index_low
    if not index:
        raise OSError('Missing file identity')
    return info.volume, index


if os.name == 'nt':
    import msvcrt
    kernel = c.WinDLL('kernel32', use_last_error=True)
    nt = c.WinDLL('ntdll')
    kernel.GetDriveTypeW.argtypes = [c.c_wchar_p]
    kernel.CreateFileW.argtypes = [c.c_wchar_p,U,U,P,U,U,P]
    kernel.CreateFileW.restype = P
    kernel.CloseHandle.argtypes = [P]
    kernel.GetFileInformationByHandle.argtypes = [P,P]
    kernel.GetFileInformationByHandleEx.argtypes = [P,U,P,U]
    kernel.GetVolumeInformationByHandleW.argtypes = [P,P,U,P,P,P,P,U]
    nt.NtCreateFile.argtypes = [P,U,P,P,P,U,U,U,U,P,U]
    nt.NtSetInformationFile.argtypes = [P,P,P,U,U]
    nt.RtlNtStatusToDosError.argtypes = [U]


def check(status):
    if status < 0:
        raise c.WinError(nt.RtlNtStatusToDosError(status))


def inspect(handle, directory):
    info = Info()
    if not kernel.GetFileInformationByHandle(handle, c.byref(info)):
        raise c.WinError(c.get_last_error())
    return validate(info, directory)


@contextmanager
def child(parent, leaf, directory=False, access=READ, disposition=OPEN):
    rename_buffer(parent, leaf)  # same component rules as exclusive restore
    raw = leaf.encode('utf-16-le')
    buf = c.create_string_buffer(raw)
    name = UnicodeString(len(raw), len(raw), c.addressof(buf))
    attrs = Attributes(c.sizeof(Attributes), parent, c.pointer(name), 0x40, None, None)
    handle, io = P(), (P*2)()
    # SYNCHRONIZE, READ_ATTRIBUTES, OPEN_REPARSE_POINT, SYNCHRONOUS_IO_NONALERT.
    # No delete sharing. Existing files must also exclude concurrent writers.
    check(nt.NtCreateFile(c.byref(handle), access | 0x100080 | (0x20 if directory else 0), c.byref(attrs), io,
                          None, 0, 3 if directory else 1, disposition,
                          0x200020 | (1 if directory else 0x40), None, 0))
    try:
        inspect(handle, directory)
        yield handle.value
    finally:
        kernel.CloseHandle(handle)


@contextmanager
def pinned(path, create=False, identity=None):
    drive, *parts = components(path)
    if kernel.GetDriveTypeW(drive) != 3:
        raise OSError('Fixed local drive required')
    with ExitStack() as stack:
        handle = kernel.CreateFileW(drive, 0xa0, 3, None, 3, 0x02200000, None)
        if handle == P(-1).value:
            raise c.WinError(c.get_last_error())
        stack.callback(kernel.CloseHandle, handle)
        inspect(handle, True)
        fs = c.create_unicode_buffer(32)
        if not kernel.GetVolumeInformationByHandleW(handle,None,0,None,None,None,fs,32) or fs.value != 'NTFS':
            raise OSError('Local NTFS required')
        for i, part in enumerate(parts):
            handle = stack.enter_context(child(handle,part,True,
                READ if i == len(parts)-1 else 0, OPEN_IF if create else OPEN))
        if identity is not None and inspect(handle, True) != identity:
            raise OSError('Storage root changed')
        yield handle


def entries(handle):
    # FileIdBothDirectoryRestartInfo followed by FileIdBothDirectoryInfo.
    buf = c.create_string_buffer(65536)
    mode = 11
    while kernel.GetFileInformationByHandleEx(handle, mode, buf, len(buf)):
        mode = 10
        offset = 0
        while True:
            if offset + 104 > len(buf):
                raise OSError('Invalid directory entry')
            step = U.from_buffer(buf,offset).value
            size = U.from_buffer(buf,offset+60).value
            if not size or size % 2 or offset+104+size > len(buf):
                raise OSError('Invalid directory name')
            leaf = buf[offset+104:offset+104+size].decode('utf-16-le')
            if leaf not in ('.','..'):
                yield leaf
            if not step:
                break
            offset += step
    if c.get_last_error() != 18:  # ERROR_NO_MORE_FILES
        raise c.WinError(c.get_last_error())


def stream(handle, mode='rb'):
    # Duplicate for the CRT so the original remains pinned through flush and rename.
    alias = P()
    duplicate = kernel.DuplicateHandle
    duplicate.argtypes = [P,P,P,P,U,c.c_int,U]
    if not duplicate(-1,handle,-1,c.byref(alias),0,False,2):
        raise c.WinError(c.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(alias.value, os.O_BINARY | (os.O_WRONLY if mode=='wb' else os.O_RDONLY))
    except Exception:
        kernel.CloseHandle(alias)
        raise
    return os.fdopen(fd,mode)


def change(handle, data, kind):
    check(nt.NtSetInformationFile(handle,(P*2)(),c.byref(data),c.sizeof(data),kind))


def exists(parent, leaf):
    try:
        with child(parent,leaf):
            return True
    except FileNotFoundError:
        return False


def operate(store, firm, key, action, data=None):
    from original_file_storage import ObjectStorageError, StagedObject
    store._validate_firm_id(firm)
    staged, final = key+'.staged', key+'.blob'
    try:
        with pinned(store.root,identity=store._root_identity) as root, child(
            root, f'firm-{firm}', True, READ | (WRITE if action in ('stage','finalize') else 0),
            OPEN_IF if action=='stage' else OPEN
        ) as parent:
            if action=='stage':
                if exists(parent,final):
                    raise OSError('Object collision')
                with child(parent,staged,access=WRITE|DELETE,disposition=CREATE) as handle:
                    try:
                        with stream(handle,'wb') as out:
                            out.write(data)
                            out.flush()
                            os.fsync(out.fileno())
                        inspect(handle,False)
                        if exists(parent,final):
                            raise OSError('Object collision')
                    except Exception:
                        change(handle,c.c_ubyte(1),13)
                        raise
                return StagedObject(key,hashlib.sha256(data).hexdigest(),len(data))
            if action=='finalize':
                with child(parent,staged,access=DELETE) as handle:
                    change(handle,rename_buffer(parent,final),10)
                    inspect(handle,False)
                return
            if action=='presence':
                return exists(parent,staged), exists(parent,final)
            if action=='delete':
                removed = False
                for name in (staged,final):
                    try:
                        with child(parent,name,access=DELETE) as handle:
                            change(handle,c.c_ubyte(1),13)
                            removed = True
                    except FileNotFoundError:
                        continue
                return removed
            if action not in ('blob','staged'):
                raise ValueError('Unknown operation')
            with child(parent,key+'.'+action) as handle:
                result = stream(handle)
                try:
                    if os.fstat(result.fileno()).st_size > store.max_bytes:
                        raise OSError('Oversized original')
                    return result
                except Exception:
                    result.close()
                    raise
    except OSError as exc:
        raise ObjectStorageError('Unsafe or unavailable Windows original') from exc


def inventory(root, staged=False, firms=None):
    """Enumerate and inspect each object through its pinned namespace."""
    with pinned(root) as directory:
        for folder in entries(directory):
            if not re.fullmatch('firm-[1-9][0-9]*',folder):
                raise OSError('Unexpected firm namespace')
            if firms is not None:
                firms.add(int(folder[5:]))
            with child(directory,folder,True) as parent:
                for leaf in entries(parent):
                    if not re.fullmatch(r'[a-f0-9]{32}\.(blob|staged)',leaf) or (
                            not staged and leaf.endswith('.staged')):
                        raise OSError('Unexpected or unfinished object')
                    with child(parent,leaf) as handle:
                        yield folder, leaf, handle


def copy_objects(root, firm, rows, payload):
    folder = f'firm-{firm}'
    copied = set()
    with pinned(root) as directory, child(directory,folder,True) as parent:
        for row in rows:
            size = row['byte_size']
            if (row['firm_id'] != firm or not re.fullmatch('[a-f0-9]{32}',row['object_id'])
                    or row['storage_backend'] != 'local' or row['state'] not in ('ready','quarantined')
                    or type(size) is not int or not 0 < size <= 15_000_000):
                raise OSError('Invalid original metadata')
            leaf = row['object_id']+'.blob'
            with child(parent,leaf) as handle, stream(handle) as source:
                data = source.read(size+1)
                if len(data)!=size or hashlib.sha256(data).hexdigest()!=row['sha256']:
                    raise OSError('Original failed integrity check')
                inspect(handle,False)
                with pinned(payload/'objects'/folder,create=True) as dest, child(
                        dest,leaf,access=WRITE,disposition=CREATE) as output, stream(output,'wb') as target:
                    target.write(data)
                    target.flush()
                    os.fsync(target.fileno())
            copied.add(folder+'/'+leaf)
    return copied
