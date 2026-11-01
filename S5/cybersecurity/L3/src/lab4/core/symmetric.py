"""AES-256-GCM do porównania czasów; uwierzytelnione szyfrowanie."""
import secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def generate_key() -> bytes:
    return AESGCM.generate_key(bit_length=256)


def encrypt(data: bytes, key: bytes, nonce: bytes | None = None) -> tuple[bytes, bytes]:
    nonce = secrets.token_bytes(12) if nonce is None else nonce
    return nonce, AESGCM(key).encrypt(nonce, data, None)


def decrypt(nonce: bytes, ciphertext: bytes, key: bytes) -> bytes:
    return AESGCM(key).decrypt(nonce, ciphertext, None)
