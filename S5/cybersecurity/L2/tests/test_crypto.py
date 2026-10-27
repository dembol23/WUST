import pytest
from lab3.core.crypto import CipherSpec, decrypt, encrypt, MODES


@pytest.mark.parametrize("algo,key,iv", [
    ("AES", bytes(range(16)), bytes(range(16))),
    ("AES", bytes(range(32)), bytes(range(16))),
    ("DES", bytes.fromhex("133457799bbcdff1"), bytes(range(8))),
])
@pytest.mark.parametrize("mode", MODES)
def test_roundtrip_with_padding(algo, key, iv, mode):
    spec = CipherSpec(algo, key, iv)
    source = b"abc" * 79 + b"!"
    assert decrypt(encrypt(source, spec, mode), spec, mode) == source


def test_des_known_vector():
    spec = CipherSpec("DES", bytes.fromhex("133457799bbcdff1"), bytes(8))
    assert encrypt(bytes.fromhex("0123456789abcdef"), spec, "ECB", pad=False).hex() == "85e813540f0ab405"


@pytest.mark.parametrize("mode", ("ECB", "CBC"))
def test_misaligned_ciphertext_rejected(mode):
    spec = CipherSpec("AES", bytes(range(16)), bytes(range(16)))
    ct = encrypt(b"A" * 192, spec, mode, pad=False)
    with pytest.raises(ValueError, match="wielokrotnością"):
        decrypt(ct[:-1], spec, mode, unpad=False)


def test_key_length_validation():
    spec = CipherSpec("AES", b"123", bytes(16))
    with pytest.raises(ValueError):
        encrypt(b"hi", spec, "CBC")
