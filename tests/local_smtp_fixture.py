"""Single-delivery TLS SMTP receiver over an isolated socket pair."""
import socket
import ssl
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email import policy
from email.parser import BytesParser
from unittest.mock import patch

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec


def _receive(server, connection):
    with server.wrap_socket(connection, server_side=True) as channel, channel.makefile("rb") as reader:
        channel.sendall(b"220 smtp.example.test ready\r\n")
        message = None
        while line := reader.readline():
            command = line.split()[0].upper()
            if command == b"EHLO":
                response = b"250-smtp.example.test\r\n250 AUTH PLAIN"
            elif command == b"AUTH":
                response = b"235 accepted"
            elif command in (b"MAIL", b"RCPT"):
                response = b"250 OK"
            elif command == b"DATA":
                channel.sendall(b"354 continue\r\n")
                data = bytearray()
                while line := reader.readline():
                    if line == b".\r\n":
                        break
                    data.extend(line)
                message = BytesParser(policy=policy.default).parsebytes(bytes(data))
                response = b"250 queued"
            elif command == b"QUIT":
                channel.sendall(b"221 bye\r\n")
                return message
            else:
                raise AssertionError("Unexpected SMTP command")
            channel.sendall(response + b"\r\n")


@contextmanager
def local_inbox(directory):
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "smtp.example.test")])
    now = datetime.now(timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - timedelta(minutes=1))
            .not_valid_after(now + timedelta(minutes=10))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName("smtp.example.test")]), critical=False)
            .sign(key, hashes.SHA256()))
    pem = cert.public_bytes(serialization.Encoding.PEM)
    path = directory / "test-server.pem"
    path.write_bytes(pem + key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                              serialization.NoEncryption()))
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.load_cert_chain(path)
    client = ssl.create_default_context(cadata=pem.decode())
    sender, receiver = socket.socketpair()
    sender.settimeout(5)
    receiver.settimeout(5)
    with sender, receiver, ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(_receive, server, receiver)
        with patch("socket.create_connection", return_value=sender) as connect, \
                patch("ssl.create_default_context", return_value=client):
            yield future
            connect.assert_called_once()
