"""Entropia Shannona i proste statystyki empiryczne na bajtach."""
from __future__ import annotations

from collections import Counter
from math import log2


def frequencies(data: bytes) -> list[int]:
    counts = Counter(data)
    return [counts.get(i, 0) for i in range(256)]


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = frequencies(data)
    n = len(data)
    return sum(-(v / n) * log2(v / n) for v in counts if v)


def distinct_blocks(data: bytes, block_size: int) -> tuple[int, int]:
    """Analizuje tylko kompletne bloki; niepełną końcówkę ignoruje."""
    blocks = [data[i:i + block_size] for i in range(0, len(data) - len(data) % block_size, block_size)]
    return len(set(blocks)), len(blocks)


def differing_bytes(a: bytes, b: bytes) -> int:
    """Porównanie pozycyjne; nadmiarowe bajty liczone jako różne."""
    return sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))


def changed_positions(a: bytes, b: bytes) -> list[int]:
    return [i for i, (x, y) in enumerate(zip(a, b)) if x != y]


def fraction_differing_bits(a: bytes, b: bytes) -> float:
    if len(a) != len(b):
        raise ValueError("Porównanie bitowe wymaga takiej samej długości")
    if not a:
        return 0.0
    return sum((x ^ y).bit_count() for x, y in zip(a, b)) / (len(a) * 8)
