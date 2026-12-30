"""Regression coverage for multipart upload parser edge cases.

These tests intentionally exercise Starlette's parser with synthetic wire bodies.
They are intended to run with the python-multipart 0.0.37 dependency proposal.
"""
import unittest

from starlette.datastructures import Headers
from starlette.formparsers import MultiPartException, MultiPartParser


BOUNDARY = "ai2-synthetic-boundary"


async def _stream(payload: bytes):
    yield payload


def _body(parts: bytes) -> bytes:
    return (
        b"--" + BOUNDARY.encode() + b"\r\n" + parts
        + b"--" + BOUNDARY.encode() + b"--\r\n"
    )


class MultipartUploadParserRegressionTests(unittest.IsolatedAsyncioTestCase):
    async def _parse(self, payload: bytes):
        headers = Headers({
            "content-type": f"multipart/form-data; boundary={BOUNDARY}",
            "content-length": str(len(payload)),
        })
        return await MultiPartParser(headers, _stream(payload)).parse()

    async def test_empty_file_part_does_not_hide_following_valid_file(self):
        payload = _body(
            b'Content-Disposition: form-data; name="files"; filename="empty.pdf"\r\n'
            b"Content-Type: application/pdf\r\n\r\n"
            b"\r\n"
            b"--" + BOUNDARY.encode() + b"\r\n"
            b'Content-Disposition: form-data; name="files"; filename="matter.pdf"\r\n'
            b"Content-Type: application/pdf\r\n\r\n"
            b"%PDF-synthetic\r\n"
        )
        form = await self._parse(payload)
        files = form.getlist("files")
        self.assertEqual(len(files), 2)
        self.assertEqual(files[0].filename, "empty.pdf")
        self.assertEqual(await files[0].read(), b"")
        self.assertEqual(files[1].filename, "matter.pdf")
        self.assertEqual(await files[1].read(), b"%PDF-synthetic")

    async def test_bare_lf_in_part_header_value_is_rejected(self):
        payload = _body(
            b'Content-Disposition: form-data; name="file"; filename="matter.pdf"\r\n'
            b"X-Synthetic: first\nsecond\r\n"
            b"Content-Type: application/pdf\r\n\r\n"
            b"%PDF-synthetic\r\n"
        )
        with self.assertRaises(MultiPartException):
            await self._parse(payload)


if __name__ == "__main__":
    unittest.main()
