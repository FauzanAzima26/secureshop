import os
import base64
from dotenv import load_dotenv
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

load_dotenv()

key_string = os.environ.get("ENCRYPTION_KEY")

if not key_string:
    raise RuntimeError("ENCRYPTION_KEY belum diatur")

KEY = base64.b64decode(key_string)
aesgcm = AESGCM(KEY)


def encrypt_address(address):
    """Mengenkripsi alamat menggunakan AES-GCM."""
    nonce = os.urandom(12)

    ciphertext = aesgcm.encrypt(
        nonce,
        address.encode("utf-8"),
        None
    )

    return (
        base64.b64encode(ciphertext).decode("utf-8"),
        base64.b64encode(nonce).decode("utf-8")
    )


def decrypt_address(ciphertext, nonce):
    """Mengembalikan ciphertext menjadi alamat asli."""
    ciphertext_bytes = base64.b64decode(ciphertext)
    nonce_bytes = base64.b64decode(nonce)

    plaintext = aesgcm.decrypt(
        nonce_bytes,
        ciphertext_bytes,
        None
    )

    return plaintext.decode("utf-8")
