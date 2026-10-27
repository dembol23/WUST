"""Powtarzalne materiały testowe i deterministyczny generator do ćwiczeń.

random.Random nie nadaje się do tworzenia kluczy w prawdziwym systemie.
W tym projekcie pozwala odtworzyć pomiary na obronie.
"""
from __future__ import annotations

import random


def test_inputs(length: int, seed: int) -> dict[str, bytes]:
    if length < 1000:
        raise ValueError("Instrukcja wymaga co najmniej 1000 znaków w każdym TJ")
    rng = random.Random(seed)
    words = (
        "Lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor "
        "incididunt ut labore et dolore magna aliqua ut enim ad minim veniam quis nostrud "
        "exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat duis aute irure "
        "dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur"
    ).split()
    varied = bytearray()
    while len(varied) < length:
        varied.extend((" ".join(rng.choices(words, k=45)) + ". ").encode("ascii"))
    return {
        "jednorodny": b"A" * length,
        "sredni": (b"abcd abcd test " * (length // 15 + 1))[:length],
        "zroznicowany": bytes(varied[:length]),
    }


def periodic_inputs(length: int) -> dict[str, bytes]:
    return {name: (pattern * (length // len(pattern) + 1))[:length] for name, pattern in {
        "A": b"A", "abcd": b"abcd", "abcde": b"abcde"
    }.items()}


def deterministic_bytes(rng: random.Random, n: int) -> bytes:
    return bytes(rng.getrandbits(8) for _ in range(n))


def spec_for(algorithm: str, key_bytes: int, rng: random.Random):
    from lab3.core.crypto import CipherSpec
    bsize = 16 if algorithm == "AES" else 8
    return CipherSpec(algorithm, deterministic_bytes(rng, key_bytes), deterministic_bytes(rng, bsize))
