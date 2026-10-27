"""Adapter do biblioteki cryptography: algorytmy i tryby szyfrowania.

DES symulowany poprzez 3DES EDE z K1=K2=K3: E_K(D_K(E_K(P))) = E_K(P).
Jest to równoważność standardowego DES, NIE propozycja bezpiecznego wdrożenia.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.decrepit.ciphers.algorithms import TripleDES

AlgorithmName = Literal["AES", "DES"]
ModeName = Literal["ECB", "CBC", "CFB", "OFB"]
MODES: tuple[ModeName, ...] = ("ECB", "CBC", "CFB", "OFB")


@dataclass(frozen=True)
class CipherSpec:
    algorithm: AlgorithmName
    key: bytes
    iv: bytes

    @property
    def block_bytes(self) -> int:
        return 16 if self.algorithm == "AES" else 8

    def make_algorithm(self):
        if self.algorithm == "AES":
            if len(self.key) not in (16, 24, 32):
                raise ValueError("AES wymaga klucza długości 16, 24 lub 32 B")
            return algorithms.AES(self.key)
        if self.algorithm == "DES":
            if len(self.key) != 8:
                raise ValueError("DES wymaga klucza 8 B (56 bitów efektywnych)")
            return TripleDES(self.key * 3)
        raise ValueError(f"Nieznany algorytm: {self.algorithm}")

    def cipher(self, mode: ModeName) -> Cipher:
        algorithm = self.make_algorithm()
        if len(self.iv) != self.block_bytes:
            raise ValueError(f"IV musi mieć {self.block_bytes} B")
        mapping = {
            "ECB": lambda: modes.ECB(),
            "CBC": lambda: modes.CBC(self.iv),
            "CFB": lambda: modes.CFB(self.iv),  # pełny blok, NIE CFB8
            "OFB": lambda: modes.OFB(self.iv),
        }
        if mode not in mapping:
            raise ValueError(f"Nieznany tryb: {mode}")
        return Cipher(algorithm, mapping[mode]())


def encrypt(data: bytes, spec: CipherSpec, mode: ModeName, *, pad: bool = True) -> bytes:
    """Dla ECB/CBC opcjonalny PKCS#7; CFB/OFB nigdy nie dopełniają danych."""
    if mode in ("ECB", "CBC"):
        if pad:
            p = padding.PKCS7(spec.block_bytes * 8).padder()
            data = p.update(data) + p.finalize()
        elif len(data) % spec.block_bytes:
            raise ValueError("ECB/CBC bez dopełnienia: długość musi być wielokrotnością bloku")
    enc = spec.cipher(mode).encryptor()
    return enc.update(data) + enc.finalize()


def decrypt(data: bytes, spec: CipherSpec, mode: ModeName, *, unpad: bool = True) -> bytes:
    """Uszkodzona długość dla ECB/CBC => jawny błąd, bez sztucznego wyrównania."""
    if mode in ("ECB", "CBC") and len(data) % spec.block_bytes:
        raise ValueError("Długość szyfrogramu nie jest wielokrotnością rozmiaru bloku")
    dec = spec.cipher(mode).decryptor()
    plain = dec.update(data) + dec.finalize()
    if mode in ("ECB", "CBC") and unpad:
        u = padding.PKCS7(spec.block_bytes * 8).unpadder()
        return u.update(plain) + u.finalize()
    return plain
