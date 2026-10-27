"""Zadania 1.1–1.2: TJ/TT, długości i wartości klucza oraz entropia."""
from __future__ import annotations

import random
from statistics import mean, stdev

from lab3.config import LabConfig
from lab3.core.crypto import CipherSpec, encrypt
from lab3.core.data import deterministic_bytes, spec_for, test_inputs
from lab3.core.stats import distinct_blocks, entropy, fraction_differing_bits


def run_entropy_lab(config: LabConfig) -> dict:
    rng = random.Random(config.seed + 101)
    inputs = test_inputs(config.text_length, config.seed)
    samples = []
    histogram_groups: dict[str, dict[str, bytes]] = {
        name: {"Tekst jawny (TJ)": data} for name, data in inputs.items()
    }

    for algorithm, key_bytes in (("AES", 16), ("DES", 8)):
        spec = spec_for(algorithm, key_bytes, rng)
        for name, plain in inputs.items():
            ciphers = {mode: encrypt(plain, spec, mode) for mode in ("ECB", "CBC")}
            ecb_blocks = distinct_blocks(ciphers["ECB"], spec.block_bytes)
            samples.append({
                "algorithm": algorithm, "plain_kind": name, "plain_len": len(plain),
                "h_plain": entropy(plain), "h_ecb": entropy(ciphers["ECB"]),
                "h_cbc": entropy(ciphers["CBC"]),
                "ecb_blocks": f"{ecb_blocks[0]}/{ecb_blocks[1]}",
            })
            histogram_groups[name][f"{algorithm}-{'128' if algorithm == 'AES' else '56'} ECB"] = ciphers["ECB"]
            histogram_groups[name][f"{algorithm}-{'128' if algorithm == 'AES' else '56'} CBC"] = ciphers["CBC"]

    source = inputs["zroznicowany"]
    # Klucze różnią się; IV pozostaje stały we WSZYSTKICH próbach,
    # aby eksperyment izolował zmiany klucza.
    key_tests = []
    for algorithm, key_lengths in (("AES", [16, 24, 32]), ("DES", [8])):
        block_size = 16 if algorithm == "AES" else 8
        shared_iv = deterministic_bytes(rng, block_size)
        for n in key_lengths:
            values = [entropy(encrypt(source, CipherSpec(algorithm, deterministic_bytes(rng, n), shared_iv), "CBC"))
                      for _ in range(config.key_trials)]
            key_tests.append({
                "algorithm": algorithm,
                "key_label": f"{8 * n} (efektywnie 56)" if algorithm == "DES" else str(8 * n),
                "trials": len(values), "mean": mean(values), "std": stdev(values),
            })

    fixed_iv = deterministic_bytes(rng, 16)
    base_key = deterministic_bytes(rng, 16)
    modified_key = bytearray(base_key)
    modified_key[0] ^= 1
    first = encrypt(source, CipherSpec("AES", base_key, fixed_iv), "CBC")
    second = encrypt(source, CipherSpec("AES", bytes(modified_key), fixed_iv), "CBC")
    key_bit = {
        "h_first": entropy(first), "h_second": entropy(second),
        "bits_changed_percent": 100 * fraction_differing_bits(first, second),
        "key_first_hex": base_key.hex(), "key_second_hex": bytes(modified_key).hex(),
        "iv_hex": fixed_iv.hex(),
    }

    # Cztery charakterystyczne klucze; TEN SAM tekst i IV we wszystkich próbach.
    # Pokazujemy każdy z czterech rodzajów klucza na własnym histogramie.
    # We wszystkich próbach tekst jawny i IV są identyczne.
    profile_iv = deterministic_bytes(rng, 16)
    simple_zero = bytes(16)
    key_profiles = {
        "zerowy": simple_zero,
        "okresowy": b"ABCD" * 4,
        "losowy": deterministic_bytes(rng, 16),
        "jeden_bit": bytes([1]) + bytes(15),
    }
    zero_cipher = encrypt(source, CipherSpec("AES", simple_zero, profile_iv), "CBC")
    profile_rows = []
    profile_histograms = {}
    for name, key in key_profiles.items():
        ciphertext = encrypt(source, CipherSpec("AES", key, profile_iv), "CBC")
        profile_rows.append({
            "kind": name, "key_hex": key.hex(), "h_cipher": entropy(ciphertext),
            "h_plain": entropy(source),
            "bits_vs_zero_percent": 100 * fraction_differing_bits(zero_cipher, ciphertext),
        })
        label = {"zerowy": "zerowy", "okresowy": "okresowy",
                 "losowy": "losowy", "jeden_bit": "jeden ustawiony bit"}[name]
        profile_histograms[f"AES-128 CBC: klucz {label}"] = ciphertext

    random_baseline = [entropy(deterministic_bytes(rng, len(first))) for _ in range(config.reference_trials)]
    return {
        "rows": samples,
        "histogram_groups": histogram_groups,
        "keys": key_tests,
        "bit_change": key_bit,
        "key_profiles": profile_rows,
        "key_profile_iv": profile_iv.hex(),
        "key_profile_histograms": profile_histograms,
        "random_reference": {"mean": mean(random_baseline), "std": stdev(random_baseline),
                             "length": len(first), "n": len(random_baseline)},
        "inputs": inputs,
    }


def classical_example() -> dict:
    """Porównanie zachowania entropii na TYM SAMYM alfabecie A–Z."""
    original = b"KRYPTOGRAFIAJESTCIEKAWAKRYPTOGRAFIAJESTCIEKAWA" * 23
    caesar = bytes(((x - 65 + 3) % 26) + 65 for x in original)
    key = b"KRYPTON"
    vigenere = bytes(((x - 65 + key[i % len(key)] - 65) % 26) + 65
                     for i, x in enumerate(original))
    return {"plain": entropy(original), "caesar": entropy(caesar),
            "vigenere": entropy(vigenere)}
