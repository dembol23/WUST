"""Zad. 1.4–1.5: czasy pomiarów pełnych i ekstrapolacji z krótkiej próbki.

Tryb szybki = REALNY pomiar próbki i OSZACOWANIE 1/2/5 MiB.
Tryb --full-benchmark = REALNY pomiar plików 1/2/5 MiB.
W raporcie nie wolno zamieniać szacunków na wyniki pomiarów.
"""
import statistics
from time import perf_counter
from lab4.core.data import file_data
from lab4.core.symmetric import generate_key, encrypt as aes_encrypt, decrypt as aes_decrypt


def _measure_rsa(key, plaintext: bytes, repeats: int) -> tuple[float, float, int]:
    """Prawdziwy pomiar wszystkich bajtów, strumieniowany, bez megabajtowego bufora TT.

    Każda porcja zawiera całkowitą liczbę maksymalnych segmentów RSA bez OAEP, więc
    łączna liczba operacji RSA jest identyczna jak przy szyfrowaniu całego pliku.
    Czas jest sumą czasów wykonywania RSA, bez czasów kopiowania dużych buforów.
    """
    enc_times, dec_times = [], []
    total_cipher_len = 0
    part_size = key.max_plaintext * 256
    for _ in range(repeats):
        encrypted_s = 0.0
        decrypted_s = 0.0
        cipher_len = 0
        for offset in range(0, len(plaintext), part_size):
            segment = plaintext[offset:offset+part_size]
            t = perf_counter()
            ciphertext = key.encrypt(segment)
            encrypted_s += perf_counter() - t
            t = perf_counter()
            recovered = key.decrypt(ciphertext)
            decrypted_s += perf_counter() - t
            assert recovered == segment
            cipher_len += len(ciphertext)
        enc_times.append(encrypted_s)
        dec_times.append(decrypted_s)
        total_cipher_len = cipher_len
    return statistics.median(enc_times), statistics.median(dec_times), total_cipher_len


def _measure_aes(plaintext: bytes, repeats: int) -> tuple[float, float, int]:
    key = generate_key()
    encrypt_s, decrypt_s, cipher_len = [], [], 0
    for _ in range(repeats):
        t = perf_counter()
        nonce, ct = aes_encrypt(plaintext, key)
        encrypt_s.append(perf_counter() - t)
        t = perf_counter()
        recovered = aes_decrypt(nonce, ct, key)
        decrypt_s.append(perf_counter() - t)
        assert recovered == plaintext
        cipher_len = len(ct) + len(nonce)
    return statistics.median(encrypt_s), statistics.median(decrypt_s), cipher_len


def run(keys: dict, size_mib: tuple[int, ...], sample_kib: int,
        full: bool, repeats: int) -> dict:
    if sample_kib < 1 or repeats < 1:
        raise ValueError('Nieprawidłowa liczba prób lub rozmiar próbki')
    if full:
        # Największy plik pierwszy: długotrwałe sesje RSA w niektórych
        # backendach wolniej odzyskują zasoby po wielu małych porcjach.
        sizes = sorted([v * 1024 * 1024 for v in size_mib], reverse=True)
    else:
        sizes = [sample_kib * 1024]
    measurements = {}
    for size in sizes:
        plain = file_data(size)
        for bits, key in keys.items():
            if full:
                print(f"  Benchmark: {size // (1024*1024)} MiB RSA-{bits}…", flush=True)
            enc, dec, clen = _measure_rsa(key, plain, repeats)
            measurements[f'RSA-{bits}:{size}'] = {
                'algorithm': f'RSA-{bits}', 'bits': bits, 'bytes': size,
                'encrypt_s': enc, 'decrypt_s': dec, 'encrypted_bytes': clen,
                'max_chunk': key.max_plaintext,
            }
        if full:
            print(f"  Benchmark: {size // (1024*1024)} MiB AES-256-GCM…", flush=True)
        enc, dec, clen = _measure_aes(plain, repeats)
        measurements[f'AES-256-GCM:{size}'] = {
            'algorithm': 'AES-256-GCM', 'bytes': size,
            'encrypt_s': enc, 'decrypt_s': dec, 'encrypted_bytes': clen,
        }
    table = []
    for size_m in size_mib:
        target = size_m * 1024 * 1024
        for alg in [f'RSA-{v}' for v in keys] + ['AES-256-GCM']:
            if full:
                row = dict(measurements[f'{alg}:{target}'])
                row['type'] = 'POMIAR'
            else:
                row = dict(measurements[f'{alg}:{sizes[0]}'])
                # Oszacowanie liniowe pomija narzut stały (istotne np. dla AES-GCM).
                # Precyzyjne porównanie wymaga --full-benchmark.
                factor = target / sizes[0]
                row['encrypt_s'] *= factor
                row['decrypt_s'] *= factor
                row['bytes'] = target
                row['encrypted_bytes'] = None
                row['type'] = 'ESTYMACJA (pomiar krótkiej próbki × rozmiar)'
            row['size_mib'] = size_m
            table.append(row)
    return {'mode': 'full' if full else 'quick', 'sample_kib': sample_kib,
            'repeats': repeats, 'measurements': measurements, 'table': table}
