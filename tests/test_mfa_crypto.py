import unittest
from cryptography.fernet import Fernet
from tools.mfa_crypto import MFAConfigurationError, encrypt_totp_secret, decrypt_totp_secret

class MFACryptoInputTests(unittest.TestCase):
    def test_non_ascii_secret_raises_configuration_error(self):
        key = Fernet.generate_key().decode("ascii")
        with self.assertRaisesRegex(MFAConfigurationError, "ASCII"):
            encrypt_totp_secret("秘密", environ={"MFA_ENCRYPTION_KEY": key})

    def test_ascii_secret_round_trips(self):
        key = Fernet.generate_key().decode("ascii")
        secret = "JBSWY3DPEHPK3PXP"
        encrypted = encrypt_totp_secret(secret, environ={"MFA_ENCRYPTION_KEY": key})
        self.assertNotEqual(encrypted, secret)
        self.assertEqual(decrypt_totp_secret(encrypted, environ={"MFA_ENCRYPTION_KEY": key}), secret)

if __name__ == "__main__":
    unittest.main()
