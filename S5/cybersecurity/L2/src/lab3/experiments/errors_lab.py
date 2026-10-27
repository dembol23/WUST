"""Zadania 2.5, 2.8 i 2.9: błędy oraz utrata bitów, bajtów i bloków TT."""
from __future__ import annotations

import random

from lab3.config import LabConfig
from lab3.core.crypto import MODES, decrypt, encrypt
from lab3.core.data import deterministic_bytes, spec_for
from lab3.core.stats import changed_positions


EXPERIMENTS = (
    ("bit", "Zamiana 1 bitu w bloku 4"),
    ("two_bits", "Bity w blokach 3 i 9"),
    ("insert_byte", "Wstawienie 1 B w bloku 5"),
    ("delete_byte", "Usunięcie 1 B w bloku 5"),
    ("insert_block", "Wstawienie 1 bloku przed 6"),
    ("delete_block", "Usunięcie bloku 6"),
)


def mutate(data: bytes, kind: str, block_bytes: int) -> tuple[bytes, int]:
    out = bytearray(data)
    if kind == "bit":
        index = 3 * block_bytes + 4
        out[index] ^= 1
        return bytes(out), index
    if kind == "two_bits":
        out[2 * block_bytes + 4] ^= 1
        out[8 * block_bytes + 4] ^= 1
        return bytes(out), 2 * block_bytes + 4
    if kind in ("insert_byte", "delete_byte"):
        offset = 4 * block_bytes + 4
        if kind == "insert_byte":
            out[offset:offset] = b"Z"
        else:
            del out[offset]
        return bytes(out), offset
    if kind in ("insert_block", "delete_block"):
        offset = 5 * block_bytes
        if kind == "insert_block":
            out[offset:offset] = bytes([0xAA]) * block_bytes
        else:
            del out[offset:offset + block_bytes]
        return bytes(out), offset
    raise ValueError(kind)


def _expected_plain(plain: bytes, kind: str, offset: int, bsize: int) -> bytes:
    """Wyrównanie na potrzeby porównania przy dodaniu/usunięciu pełnego bloku."""
    if kind == "delete_block":
        return plain[:offset] + plain[offset + bsize:]
    if kind == "insert_block":
        return plain[:offset] + b"\x00" * bsize + plain[offset:]
    return plain


def _intact_blocks(reference: bytes, recovered: bytes, block_bytes: int) -> list[int]:
    m = min(len(reference), len(recovered)) // block_bytes
    return [i + 1 for i in range(m)
            if recovered[i * block_bytes:(i + 1) * block_bytes]
            == reference[i * block_bytes:(i + 1) * block_bytes]]


def run_errors_lab(config: LabConfig) -> dict:
    rng = random.Random(config.seed + 303)
    spec = spec_for("AES", 16, rng)
    # 12 pełnych bloków, bez paddingu, aby odróżnić propagację błędów
    # od skutków losowego błędu w dopełnieniu PKCS#7.
    plaintext = (b"Officia mollit aute minim ad ea enim amet. Culpa incididunt nostrud "
                 b"dolor magna et qui eiusmod reprehenderit velit officia tempor. ")
    if len(plaintext) < 192:
        plaintext += deterministic_bytes(rng, 192 - len(plaintext))
    plain = plaintext[:192]
    rows = []
    examples = {}
    damage_masks = {}
    for mode in MODES:
        original = encrypt(plain, spec, mode, pad=False)
        assert decrypt(original, spec, mode, unpad=False) == plain
        for kind, description in EXPERIMENTS:
            changed, offset = mutate(original, kind, spec.block_bytes)
            row = {"mode": mode, "kind": kind, "description": description,
                   "cipher_len": len(changed)}
            try:
                recovered = decrypt(changed, spec, mode, unpad=False)
            except ValueError as exc:
                row.update({"status": "ODRZUCONE", "details": str(exc),
                            "intact": "—", "damaged": "—"})
                rows.append(row)
                continue
            expected = _expected_plain(plain, kind, offset, spec.block_bytes)
            intact = _intact_blocks(expected, recovered, spec.block_bytes)
            max_blocks = min(len(expected), len(recovered)) // spec.block_bytes
            damaged = [i for i in range(1, max_blocks + 1) if i not in intact]
            row.update({"status": "ODSZYFROWANO", "intact": ", ".join(map(str, intact)) or "brak",
                        "damaged": ", ".join(map(str, damaged)) or "brak",
                        "details": f"poprawnych pełnych bloków {len(intact)}/{max_blocks}"})
            if kind == "bit":
                # Dla równie długich danych porównujemy pozycyjnie.
                row["changed_bytes"] = len(changed_positions(plain, recovered))
                damage_masks[mode] = [int(a != b) for a, b in zip(plain, recovered)]
                start, end = 3 * 16, 5 * 16
                examples[mode] = {
                    "before_hex": plain[3 * 16:5 * 16].hex(" "),
                    "after_hex": recovered[3 * 16:5 * 16].hex(" "),
                    "changed_bytes": row["changed_bytes"],
                    "byte_mask_excerpt": damage_masks[mode][start:end],
                }
            rows.append(row)
    return {"rows": rows, "examples": examples,
            "plain_len": len(plain), "block_size": 16,
            "damage_masks": damage_masks,
            "spec": {"key": spec.key.hex(), "iv": spec.iv.hex()}}
