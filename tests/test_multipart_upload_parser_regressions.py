"""Regression coverage for multipart upload parser edge cases.

Synthetic wire bodies exercise Starlette's parser on the python-multipart 0.0.37 branch.
"""
import unittest

from starlette.datastructures import Headers
from starlette.formparsers import MultiPartException, MultiPartParser

BOUNDARY = "ai2-synthetic-boundary"
DELIMITER = b"--" + BOUNDARY.encode()


async def _stream(payload: bytes):
    yield payload


async def _parse(payload: bytes):
    headers = Headers({
        "content-type": f"multipart/form-data; boundary={BOUNDARY}",
        "content-length": str(len(payload)),
    })
    return await MultiPartParser(headers, _stream(payload)).parse()


class MultipartUploadParserRegressionTests(unittest.IsolatedAsyncioTestCase):
    async def test_empty_file_part_does_not_hide_following_valid_file(self):
        payload = (
            DELIMITER + b"\r\n"
            + b'Content-Disposition: form-data; name="files"; filename="empty.pdf"\r\n'
            + b"Content-Type: application/pdf\r\n\r\n"
            + DELIMITER + b"\r\n"
            + b'Content-Disposition: form-data; name="files"; filename="matter.pdf"\r\n'
            + b"Content-Type: application/pdf\r\n\r\n"
            + b"%PDF-synthetic\r\n"
            + DELIMITER + b"--\r\n"
        )
        form = await _parse(payload)
        files = form.getlist("files")
        self.assertEqual(len(files), 2)
        self.assertEqual(files[0].filename, "empty.pdf")
        self.assertEqual(await files[0].read(), b"")
        self.assertEqual(files[1].filename, "matter.pdf")
        self.assertEqual(await files[1].read(), b"%PDF-synthetic")

    async def test_preamble_and_transport_padding_before_first_boundary_are_accepted(self):
        payload = (
            b"Synthetic multipart preamble that must be ignored\\r\\n"
            + DELIMITER + b"   \\r\\n"
            + b'Content-Disposition: form-data; name="file"; filename="matter.pdf"\\r\\n'
            + b"Content-Type: application/pdf\\r\\n\\r\\n"
            + b"%PDF-synthetic\\r\\n"
            + DELIMITER + b"--\\r\\n"
        )
        form = await _parse(payload)
        uploaded = form["file"]
        self.assertEqual(uploaded.filename, "matter.pdf")
        self.assertEqual(await uploaded.read(), b"%PDF-synthetic")

    async def test_bare_lf_in_part_header_value_is_rejected(self):
        payload = (
            DELIMITER + b"\r\n"
            + b'Content-Disposition: form-data; name="file"; filename="matter.pdf"\r\n'
            + b"X-Synthetic: first\nsecond\r\n"
            + b"Content-Type: application/pdf\r\n\r\n"
            + b"%PDF-synthetic\r\n"
            + DELIMITER + b"--\r\n"
        )
        with self.assertRaises(MultiPartException):
            await _parse(payload)


if __name__ == "__main__":
    unittest.main()
