"""Zadanie 2.11: konkretna próba deszyfrowania CBC po fragmentach."""
from __future__ import annotations

import random

from lab3.config import LabConfig
from lab3.core.crypto import CipherSpec, decrypt, encrypt
from lab3.core.data import deterministic_bytes, spec_for


def run_parallel_lab(config: LabConfig) -> dict:
    rng = random.Random(config.seed + 404)
    spec = spec_for("AES", 16, rng)
    plaintext = deterministic_bytes(rng, 16 * 12)
    ciphertext = encrypt(plaintext, spec, "CBC", pad=False)
    chunks = [ciphertext[i:i + 3 * 16] for i in range(0, len(ciphertext), 3 * 16)]
    fragment_results = []
    for i, chunk in enumerate(chunks):
        iv = spec.iv if i == 0 else ciphertext[i * 3 * 16 - 16:i * 3 * 16]
        fragment_spec = CipherSpec("AES", spec.key, iv)
        fragment_results.append(decrypt(chunk, fragment_spec, "CBC", unpad=False))
    return {
        "plaintext_bytes": len(plaintext), "chunks": len(chunks),
        "block_bytes": 16, "bytes_per_chunk": 48,
        "cbc_decryption_matches": b"".join(fragment_results) == plaintext,
    }
