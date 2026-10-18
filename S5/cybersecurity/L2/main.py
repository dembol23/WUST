#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Laboratorium nr 3 - Blokowe algorytmy szyfrowania (zamiennik CrypTool / encode-decode.com)

Uruchomienie:
    pip install pycryptodome numpy matplotlib
    python crypto_lab3.py                       # wszystkie eksperymenty -> ./wyniki_lab3
    python crypto_lab3.py --length 1500 --seed 7
    python crypto_lab3.py --text-file moj_tekst.txt     # wlasny tekst "zroznicowany"
    python crypto_lab3.py --identify szyfrogram.txt     # rozpoznawanie trybu/bloku z hex (zad. 2.6)

Tryby ECB, CBC, CFB (blok pelny), CFB-8, OFB i CTR sa zaimplementowane recznie nad pojedynczym
blokiem ECB biblioteki PyCryptodome (pelna kontrola nad propagacja bledow) i na starcie
porownywane z trybami natywnymi biblioteki (selftest).

Wynik: folder wyniki_lab3 z wykresami PNG, tabelami CSV, plikami danych i raport_wyniki_lab3.md.
"""
import argparse
import csv
import math
import random
import re
from collections import Counter
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from Crypto.Cipher import AES, DES, DES3, Blowfish, CAST
from Crypto.Util.Padding import pad, unpad

OUT = Path("wyniki_lab3")

ALGS = {  # nazwa: (klasa, rozmiar bloku [B])
    "AES": (AES, 16), "DES": (DES, 8), "3DES": (DES3, 8),
    "Blowfish": (Blowfish, 8), "CAST5": (CAST, 8),
}
MODES = ["ECB", "CBC", "CFB", "CFB8", "OFB", "CTR"]
MODE_NOTE = {"CFB": "CFB (segment = pelny blok)", "CFB8": "CFB-8 (segment 8 bitow, jak w OpenSSL/PHP)"}

LOREM = ("lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore "
         "et dolore magna aliqua ut enim ad minim veniam quis nostrud exercitation ullamco laboris nisi ut "
         "aliquip ex ea commodo consequat duis aute irure dolor in reprehenderit in voluptate velit esse "
         "cillum dolore eu fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt in culpa "
         "qui officia deserunt mollit anim id est laborum").split()


# ======================================================================
# KLUCZE, TRYBY PRACY
# ======================================================================
def make_key(cls, n, rng):
    while True:
        k = rng.randbytes(n)
        if cls is DES3:
            try:
                return DES3.adjust_key_parity(k)
            except ValueError:
                continue
        return k


def ecb_obj(cls, key):
    return cls.new(key, cls.MODE_ECB)


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def blocks(data, bs):
    return [data[i:i + bs] for i in range(0, len(data), bs)]


def enc(mode, E, bs, data, iv=None, pkcs=True):
    """E - obiekt z metoda encrypt(blok). pkcs: dopelnienie PKCS#7 dla ECB/CBC."""
    if mode in ("ECB", "CBC"):
        if pkcs:
            data = pad(data, bs)
        elif len(data) % bs:
            raise ValueError("dlugosc nie jest wielokrotnoscia bloku")
    out = bytearray()
    if mode == "ECB":
        for b in blocks(data, bs):
            out += E.encrypt(b)
    elif mode == "CBC":
        prev = iv
        for b in blocks(data, bs):
            prev = E.encrypt(xor(b, prev))
            out += prev
    elif mode == "CFB":
        prev = iv
        for b in blocks(data, bs):
            c = xor(b, E.encrypt(prev))
            out += c
            if len(b) == bs:
                prev = c
    elif mode == "CFB8":
        reg = iv
        for x in data:
            c = x ^ E.encrypt(reg)[0]
            out.append(c)
            reg = reg[1:] + bytes([c])
    elif mode == "OFB":
        st = iv
        for b in blocks(data, bs):
            st = E.encrypt(st)
            out += xor(b, st)
    elif mode == "CTR":
        ctr = int.from_bytes(iv, "big")
        for i, b in enumerate(blocks(data, bs)):
            out += xor(b, E.encrypt(((ctr + i) % (1 << (8 * bs))).to_bytes(bs, "big")))
    else:
        raise ValueError(mode)
    return bytes(out)


def dec(mode, E, bs, data, iv=None, pkcs=True):
    if mode in ("ECB", "CBC") and len(data) % bs:
        raise ValueError("dlugosc szyfrogramu nie jest wielokrotnoscia bloku")
    out = bytearray()
    if mode == "ECB":
        for b in blocks(data, bs):
            out += E.decrypt(b)
    elif mode == "CBC":
        prev = iv
        for b in blocks(data, bs):
            out += xor(E.decrypt(b), prev)
            prev = b
    elif mode == "CFB":
        prev = iv
        for b in blocks(data, bs):
            out += xor(b, E.encrypt(prev))
            if len(b) == bs:
                prev = b
    elif mode == "CFB8":
        reg = iv
        for c in data:
            out.append(c ^ E.encrypt(reg)[0])
            reg = reg[1:] + bytes([c])
    elif mode in ("OFB", "CTR"):
        return enc(mode, E, bs, data, iv, pkcs)  # strumieniowe: deszyfrowanie = szyfrowanie
    else:
        raise ValueError(mode)
    out = bytes(out)
    if mode in ("ECB", "CBC") and pkcs:
        out = unpad(out, bs)
    return out


def dec_lenient(mode, E, bs, data, iv):
    """Deszyfrowanie 'jak najwiecej' (bez PKCS#7): dla ECB/CBC dopelnia szyfrogram zerami do pelnego bloku."""
    note = ""
    if mode in ("ECB", "CBC") and len(data) % bs:
        data = data + b"\x00" * (-len(data) % bs)
        note = f"dł. ≠ k·{bs} B – wypełniono zerami"
    return dec(mode, E, bs, data, iv, pkcs=False), note


