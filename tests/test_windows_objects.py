import ctypes
import hashlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from original_file_storage import LocalPrivateObjectStore, ObjectStorageError
from original_file_reconciliation import _scan_windows
import windows_objects as win


class HandleContractTests(unittest.TestCase):
    def test_rejects_aliases_and_device_names(self):
        for path in (r"\\host\office", r"\\?\C:\office", r"C:\office\..\other",
                     r"C:\CON", r"C:\office:secret", r"C:\firm. ", "office"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                win.components(path)
        self.assertEqual(win.components("C:/office/firm-2")[-1], "firm-2")

    def test_handle_metadata(self):
        self.assertEqual(ctypes.sizeof(win.Info), 52)
        info = win.Info(volume=3, index_low=7, links=1)
        self.assertEqual(win.validate(info, False), (3,7))
        for flags, links, directory in ((0x410,1,True),(0x400,1,False),(16,1,False),
                                       (0,1,True),(0,2,False),(0,0,False)):
            info.attributes, info.links = flags, links
            with self.assertRaises(OSError):
                win.validate(info,directory)

    def test_reconcile_staged_orphan_corruption_and_unknown_firm(self):
        key = 'a'*32
        def entries(root, staged, firms):
            self.assertTrue(staged)
            firms.update([1,2])
            yield 'firm-1', key+'.staged', 1
            yield 'firm-2', key+'.blob', 2
        findings, seen = [], set()
        with patch.object(win,'inventory',entries), patch.object(win,'stream',lambda h:io.BytesIO(b'bad')):
            _scan_windows(None,{1},{(1,key,'staged'):('f'*64,3,'staged')},seen,findings)
        self.assertEqual({f.code for f in findings},{'orphaned_object','unknown_firm_namespace',
                         'object_integrity_mismatch','staged_upload_requires_review'})

    def test_directory_record_parser(self):
        class Kernel:
            def GetFileInformationByHandleEx(self, handle, mode, buf, capacity):
                if mode==10:
                    return 0
                name = 'firm-1'.encode('utf-16-le')
                win.U.from_buffer(buf,60).value = len(name)
                buf[104:104+len(name)] = name
                return 1
        with patch.object(win,'kernel',Kernel(),create=True), patch.object(ctypes,'get_last_error',return_value=18,create=True):
            self.assertEqual(list(win.entries(1)),['firm-1'])

    @unittest.skipUnless(os.name=='nt','requires NTFS kernel handles')
    def test_native_store_inventory_copy_collision_and_hardlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = base/'objects'
            store = LocalPrivateObjectStore(root)
            data = b'Fictional original'
            stage = store.stage(7,data)
            key = stage.object_id
            self.assertEqual(store.object_presence(7,key),(True,False))
            blob = root/'firm-7'/(key+'.blob')
            blob.write_bytes(b'existing')
            with self.assertRaises(ObjectStorageError):
                store.finalize(7,key)
            self.assertEqual(blob.read_bytes(),b'existing')
            blob.unlink()
            store.finalize(7,key)
            self.assertTrue(store.verify(7,key,expected_sha256=stage.sha256,expected_size=len(data)))
            self.assertEqual([n for _,n,_ in win.inventory(root)],[blob.name])
            row = dict(object_id=key,firm_id=7,byte_size=len(data),storage_backend='local',
                       sha256=hashlib.sha256(data).hexdigest(),state='ready')
            win.copy_objects(root,7,[row],base/'payload')
            self.assertEqual((base/'payload'/'objects'/'firm-7'/blob.name).read_bytes(),data)
            with self.assertRaises(ObjectStorageError):
                store.open(8,key)
            alias = base/'alias'
            os.link(blob,alias)
            with self.assertRaises(ObjectStorageError):
                store.open(7,key)
            with self.assertRaises(OSError):
                list(win.inventory(root))
            alias.unlink()
            self.assertTrue(store.delete(7,key))

    @unittest.skipUnless(os.name=='nt','requires Windows junctions')
    def test_native_junction_rejected_before_stage_or_backup(self):
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            store = LocalPrivateObjectStore(base/'objects')
            outside = base/'outside'
            outside.mkdir()
            subprocess.run(['cmd.exe','/d','/c','mklink','/J','objects\\firm-7','outside'],
                           cwd=base, check=True, capture_output=True)
            link = store.root/'firm-7'
            self.assertTrue(link.is_junction())
            with self.assertRaises(ObjectStorageError):
                store.stage(7,b'fictional')
            with self.assertRaises(OSError):
                list(win.inventory(store.root))
            self.assertEqual(list(outside.iterdir()),[])
