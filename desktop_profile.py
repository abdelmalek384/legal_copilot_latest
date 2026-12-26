"""Per-user desktop preferences. Never place device credentials in an office backup."""
import ctypes as c
import json
import os
from pathlib import Path
import sys
import tempfile
from cryptography.fernet import Fernet


def _mac_key(create):
    # Security.framework keeps the wrapping key in the user's default Keychain.
    api = c.CDLL("/System/Library/Frameworks/Security.framework/Security")
    service = b"app.legalcopilot.standalone.test"
    account = b"desktop-v1"
    args = (None, len(service), service, len(account), account)
    length, data = c.c_uint32(), c.c_void_p()
    status = api.SecKeychainFindGenericPassword(*args, c.byref(length), c.byref(data), None)
    if status == 0:
        try:
            return c.string_at(data, length.value)
        finally:
            api.SecKeychainItemFreeContent(None, data)
    if status == -25300 and create:  # errSecItemNotFound
        key = Fernet.generate_key()
        status = api.SecKeychainAddGenericPassword(*args, len(key), key, None)
        if status == 0:
            return key
    raise OSError("Keychain unavailable")


def _dpapi(data, protect):
    class Blob(c.Structure):
        _fields_ = [("size", c.c_uint32), ("data", c.c_void_p)]

    buffer = c.create_string_buffer(data)
    source, result = Blob(len(data), c.cast(buffer, c.c_void_p)), Blob()
    api = c.windll.crypt32
    transform = api.CryptProtectData if protect else api.CryptUnprotectData
    # Current user only, CRYPTPROTECT_UI_FORBIDDEN.
    if not transform(c.byref(source), None, None, None, None, 1, c.byref(result)):
        raise c.WinError()
    try:
        return c.string_at(result.data, result.size)
    finally:
        c.windll.kernel32.LocalFree(c.c_void_p(result.data))


def _transform(data, protect):
    if sys.platform == "darwin":
        cipher = Fernet(_mac_key(protect))
        return cipher.encrypt(data) if protect else cipher.decrypt(data)
    if sys.platform == "win32":
        return _dpapi(data, protect)
    raise OSError("No device credential store")


def profile():
    return Path.home() / ".legal-for-today-v1"


def save(root, phrase, language):
    from desktop_browser import local_path
    path = local_path(str(profile()))
    raw = json.dumps([str(root), phrase, language]).encode()
    sealed = _transform(raw, True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        handle.write(sealed)
    try:
        os.replace(handle.name, path)
    finally:
        Path(handle.name).unlink(missing_ok=True)


def load():
    from desktop_browser import local_path
    path = local_path(str(profile()))
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_size > 65536:
        raise ValueError("Invalid profile")
    root, phrase, language = json.loads(_transform(path.read_bytes(), False))
    if language not in ("ar", "en") or not isinstance(phrase, str):
        raise ValueError("Invalid profile")
    return local_path(root), phrase, language