def selftest():
    rng = random.Random(1)
    data = rng.randbytes(100)
    for name in ("AES", "DES", "3DES", "Blowfish", "CAST5"):
        cls, bs = ALGS[name]
        key = make_key(cls, {"AES": 16, "DES": 8, "3DES": 24, "Blowfish": 16, "CAST5": 16}[name], rng)
        iv = rng.randbytes(bs)
        E = ecb_obj(cls, key)
        lib = {
            "ECB": cls.new(key, cls.MODE_ECB).encrypt(pad(data, bs)),
            "CBC": cls.new(key, cls.MODE_CBC, iv=iv).encrypt(pad(data, bs)),
            "CFB": cls.new(key, cls.MODE_CFB, iv=iv, segment_size=bs * 8).encrypt(data),
            "CFB8": cls.new(key, cls.MODE_CFB, iv=iv, segment_size=8).encrypt(data),
            "OFB": cls.new(key, cls.MODE_OFB, iv=iv).encrypt(data),
            "CTR": cls.new(key, cls.MODE_CTR, nonce=b"", initial_value=iv).encrypt(data),
        }
        for m in MODES:
            mine = enc(m, E, bs, data, iv)
            assert mine == lib[m], f"niezgodność {name}-{m}"
            assert dec(m, E, bs, mine, iv) == data, f"deszyfrowanie {name}-{m}"
    print("[selftest] 6 trybów × 5 algorytmów: zgodne z biblioteką i odwracalne  OK")


# ======================================================================
# NARZEDZIA ANALIZY
# ======================================================================
def entropy(data):
    c, n = Counter(data), len(data)
    return abs(-sum(v / n * math.log2(v / n) for v in c.values())) if n else 0.0


def chi2_bytes(data):
    n = len(data)
    exp = n / 256
    c = Counter(data)
    return sum((c.get(i, 0) - exp) ** 2 / exp for i in range(256))


_baseline_cache = {}


def baseline(n, trials=300):
    """Entropia losowych bajtow tej samej dlugosci: (srednia, odch. std.)."""
    if n not in _baseline_cache:
        r = random.Random(12345)
        v = [entropy(r.randbytes(n)) for _ in range(trials)]
        _baseline_cache[n] = (float(np.mean(v)), float(np.std(v)))
    return _baseline_cache[n]


def block_stats(data, bs):
    bl = blocks(data, bs)
    bl = [b for b in bl if len(b) == bs]
    return len(set(bl)), len(bl)


def lorem_text(n, rng):
    out = []
    while sum(len(w) + 1 for w in out) < n + 20:
        k = rng.randint(6, 14)
        s = [rng.choice(LOREM) for _ in range(k)]
        s[0] = s[0].capitalize()
        s[-1] += "."
        out += s
    return " ".join(out)[:n].encode()


def unique_lorem(n, seed, w=8):
    """Tekst lorem, w ktorym kazde okno w-bajtowe wystepuje tylko raz (potrzebne do rzetelnej metryki odzyskania)."""
    while True:
        t = lorem_text(n, random.Random(seed))
        wins = [t[i:i + w] for i in range(len(t) - w + 1)]
        if len(set(wins)) == len(wins):
            return t
        seed += 1


def show_text(b, width=48):
    s = "".join(chr(x) if 32 <= x < 127 else "·" for x in b)
    return "\n".join(s[i:i + width] for i in range(0, len(s), width))


def compress_ranges(nums):
    if not nums:
        return "–"
    out, s, p = [], nums[0], nums[0]
    for x in nums[1:]:
        if x == p + 1:
            p = x
            continue
        out.append(f"{s}" if s == p else f"{s}-{p}")
        s = p = x
    out.append(f"{s}" if s == p else f"{s}-{p}")
    return ",".join(out)


def damaged_blocks(orig, new, bs):
    nb = math.ceil(max(len(orig), len(new)) / bs)
    return [k + 1 for k in range(nb) if orig[k * bs:(k + 1) * bs] != new[k * bs:(k + 1) * bs]]


def bytes_diff(orig, new):
    return sum(a != b for a, b in zip(orig, new)) + abs(len(orig) - len(new))


def bit_diff_frac(a, b):
    n = min(len(a), len(b))
    if n == 0:
        return 0.0
    d = sum(bin(x ^ y).count("1") for x, y in zip(a[:n], b[:n]))
    return d / (8 * n)


def recovered_fraction(orig, new, w=8):
    if not new or len(orig) < w:
        return 0.0
    cov = bytearray(len(orig))
    for i in range(len(orig) - w + 1):
        if orig[i:i + w] in new:
            for j in range(i, i + w):
                cov[j] = 1
    return sum(cov) / len(orig)


# ======================================================================
# RAPORT
# ======================================================================
class Report:
    def __init__(self):
        self.lines = []

    def h(self, title, lvl=2):
        self.lines += ["", "#" * lvl + " " + title, ""]
        print("\n" + "=" * 72 + f"\n{title}\n" + "=" * 72)

    def p(self, text):
        self.lines += [text, ""]
        print(text)

    def code(self, text):
        self.lines += ["```", text, "```", ""]
        print(text)

    def table(self, name, headers, rows):
        rows = [[(f"{c:.4f}" if isinstance(c, float) else str(c)) for c in r] for r in rows]
        with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(headers)
            w.writerows(rows)
        md = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
        md += ["| " + " | ".join(r) + " |" for r in rows]
        self.lines += md + [""]
        print("\n".join(md))

    def fig(self, fname, caption):
        self.lines += [f"![{caption}]({fname})", f"*{caption}*", ""]
        print(f"[wykres] {fname}")

    def save(self):
        (OUT / "raport_wyniki_lab3.md").write_text("\n".join(self.lines), encoding="utf-8")


