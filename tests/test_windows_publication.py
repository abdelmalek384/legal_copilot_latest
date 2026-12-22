import ctypes
import os
from pathlib import Path
import tempfile
import unittest

from windows_publication import RenameInfo, rename_buffer, publish


class WindowsPublicationTests(unittest.TestCase):
    def test_exclusive_relative_rename_layout(self):
        leaf = "مكتب جديد"
        data = rename_buffer(123, leaf)
        info = RenameInfo.from_buffer(data)
        self.assertEqual((info.flags, info.parent), (0, 123))
        start = RenameInfo.name.offset
        self.assertEqual(data.raw[start:start+info.length].decode("utf-16-le"), leaf)

    def test_no_path_or_device_names(self):
        for leaf in ("", "..", "bad.", "NUL", "CON.txt", "a:b", "../data", "a\\b", "x\0y"):
            with self.assertRaises(ValueError):
                rename_buffer(123, leaf)

    @unittest.skipUnless(os.name == "nt", "requires Windows kernel handles")
    def test_native_restore_preserves_existing_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp).resolve()
            source = parent / "stage" / "restored"
            target = parent / "target"
            source.mkdir(parents=True)
            target.mkdir()
            with self.assertRaises(OSError):
                publish(source, target, parent)
            self.assertTrue(source.is_dir())
            target.rmdir()
            publish(source, target, parent)
            self.assertTrue(target.is_dir())
            self.assertFalse(source.exists())
