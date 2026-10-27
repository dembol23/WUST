"""Zadanie 2.6: badanie okresu dla kryptogramów z instrukcji laboratorium.

Dane są dosłownie przepisane z instrukcji (plik examples/kryptogramy.txt).
Nie naprawiamy samoczynnie błędnego zapisu hex.
"""
from __future__ import annotations

from pathlib import Path

from lab3.core.stats import distinct_blocks


def minimal_period(items: list[bytes]) -> int | None:
    """Najmniejszy okres sekwencji pełnych bloków (w tym także niepełne powtórzenie)."""
    if not items:
        return None
    for period in range(1, len(items) + 1):
        if all(items[i] == items[i % period] for i in range(len(items))):
            return period
    return len(items)


def analyze_hex(raw: str) -> dict:
    clean = "".join(raw.split()).lower()
    if not clean:
        return {"error": "Pusty kryptogram", "hex_digits": 0}
    if len(clean) % 2:
        return {"error": "Nieparzysta liczba cyfr hex — brak jednego półbajtu",
                "hex_digits": len(clean)}
    try:
        data = bytes.fromhex(clean)
    except ValueError:
        return {"error": "Zapis zawiera niepoprawny znak hex", "hex_digits": len(clean)}
    candidates = []
    for block_bytes in (8, 16):
        complete = len(data) // block_bytes
        blocks = [data[i * block_bytes:(i + 1) * block_bytes] for i in range(complete)]
        unique, _ = distinct_blocks(data, block_bytes)
        candidates.append({"block_bytes": block_bytes, "total": complete,
                           "trailing_bytes": len(data) % block_bytes,
                           "unique": unique, "period": minimal_period(blocks)})
    return {"bytes": len(data), "candidates": candidates}


def load_samples(path: Path) -> dict[str, str]:
    samples: dict[str, list[str]] = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.endswith(":"):
            current = stripped[:-1]
            samples[current] = []
        elif current is not None:
            samples[current].append(stripped)
        else:
            raise ValueError("Nieznana struktura przykładów kryptogramu")
    if set(samples) != {"a", "b", "c"}:
        raise ValueError("Plik musi zawierać kryptogramy a, b, c")
    return {k: "\n".join(v) for k, v in samples.items()}


def run_identification(path: Path) -> dict:
    return {name: analyze_hex(raw) for name, raw in load_samples(path).items()}