def hist256(ax, data, title):
    c = Counter(data)
    ax.bar(range(256), [c.get(i, 0) / len(data) * 100 for i in range(256)], width=1.0)
    ax.set_title(title, fontsize=8)
    ax.set_xlim(-1, 256)
    ax.tick_params(labelsize=6)


# ======================================================================
# ZADANIE 1.1 / 1.6 - 1.9
# ======================================================================
def task1_entropy(R, texts, rng, alg_names):
    R.h("Zadanie 1.1 – entropia tekstu jawnego (TJ) i tajnego (TT)")
    n = len(next(iter(texts.values())))
    R.p(f"Długość każdego TJ: {n} znaków (bajtów). Entropia liczona na bajtach (0–8 bit/bajt). "
        f"Szyfrogram ma długość {n}–{n + 16} B; dla ECB/CBC dodano dopełnienie PKCS#7.")
    bm, bsd = baseline(n + 16)
    R.p(f"Wartość odniesienia: losowe bajty tej samej długości mają H = {bm:.3f} ± {bsd:.3f} bit/bajt "
        f"(nie 8,000 – próbka jest skończona), a χ² ≈ 255 ± 23.")
    keyinfo, rows = [], []
    for name in alg_names:
        cls, bs = ALGS[name.split("-")[0]]
        klen = int(name.split("-")[1]) // 8 if "-" in name else 8
        key = make_key(cls, klen, rng)
        iv = rng.randbytes(bs)
        keyinfo.append((name, key.hex(), iv.hex()))
        E = ecb_obj(cls, key)
        for tname, t in texts.items():
            row = [name, tname, f"{entropy(t):.3f}"]
            for m in ("ECB", "CBC", "CTR"):
                ct = enc(m, E, bs, t, iv)
                row.append(f"{entropy(ct):.3f}")
            ct_cbc = enc("CBC", E, bs, t, iv)
            ct_ecb = enc("ECB", E, bs, t, iv)
            d, tot = block_stats(ct_ecb, bs)
            row += [f"{chi2_bytes(ct_cbc):.0f}", f"{d}/{tot}"]
            rows.append(row)
    R.table("1_1_entropia", ["Algorytm", "Tekst", "H(TJ)", "H(TT) ECB", "H(TT) CBC", "H(TT) CTR",
                             "χ² (CBC)", "Różne bloki ECB"], rows)
    R.p("Klucze i IV użyte w tym eksperymencie (ziarno generatora decyduje o ich wartości):")
    R.table("1_1_klucze", ["Algorytm", "Klucz (hex)", "IV (hex)"], keyinfo)

    for name in ("AES-128", "DES-64"):
        if name not in alg_names:
            continue
        cls, bs = ALGS[name.split("-")[0]]
        klen = int(name.split("-")[1]) // 8
        key = make_key(cls, klen, random.Random(99))
        iv = bytes(range(bs))
        E = ecb_obj(cls, key)
        fig, axes = plt.subplots(len(texts), 3, figsize=(13, 2.4 * len(texts)))
        for i, (tname, t) in enumerate(texts.items()):
            hist256(axes[i][0], t, f"TJ: {tname} (H={entropy(t):.2f})")
            for j, m in enumerate(("ECB", "CBC")):
                ct = enc(m, E, bs, t, iv)
                hist256(axes[i][j + 1], ct, f"TT {name}-{m} (H={entropy(ct):.2f})")
        fig.tight_layout()
        fn = f"1_1_histogramy_{name}.png"
        fig.savefig(OUT / fn, dpi=120)
        plt.close(fig)
        R.fig(fn, f"Histogramy bajtów: TJ oraz TT ({name}, ECB i CBC)")

    # zbieznosc entropii z dlugoscia
    R.h("Zadanie 1.1 (uzupełnienie) – entropia TT a długość tekstu", 3)
    lens = [100, 300, 1000, 3000, 10000, 100000]
    cls, bs = AES, 16
    E = ecb_obj(cls, make_key(cls, 16, random.Random(5)))
    iv = bytes(range(16))
    rows, series = [], {"CBC, TJ jednorodny": [], "CBC, TJ zróżnicowany": [], "ECB, TJ jednorodny": [], "losowe bajty": []}
    r2 = random.Random(3)
    for L in lens:
        t_h = b"h" * L
        t_l = lorem_text(L, r2)
        v = [entropy(enc("CBC", E, bs, t_h, iv)), entropy(enc("CBC", E, bs, t_l, iv)),
             entropy(enc("ECB", E, bs, t_h, iv)), baseline(L)[0]]
        for k, x in zip(series, v):
            series[k].append(x)
        rows.append([L] + [f"{x:.3f}" for x in v])
    R.table("1_1_zbieznosc", ["Długość [B]", *series.keys()], rows)
    plt.figure(figsize=(7, 4))
    for k, v in series.items():
        plt.plot(lens, v, marker="o", label=k)
    plt.xscale("log")
    plt.xlabel("długość tekstu [B]")
    plt.ylabel("entropia TT [bit/bajt]")
    plt.axhline(8, color="gray", ls=":")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(OUT / "1_1_zbieznosc.png", dpi=120)
    plt.close()
    R.fig("1_1_zbieznosc.png", "Entropia TT w funkcji długości tekstu (AES-128)")
    R.p("Dla krótkich tekstów entropia nawet idealnie losowych danych jest zaniżona (max ≈ log2 N bitów); "
        "wartość 8 bit/bajt osiąga się dopiero dla długich danych. Dlatego entropię TT należy porównywać z "
        "wartością odniesienia dla losowych bajtów tej samej długości.")

    # klasyczne vs blokowe (pkt 1.5)
    R.h("Zadanie 1.5 – porównanie z szyframi klasycznymi (ten sam tekst)", 3)
    t = texts["zróżnicowany"]
    plain = "".join(c for c in t.decode().upper() if "A" <= c <= "Z")
    cez = "".join(chr((ord(c) - 65 + 3) % 26 + 65) for c in plain)
    key = "KRYPTON"
    vig = "".join(chr((ord(c) - 65 + ord(key[i % len(key)]) - 65) % 26 + 65) for i, c in enumerate(plain))
    cls, bs = AES, 16
    E = ecb_obj(cls, make_key(cls, 16, random.Random(8)))
    ct = enc("CBC", E, bs, t, bytes(16))
    rows = [
        ["Tekst jawny (litery A–Z)", f"{entropy(plain.encode()):.3f}", len(set(plain))],
        ["Cezar k=3", f"{entropy(cez.encode()):.3f}", len(set(cez))],
        [f"Vigenère (klucz {key})", f"{entropy(vig.encode()):.3f}", len(set(vig))],
        ["AES-128-CBC (bajty)", f"{entropy(ct):.3f}", len(set(ct))],
        ["Losowe bajty (ta sama dł.)", f"{baseline(len(ct))[0]:.3f}", 256],
    ]
    R.table("1_5_klasyczne_vs_blokowe", ["Szyfr", "H [bit/znak]", "Liczba różnych symboli"], rows)

    # 1.2 / 1.6 / 1.8 - dlugosc i wartosc klucza
    R.h("Zadania 1.2, 1.6, 1.8 – długość i wartość klucza a entropia TT")
    t = texts["zróżnicowany"]
    R_TR = 100
    cfg = [("AES", [16, 24, 32]), ("DES", [8]), ("3DES", [16, 24]), ("Blowfish", [5, 8, 16, 32, 56]),
           ("CAST5", [5, 10, 16])]
    bm, bsd = baseline(len(t) + 16)
    rows, labels, means, sds = [], [], [], []
    for an, kl in cfg:
        cls, bs = ALGS[an]
        for k in kl:
            v = []
            for _ in range(R_TR):
                key = make_key(cls, k, rng)
                iv = rng.randbytes(bs)
                v.append(entropy(enc("CBC", ecb_obj(cls, key), bs, t, iv)))
            bits = {"DES": 56}.get(an, k * 8)
            note = "efektywnie 56 bit (8 B z bitami parzystości)" if an == "DES" else (
                "efektywnie 112 bit" if (an == "3DES" and k == 16) else "")
            rows.append([an, f"{k * 8}" + (f" (efekt. {bits})" if an == "DES" else ""), f"{np.mean(v):.4f}",
                         f"{np.std(v):.4f}", f"{min(v):.3f}", f"{max(v):.3f}", f"{(np.mean(v) - bm) / bsd:+.2f}", note])
            labels.append(f"{an}\n{k * 8}b")
            means.append(np.mean(v))
            sds.append(np.std(v))
    R.p(f"Dla każdej pary (algorytm, długość klucza) wykonano {R_TR} szyfrowań tego samego TJ (CBC, "
        f"{len(t)} B) różnymi losowymi kluczami i IV. Odniesienie (losowe bajty): {bm:.4f} ± {bsd:.4f}. "
        "Kolumna z = (średnia − odniesienie)/σ_odniesienia.")
    R.table("1_2_dlugosc_klucza", ["Algorytm", "Klucz [bit]", "Średnie H", "σ", "min", "max", "z", "Uwagi"], rows)
    plt.figure(figsize=(11, 4))
    plt.errorbar(range(len(means)), means, yerr=sds, fmt="o", capsize=3)
    plt.axhline(bm, color="r", ls="--", label=f"losowe bajty ({bm:.3f})")
    plt.axhspan(bm - bsd, bm + bsd, color="r", alpha=0.1)
    plt.xticks(range(len(labels)), labels, fontsize=7)
    plt.ylabel("H(TT) [bit/bajt]")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUT / "1_2_dlugosc_klucza.png", dpi=120)
    plt.close()
    R.fig("1_2_dlugosc_klucza.png", "Entropia TT dla różnych algorytmów i długości klucza (średnia ± σ)")

    # wartosc klucza
    R.h("Wartość klucza (1.8): klucze „specjalne” i zmiana jednego bitu klucza", 3)
    cls, bs = AES, 16
    iv = bytes(range(16))
    special = {"same zera": bytes(16), "same 0xFF": b"\xff" * 16, "ASCII 'AAAA…'": b"A" * 16,
               "0,1,2,…,15": bytes(range(16)), "losowy": make_key(cls, 16, rng)}
    rows = []
    for nm, k in special.items():
        ct = enc("CBC", ecb_obj(cls, k), bs, t, iv)
        rows.append(["AES-128", nm, k.hex(), f"{entropy(ct):.4f}", f"{chi2_bytes(ct):.0f}"])
    weak = {"słaby 0101…01": bytes.fromhex("0101010101010101"), "słaby FEFE…FE": bytes.fromhex("FEFEFEFEFEFEFEFE"),
            "słaby E0E0E0E0F1F1F1F1": bytes.fromhex("E0E0E0E0F1F1F1F1"),
            "słaby 1F1F1F1F0E0E0E0E": bytes.fromhex("1F1F1F1F0E0E0E0E"), "losowy": make_key(DES, 8, rng)}
    iv8 = bytes(range(8))
    for nm, k in weak.items():
        E = ecb_obj(DES, k)
        ct = enc("CBC", E, 8, t, iv8)
        x = rng.randbytes(8)
        inv = "E(E(x)) = x" if E.encrypt(E.encrypt(x)) == x else "E(E(x)) ≠ x"
        rows.append(["DES", nm + f" [{inv}]", k.hex(), f"{entropy(ct):.4f}", f"{chi2_bytes(ct):.0f}"])
    R.table("1_8_wartosc_klucza", ["Algorytm", "Klucz", "Klucz (hex)", "H(TT) CBC", "χ²"], rows)
    k0 = make_key(cls, 16, random.Random(11))
    k1 = bytearray(k0)
    k1[0] ^= 1
    c0 = enc("CBC", ecb_obj(cls, k0), bs, t, iv)
    c1 = enc("CBC", ecb_obj(cls, bytes(k1)), bs, t, iv)
    R.p(f"Zmiana jednego bitu klucza AES-128: H(TT) = {entropy(c0):.4f} → {entropy(c1):.4f}, "
        f"ale {bit_diff_frac(c0, c1) * 100:.1f}% bitów szyfrogramu się różni (efekt lawinowy). "
        "Entropia (statystyka rozkładu bajtów) nie widzi różnicy, choć szyfrogramy są zupełnie inne.")


