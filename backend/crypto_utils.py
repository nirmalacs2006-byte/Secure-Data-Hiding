"""
crypto_utils.py
AES-256-GCM encryption/decryption with password-based key derivation
(PBKDF2-HMAC-SHA256). Uses the `cryptography` library -- audited,
production-grade AES (hardware-accelerated via OpenSSL under the hood).

GCM mode is used (not CBC) because it provides AUTHENTICATED encryption:
if the wrong password is used, or the ciphertext was corrupted/tampered
with, decryption fails loudly with an exception instead of silently
returning garbage. This matters a lot here, because garbage plaintext
recovered from a steganography extraction step could otherwise look like
a "successful but wrong" decrypt.

Output format (all stored inline as one bytes blob, fed to BPCS as the
payload):

    SALT (16 bytes)  -- PBKDF2 salt, unique per encryption
    NONCE (12 bytes) -- GCM nonce, unique per encryption
    CIPHERTEXT (...) -- AES-256-GCM ciphertext, includes the 16-byte
                         authentication tag appended at the end
                         (this is how `cryptography`'s AESGCM works)
"""

import os
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

PBKDF2_ITERATIONS = 200_000
SALT_LEN = 16
NONCE_LEN = 12
KEY_LEN = 32  # AES-256


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LEN,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))


def encrypt_message(plaintext: str, password: str) -> bytes:
    """
    Encrypt a UTF-8 text message with a password.
    Returns: salt(16) + nonce(12) + ciphertext_with_tag(...)
    """
    if not password:
        raise ValueError("Password must not be empty.")
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = _derive_key(password, salt)

    aesgcm = AESGCM(key)
    plaintext_bytes = plaintext.encode("utf-8")
    ciphertext = aesgcm.encrypt(nonce, plaintext_bytes, associated_data=None)

    return salt + nonce + ciphertext


def decrypt_message(blob: bytes, password: str) -> str:
    """
    Decrypt a blob produced by encrypt_message(). Raises ValueError with a
    clear message if the password is wrong or the data is corrupted/tampered.
    """
    if len(blob) < SALT_LEN + NONCE_LEN:
        raise ValueError("Encrypted data is too short / malformed.")

    salt = blob[:SALT_LEN]
    nonce = blob[SALT_LEN:SALT_LEN + NONCE_LEN]
    ciphertext = blob[SALT_LEN + NONCE_LEN:]

    key = _derive_key(password, salt)
    aesgcm = AESGCM(key)

    try:
        plaintext_bytes = aesgcm.decrypt(nonce, ciphertext, associated_data=None)
    except InvalidTag:
        raise ValueError(
            "Decryption failed: wrong password, or the hidden data was "
            "corrupted/tampered with."
        )

    return plaintext_bytes.decode("utf-8")
