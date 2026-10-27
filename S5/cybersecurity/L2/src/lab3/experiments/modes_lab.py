"""Zadania 2.1–2.4 i 2.7: okresowe TJ, tryby, pierwsze bloki TT."""
from __future__ import annotations

import random

from lab3.config import LabConfig
from lab3.core.crypto import MODES, encrypt
from lab3.core.data import periodic_inputs, spec_for, test_inputs
from lab3.core.stats import distinct_blocks, entropy


def run_modes_lab(config: LabConfig) -> dict:
    rng = random.Random(config.seed + 202)
    spec = spec_for("AES", 16, rng)
    rows = []
    histogram_groups: dict[str, dict[str, bytes]] = {}
    preview = {}
    block_visual_data = {}
    plain_preview = []
    for text_kind, plain in periodic_inputs(config.periodic_length).items():
        for mode in MODES:
            cipher = encrypt(plain, spec, mode)
            distinct, total = distinct_blocks(cipher, 16)
            rows.append({
                "text_kind": text_kind, "mode": mode, "h_plain": entropy(plain),
                "h_cipher": entropy(cipher), "distinct": distinct, "blocks": total,
                "size": len(cipher), "prefix": cipher[:16].hex(),
            })
            if text_kind == "abcd":
                plain_preview = [plain[i:i + 16].hex() for i in range(0, 48, 16)]
                preview[mode] = [cipher[i:i + 16].hex() for i in range(0, 48, 16)]
                block_visual_data[mode] = [cipher[i:i + 16].hex() for i in range(0, min(len(cipher), 16 * 12), 16)]
                if "okresowy" not in histogram_groups:
                    histogram_groups["okresowy"] = {"TJ: abcdabcd…": plain}
                histogram_groups["okresowy"][f"TT: AES-{mode}"] = cipher
    varied_plain = test_inputs(config.periodic_length, config.seed)["zroznicowany"]
    varied_rows = []
    histogram_groups["zroznicowany"] = {"TJ: tekst zróżnicowany": varied_plain}
    for mode in MODES:
        ct = encrypt(varied_plain, spec, mode)
        u, n = distinct_blocks(ct, 16)
        varied_rows.append({"mode": mode, "h_plain": entropy(varied_plain),
                            "h_cipher": entropy(ct), "distinct": u, "blocks": n})
        histogram_groups["zroznicowany"][f"TT: AES-{mode}"] = ct
    return {"rows": rows, "varied_rows": varied_rows, "histogram_groups": histogram_groups, "preview": preview,
            "block_visual_data": block_visual_data, "plain_preview": plain_preview,
            "spec": {"key": spec.key.hex(), "iv": spec.iv.hex(), "cfb_segment_bits": 128}}