# ======================================================================
# ZADANIE 2.1 - 2.4, 2.7
# ======================================================================
def make_image():
    img = np.full((256, 256), 235, dtype=np.uint8)
    yy, xx = np.mgrid[0:256, 0:256]
    img[(xx > 30) & (xx < 120) & (yy > 40) & (yy < 140)] = 30
    img[((xx - 175) ** 2 + (yy - 100) ** 2) < 55 ** 2] = 120
    img[(yy > 175) & (yy < 215) & (xx > 40) & (xx < 220)] = 70
    img[(abs(xx - yy) < 6) & (yy > 150)] = 200
    return img


def task2_modes(R, rng):
    R.h("Zadania 2.1–2.4, 2.7 – tryby pracy, tekst o strukturze okresowej")
    cls, bs = AES, 16
    key = make_key(cls, 16, rng)
    iv = rng.randbytes(bs)
    E = ecb_obj(cls, key)
    R.p(f"Algorytm: AES-128; klucz {key.hex()}; IV/nonce {iv.hex()}. Teksty jawne po 1600 B (zapis plików w folderze dane/).")
    pats = {"'A' (okres 1 B)": b"A", "'abcd' (okres 4 B)": b"abcd", "'0123456789abcdef' (okres 16 B)": b"0123456789abcdef",
            "'abcde' (okres 5 B, nie dzieli bloku)": b"abcde"}
    texts = {k: (v * (1600 // len(v) + 1))[:1600] for k, v in pats.items()}
    for i, (k, v) in enumerate(texts.items()):
        (OUT / "dane" / f"okresowy_{i + 1}.txt").write_bytes(v)
    rows, dump = [], []
    cts = {}
    for tn, t in texts.items():
        for m in MODES:
            ct = enc(m, E, bs, t, iv)
            cts[(tn, m)] = ct
            d, tot = block_stats(ct, bs)
            rows.append([tn, MODE_NOTE.get(m, m), f"{entropy(t):.3f}", f"{entropy(ct):.3f}", f"{d}/{tot}", ct[:24].hex()])
    R.table("2_3_entropia_tryby", ["Tekst jawny", "Tryb", "H(TJ)", "H(TT)", "Różne bloki 16 B / wszystkie", "Początek TT (hex)"], rows)
    fig, axes = plt.subplots(len(texts), len(MODES), figsize=(16, 2.2 * len(texts)))
    for i, tn in enumerate(texts):
        for j, m in enumerate(MODES):
            ct = cts[(tn, m)]
            hist256(axes[i][j], ct, f"{m} (H={entropy(ct):.2f})")
        axes[i][0].set_ylabel(tn[:14], fontsize=7)
    fig.tight_layout()
    fig.savefig(OUT / "2_3_histogramy_tryby.png", dpi=110)
    plt.close(fig)
    R.fig("2_3_histogramy_tryby.png", "Histogramy TT dla tekstów okresowych i różnych trybów (AES-128)")

    R.h("Zawartość kryptogramu (2.4, 2.7) – pierwsze 4 bloki dla TJ „abcd…”", 3)
    t = texts["'abcd' (okres 4 B)"]
    lines = []
    for m in MODES:
        ct = cts[("'abcd' (okres 4 B)", m)]
        lines.append(f"{m:5s}: " + " ".join(ct[i * 16:(i + 1) * 16].hex() for i in range(3)))
    R.code("\n".join(lines))
    R.p("Przydatność trybów do plików złożonych z powtarzających się bloków: ECB zachowuje powtórzenia bloków "
        "(identyczne bloki TJ → identyczne bloki TT), więc ujawnia strukturę danych. Tryby CBC, CFB, OFB i CTR ukrywają "
        "powtórzenia (przy unikalnym IV/nonce).")

    # obraz
    img = make_image()
    flat = img.tobytes()
    panels = [("oryginał", img)]
    for m in ("ECB", "CBC", "CTR"):
        ct = enc(m, E, bs, flat, iv, pkcs=False)
        panels.append((f"AES-128 {m}", np.frombuffer(ct, dtype=np.uint8).reshape(256, 256)))
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.8))
    for ax, (nm, a) in zip(axes, panels):
        ax.imshow(a, cmap="gray", vmin=0, vmax=255)
        ax.set_title(nm)
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(OUT / "2_4_obraz_ecb.png", dpi=120)
    plt.close(fig)
    R.fig("2_4_obraz_ecb.png", "Szyfrowanie obrazu 256×256 (1 B/piksel): ECB zachowuje kontury, CBC/CTR nie")
    rows = []
    for nm, a in panels:
        d = a.tobytes()
        b2 = block_stats(d, 16)
        rows.append([nm, f"{entropy(d):.3f}", f"{b2[0]}/{b2[1]}"])
    R.table("2_4_obraz", ["Dane", "H [bit/bajt]", "Różne bloki 16 B / wszystkie"], rows)


# ======================================================================
# ZADANIE 2.5, 2.8, 2.9 - propagacja bledow i utrata danych
# ======================================================================
def flip(data, pos, bit=0):
    b = bytearray(data)
    b[pos] ^= 1 << bit
    return bytes(b)


def task2_errors(R, rng):
    R.h("Zadania 2.5, 2.8, 2.9 – propagacja błędów i utrata części szyfrogramu")
    t_rows, extra = None, []
    for an, klen in (("AES", 16), ("DES", 8)):
        cls, bs = ALGS[an]
        key = make_key(cls, klen, rng)
        iv = rng.randbytes(bs)
        E = ecb_obj(cls, key)
        nb = 12
        P = unique_lorem(nb * bs, 77)
        assert len(P) == nb * bs
        R.p(f"**{an}** (blok {bs} B): klucz {key.hex()}, IV {iv.hex()}, TJ = {nb} bloków ({len(P)} B), bez dopełnienia.")
        R.code(show_text(P))
        B = lambda k: slice((k - 1) * bs, k * bs)  # blok o numerze k (1-based)
        junk = random.Random(5).randbytes(bs)
        mods = {
            "1 bit w bloku 4": lambda C: flip(C, 3 * bs + 5),
            "2 bity w sąsiednich bajtach (blok 4)": lambda C: flip(flip(C, 3 * bs + 4), 3 * bs + 5),
            "2 bity w odległych blokach (3 i 9)": lambda C: flip(flip(C, 2 * bs + 3), 8 * bs + 3),
            "wstawienie 1 bajtu (blok 5)": lambda C: C[:4 * bs + 7] + b"\x5a" + C[4 * bs + 7:],
            "usunięcie 1 bajtu (blok 5)": lambda C: C[:4 * bs + 7] + C[4 * bs + 8:],
            "wstawienie bloku (przed blokiem 6)": lambda C: C[:5 * bs] + junk + C[5 * bs:],
            "usunięcie bloku 6": lambda C: C[:5 * bs] + C[6 * bs:],
            "usunięcie pierwszego bloku": lambda C: C[bs:],
            "usunięcie 3 bloków (5–7)": lambda C: C[:4 * bs] + C[7 * bs:],
            "ucięcie ostatniego bloku": lambda C: C[:-bs],
        }
        rows, examples = [], []
        for m in MODES:
            C = enc(m, E, bs, P, iv, pkcs=False)
            assert dec(m, E, bs, C, iv, pkcs=False) == P
            for mn, f in mods.items():
                D, note = dec_lenient(m, E, bs, f(C), iv)
                rows.append([MODE_NOTE.get(m, m).split(" (")[0] if m != "CFB8" else "CFB-8", mn, bytes_diff(P, D),
                             f"{recovered_fraction(P, D) * 100:.0f}%", compress_ranges(damaged_blocks(P, D, bs)), note or "–"])
                if mn == "1 bit w bloku 4":
                    examples.append((m, D))
        R.table(f"2_5_propagacja_{an}", ["Tryb", "Modyfikacja szyfrogramu", "Bajty różne (pozycyjnie)",
                                         "Odzyskane (okno 8 B)", "Uszkodzone bloki (pozycyjnie)", "Uwagi"], rows)
        if an == "AES":
            R.p("Odszyfrowane TJ po zmianie **1 bitu** w czwartym bloku szyfrogramu (znaki niedrukowalne = „·”):")
            for m, D in examples:
                R.p(f"*{m}*")
                R.code(show_text(D))

        # zmiany w tekscie jawnym -> zmiany w szyfrogramie
        pmods = {
            "1 bit w bloku 4": lambda P_: flip(P_, 3 * bs + 5),
            "2 bity w odległych blokach (3 i 9)": lambda P_: flip(flip(P_, 2 * bs + 3), 8 * bs + 3),
            "wstawienie 1 bajtu (blok 5)": lambda P_: P_[:4 * bs + 7] + b"#" + P_[4 * bs + 7:],
            "usunięcie 1 bajtu (blok 5)": lambda P_: P_[:4 * bs + 7] + P_[4 * bs + 8:],
            "wstawienie bloku (przed blokiem 6)": lambda P_: P_[:5 * bs] + junk + P_[5 * bs:],
            "usunięcie bloku 6": lambda P_: P_[:5 * bs] + P_[6 * bs:],
        }
        rows = []
        for m in MODES:
            C0 = enc(m, E, bs, P, iv)
            set0 = set(blocks(C0, bs))
            for mn, f in pmods.items():
                C1 = enc(m, E, bs, f(P), iv)
                db = damaged_blocks(C0, C1, bs)
                same_any = sum(b in set0 for b in blocks(C1, bs) if len(b) == bs)
                rows.append([m if m != "CFB8" else "CFB-8", mn, bytes_diff(C0, C1), f"{bit_diff_frac(C0, C1) * 100:.1f}%",
                             compress_ranges(db), f"{same_any}/{len(C1) // bs}"])
        R.p(f"**{an}** – skutki zmiany TJ dla szyfrogramu (to samo IV i klucz):")
        R.table(f"2_5_zmiana_TJ_{an}", ["Tryb", "Modyfikacja TJ", "Bajty TT różne", "Różnica bitów TT",
                                        "Zmienione bloki TT (pozycyjnie)", "Bloki TT występujące też w oryginale"], rows)
    R.p("Odczyt: ECB – błąd lub zmiana dotyczy tylko jednego bloku; po wstawieniu/usunięciu całego bloku reszta jest nienaruszona "
        "(ale wstawienie/usunięcie pojedynczego bajtu psuje wszystko od tego miejsca). CBC – uszkodzony blok TT psuje cały odpowiadający "
        "blok TJ i zmienia 1 bit w następnym; utrata bloku psuje jeden następny blok. CFB (blok) – analogicznie, ale odwrotnie "
        "(1 bit w tym samym bloku i zniszczony następny). CFB-8 – błąd obejmuje 1 bajt + kolejnych bs bajtów, po czym szyfr się "
        "samosynchronizuje, także po wstawieniu/usunięciu pojedynczego bajtu. OFB i CTR – błąd bitu nie propaguje się (1 bit w TJ), "
        "ale wstawienie/usunięcie danych rozsynchronizowuje strumień klucza i niszczy całą resztę.")


# ======================================================================
# ZADANIE 2.11 - rownoleglosc
# ======================================================================
def chunk_dec_state(mode, C, j, k, bs, iv):
    """stan poczatkowy do deszyfrowania fragmentu j (liczonego w blokach od k) - tylko z szyfrogramu."""
    if j == 0:
        return iv
    if mode in ("CBC", "CFB"):
        return C[j * k * bs - bs:j * k * bs]
    if mode == "CFB8":
        return C[j * k * bs - bs:j * k * bs]
    if mode == "CTR":
        return ((int.from_bytes(iv, "big") + j * k) % (1 << (8 * bs))).to_bytes(bs, "big")
    return iv


def task2_parallel(R, rng):
    R.h("Zadanie 2.11 – równoległość szyfrowania i deszyfrowania")
    cls, bs = AES, 16
    key = make_key(cls, 16, rng)
    iv = rng.randbytes(bs)
    E = ecb_obj(cls, key)
    k, nchunks = 3, 4
    P = unique_lorem(k * nchunks * bs, 21)
    rows = []
    for m in MODES:
        C = enc(m, E, bs, P, iv, pkcs=False)
        # (A) szyfrowanie: niezalezne fragmenty z tym samym IV
        naive = b"".join(enc(m, E, bs, P[j * k * bs:(j + 1) * k * bs], iv, pkcs=False) for j in range(nchunks))
        # (B) szyfrowanie z licznikiem przesunietym (tylko CTR zna stan z gory)
        if m == "CTR":
            st = lambda j: ((int.from_bytes(iv, "big") + j * k) % (1 << (8 * bs))).to_bytes(bs, "big")
            ctr_ok = b"".join(enc(m, E, bs, P[j * k * bs:(j + 1) * k * bs], st(j), pkcs=False) for j in range(nchunks)) == C
            b_col = "TAK" if ctr_ok else "NIE"
        elif m == "ECB":
            b_col = "TAK (brak stanu)"
        else:
            b_col = "nie dotyczy – stan zależy od wyniku poprzedniego fragmentu"
        # (C) deszyfrowanie rownolegle (stan wylacznie z szyfrogramu)
        if m == "OFB":
            parts = b"".join(dec(m, E, bs, C[j * k * bs:(j + 1) * k * bs], iv, pkcs=False) for j in range(nchunks))
        else:
            parts = b"".join(dec(m, E, bs, C[j * k * bs:(j + 1) * k * bs], chunk_dec_state(m, C, j, k, bs, iv), pkcs=False)
                             for j in range(nchunks))
        rows.append([m if m != "CFB8" else "CFB-8", "TAK" if naive == C else "NIE", b_col, "TAK" if parts == P else "NIE"])
    R.p(f"TJ: {len(P)} B podzielone na {nchunks} fragmenty po {k} bloki (AES-128). Kolumny: (A) fragmenty szyfrowane niezależnie "
        "tym samym IV/nonce; (B) fragmenty z poprawnym stanem startowym wyznaczalnym z góry; (C) fragmenty deszyfrowane niezależnie "
        "przy stanie początkowym zaczerpniętym tylko z szyfrogramu (poprzedni blok TT albo licznik). Wynik 'TAK' oznacza zgodność "
        "z przetwarzaniem sekwencyjnym.")
    R.table("2_11_rownoleglosc", ["Tryb", "(A) szyfrowanie niezależne, ten sam IV", "(B) szyfrowanie z właściwym stanem",
                                  "(C) deszyfrowanie równoległe"], rows)
    R.p("Wniosek: szyfrowanie równoległe możliwe jest w ECB i CTR (w CTR z odpowiednio przesuniętym licznikiem); "
        "deszyfrowanie równoległe możliwe jest w ECB, CBC, CFB i CTR (wystarczy znać poprzedni blok szyfrogramu lub licznik), "
        "nie w OFB (strumień klucza trzeba wygenerować sekwencyjnie). Jedynie ECB i CTR pozwalają dzielić TJ/TT na niezależne części, "
        "które połączone dają ten sam wynik – ECB bez żadnych warunków, CTR pod warunkiem właściwej wartości licznika na początku fragmentu.")


# ======================================================================
# ZADANIE 2.6 - rozpoznawanie
# ======================================================================
GIVEN = {
    "a": ["685c281585d8c0eeb59022def8488a78"] * 7,
    "b": ["43d9f1d44ebea3e411ad70dd41b2c24e", "af20e9491c13f9d419862d7f1bceca14"] * 5,
    "c": ["6a239123a19647032e3e637ab0b02d56", "26b593edf8445c07e9e79e408ec89e56", "16d9e89bef28c92d61ab6d82d39921ac",
          "8109e9d03dafd2fd6416a0ba97513ede", "0615a2688a785319d75d95a4a9aed55e", "e6c221cfa51d7e89f93a5dfbc4a2bc22",
          "368ecba0bd42c8f56c2710723b883e5"],
}


def parse_hex_lines(lines):
    notes, bs_ = [], bytearray()
    for i, ln in enumerate(lines, 1):
        ln = re.sub(r"[^0-9a-fA-F]", "", ln)
        if not ln:
            continue
        if len(ln) % 2:
            notes.append(f"linia {i} ma nieparzystą liczbę cyfr hex ({len(ln)}) – prawdopodobnie ucięte wiodące zero; dopisano '0' na początku")
            ln = "0" + ln
        bs_ += bytes.fromhex(ln)
    return bytes(bs_), notes


def min_period(bl):
    n = len(bl)
    for p in range(1, n):
        if all(bl[i] == bl[i + p] for i in range(n - p)):
            return p
    return n


def analyze_cipher(name, lines):
    data, notes = parse_hex_lines(lines)
    rows = []
    for B in (8, 16, 32):
        bl = blocks(data, B)
        full = [b for b in bl if len(b) == B]
        rows.append([name, B, len(data), f"{len(full)}" + ("" if len(data) % B == 0 else f" (+ niepełny: {len(data) % B} B)"),
                     len(set(full)), min_period(full) if full else "–"])
    return data, notes, rows


def task2_identify(R):
    R.h("Zadanie 2.6 – rozpoznanie trybu pracy i długości bloku")
    allrows = []
    for nm, lines in GIVEN.items():
        data, notes, rows = analyze_cipher(nm, lines)
        allrows += rows
        for n_ in notes:
            R.p(f"Uwaga (kryptogram {nm}): {n_}.")
    R.table("2_6_analiza", ["Kryptogram", "Zakładany blok [B]", "Długość [B]", "Liczba bloków", "Różne bloki", "Minimalny okres [bloków]"], allrows)
    R.p("Interpretacja (kryptogram a): przy bloku 16 B wszystkie 7 bloków jest identycznych → w trybie z łańcuchowaniem (CBC/CFB/OFB/CTR) "
        "prawdopodobieństwo takiego zdarzenia jest pomijalne; to sygnatura ECB dla TJ będącego powtórzeniem jednego bloku. "
        "(b): bloki 16 B naprzemiennie X, Y, X, Y… (okres 2 bloki = 32 B) → ECB i TJ z okresem 32 B. "
        "(c): żadne dwa bloki nie są takie same (dla B = 8, 16 i 32) → nie jest to ECB zastosowany do tekstu okresowego; "
        "pozostaje CBC, CFB albo OFB (samego szyfrogramu nie da się rozróżnić bez dodatkowej wiedzy: znanego TJ, IV, długości). "
        "Wskazówka pomocnicza: ECB i CBC (z PKCS#7) dają długość będącą wielokrotnością bloku, a CFB/OFB mogą mieć dowolną długość.")
    R.p("Długość bloku: wszystkie trzy kryptogramy zapisano w liniach po 16 B, a długości są (po uzupełnieniu zerem w c) wielokrotnością 16 B, "
        "więc najprostsza hipoteza to blok 128-bitowy (AES). Blok 64-bitowy (DES, 3DES) nie jest wykluczony, bo 16 B = 2 bloki; "
        "w (a) oznaczałoby to jednak TJ złożony z dwóch różnych bloków 8 B powtarzanych cyklicznie (mniej prawdopodobne niż jeden blok 16 B).")


def identify_file(path):
    lines = Path(path).read_text().splitlines()
    data, notes, rows = analyze_cipher("plik", lines)
    for n_ in notes:
        print("Uwaga:", n_)
    print(f"{'blok [B]':>9} {'dł.[B]':>7} {'bloków':>8} {'różnych':>8} {'okres':>6}")
    for r in rows:
        print(f"{r[1]:>9} {r[2]:>7} {str(r[3]):>8} {r[4]:>8} {str(r[5]):>6}")
    print("Wskazówka: powtarzające się bloki ⇒ ECB; brak powtórzeń ⇒ CBC/CFB/OFB/CTR (lub ECB z niepowtarzalnym TJ).")


# ======================================================================
def main():
    global OUT
    ap = argparse.ArgumentParser(description="Lab 3: blokowe algorytmy szyfrowania")
    ap.add_argument("--out", default="wyniki_lab3")
    ap.add_argument("--length", type=int, default=1200, help="dlugosc tekstow (>=1000)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--text-file", help="wlasny plik tekstowy uzyty jako tekst zroznicowany")
    ap.add_argument("--identify", help="plik z szyfrogramem hex (po jednym bloku w linii) do analizy")
    a = ap.parse_args()
    if a.identify:
        identify_file(a.identify)
        return
    OUT = Path(a.out)
    (OUT / "dane").mkdir(parents=True, exist_ok=True)
    rng = random.Random(a.seed)
    selftest()

    n = max(a.length, 1000)
    if a.text_file:
        high = Path(a.text_file).read_bytes()[:n]
        if len(high) < 1000:
            raise SystemExit("Plik z tekstem ma mniej niż 1000 B")
    else:
        high = lorem_text(n, random.Random(a.seed + 1))
    texts = {
        "jednorodny": b"h" * n,
        "średnio zróżnicowany": (b"agree all use city with model " * (n // 29 + 1))[:n],
        "zróżnicowany": high,
    }
    for k, v in texts.items():
        fn = {"jednorodny": "tekst_jednorodny", "średnio zróżnicowany": "tekst_sredni", "zróżnicowany": "tekst_zroznicowany"}[k]
        (OUT / "dane" / f"{fn}.txt").write_bytes(v)

    R = Report()
    R.lines += ["# Wyniki eksperymentów – Laboratorium nr 3 (algorytmy blokowe)", "",
                f"Ziarno generatora: {a.seed}. Długość TJ: {n} B. Biblioteka: PyCryptodome; tryby zaimplementowane ręcznie "
                "(zgodność z biblioteką sprawdzona testem).", ""]
    task1_entropy(R, texts, rng, ["AES-128", "AES-256", "DES-64", "3DES-192", "Blowfish-128", "CAST5-128"])
    task2_modes(R, rng)
    task2_errors(R, rng)
    task2_identify(R)
    task2_parallel(R, rng)
    R.save()
    print(f"\nGotowe. Wyniki w folderze: {OUT.resolve()}  (raport_wyniki_lab3.md, *.png, *.csv, dane/)")


if __name__ == "__main__":
    main()
