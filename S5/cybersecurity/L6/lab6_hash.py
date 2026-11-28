#!/usr/bin/env python3
"""LAB6 — eksperymenty z częściowymi kolizjami hashy, bez CrypTool.

Ważne: szukamy zgodności PIERWSZYCH k bitów skrótów, a nie pełnych
kolizji MD5 / SHA-1 / SHA-256. Jeden dokument: dopasowanie do stałego
celu; dwa dokumenty: zderzenie dwóch rodzin wariantów (urodzinowe).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import platform
import statistics
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def prefix_bits(digest: bytes, bits: int) -> int:
    nbytes = (bits + 7) // 8
    return int.from_bytes(digest[:nbytes], "big") >> (8 * nbytes - bits)


def hexdigest_prefix(digest: bytes, bits: int) -> str:
    return f"{prefix_bits(digest,bits):0{(bits+3)//4}x}" + f" (pierwsze {bits} bitów)"


def variant(base: bytes, num: int) -> bytes:
    # Sufiks jest przejrzysty i zachowuje oryginalną treść dokumentu.
    return base + f"\n<!-- LAB6 wariant numer {num} -->\n".encode("utf-8")


def single_target(alg: str, bits: int, doc_a: bytes, doc_b: bytes,
                  series: int, limit: int):
    """Zmienia się wyłącznie A; B pozostaje celem (partial preimage)."""
    a_base = doc_a + f"\n<!-- seria={alg}-{bits}-{series}; A -->".encode()
    b = doc_b + f"\n<!-- seria={alg}-{bits}-{series}; B -->".encode()
    target = prefix_bits(hashlib.new(alg, b).digest(), bits)
    t0 = time.perf_counter()
    for i in range(limit):
        a = variant(a_base, i)
        d = hashlib.new(alg, a).digest()
        if prefix_bits(d, bits) == target:
            elapsed = time.perf_counter() - t0
            return {"ok": True, "count": i + 1, "sec": elapsed, "a": a, "b": b,
                    "hash_a": hashlib.new(alg, a).hexdigest(),
                    "hash_b": hashlib.new(alg, b).hexdigest(), "prefix": target}
    return {"ok": False, "count": limit, "sec": time.perf_counter() - t0}


def two_documents(alg: str, bits: int, doc_a: bytes, doc_b: bytes,
                  series: int, limit: int):
    """Zmieniamy A i B, szukając wspólnego k-bitowego prefiksu.

    Liczymy każdą próbę hash niezależnie (2 na obrót), pamiętamy
    prefiksy w słownikach po obu stronach. Dopasowujemy TYLKO między A i B.
    """
    a_base = doc_a + f"\n<!-- seria={alg}-{bits}-{series}; A -->".encode()
    b_base = doc_b + f"\n<!-- seria={alg}-{bits}-{series}; B -->".encode()
    a_seen = {}
    b_seen = {}
    t0 = time.perf_counter()
    attempts = 0
    index = 0
    while attempts < limit:
        a = variant(a_base, index)
        da = hashlib.new(alg, a).digest()
        pa = prefix_bits(da, bits)
        attempts += 1
        if pa in b_seen:
            b = variant(b_base, b_seen[pa])
            return {"ok": True, "count": attempts,
                    "sec": time.perf_counter() - t0, "a": a, "b": b,
                    "hash_a": hashlib.new(alg, a).hexdigest(),
                    "hash_b": hashlib.new(alg, b).hexdigest(), "prefix": pa}
        a_seen.setdefault(pa, index)
        if attempts >= limit:
            break
        b = variant(b_base, index)
        db = hashlib.new(alg, b).digest()
        pb = prefix_bits(db, bits)
        attempts += 1
        if pb in a_seen:
            a = variant(a_base, a_seen[pb])
            return {"ok": True, "count": attempts,
                    "sec": time.perf_counter() - t0, "a": a, "b": b,
                    "hash_a": hashlib.new(alg, a).hexdigest(),
                    "hash_b": hashlib.new(alg, b).hexdigest(), "prefix": pb}
        b_seen.setdefault(pb, index)
        index += 1
    return {"ok": False, "count": attempts, "sec": time.perf_counter() - t0}


def fmt_float(x: float, digits=5) -> str:
    return f"{x:.{digits}f}"


def markdown_table(headings, rows) -> str:
    lines = ["| " + " | ".join(headings) + " |",
             "| " + " | ".join(["---"] * len(headings)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines)


def safe_rate(t):
    return t["count"] / t["sec"] if t["sec"] > 0 else 0


def report(out: Path, args, rows, examples, source_a, source_b):
    summaries = {}
    for alg in args.algorytmy:
        for bits in args.bity:
            sel = [r for r in rows if r["algorytm"] == alg and r["bity"] == bits]
            sm = {}
            for mode in ("jeden", "dwa"):
                valid = [r for r in sel if r["metoda"] == mode and r["znaleziono"] == "TAK"]
                sm[mode] = {
                    "n": len(valid),
                    "sec": statistics.median(r["czas_s"] for r in valid) if valid else None,
                    "count": statistics.median(r["liczba_prob"] for r in valid) if valid else None,
                }
            summaries[(alg, bits)] = sm
    comparison = []
    for (alg, bits), sm in summaries.items():
        a, b = sm["jeden"], sm["dwa"]
        ratio = (a["count"] / b["count"]) if a["count"] is not None and b["count"] else None
        comparison.append([alg.upper(), bits, "—" if a["count"] is None else f"{a['count']:,.0f}",
                           "—" if a["sec"] is None else fmt_float(a["sec"], 6),
                           "—" if b["count"] is None else f"{b['count']:,.0f}",
                           "—" if b["sec"] is None else fmt_float(b["sec"], 6),
                           "—" if ratio is None else f"{ratio:.1f}×"])
    example_bits = 16 if 16 in args.bity else args.bity[0]
    example_alg = "sha256" if "sha256" in args.algorytmy else args.algorytmy[0]
    ex1 = examples.get((example_alg, example_bits, "jeden"))
    ex2 = examples.get((example_alg, example_bits, "dwa"))
    text = f"""# Cyberbezpieczeństwo — laboratorium nr 6

**Temat:** Jednokierunkowe funkcje skrótu i wymiana klucza Diffiego–Hellmana  
**Autor:** [imię, nazwisko, numer indeksu]  
**Data:** [data wykonywania ćwiczenia]

## Metodologia i ważne ograniczenie

Część 1.1–1.5 zrealizowano **w Pythonie zamiast w interfejsie CrypTool** za pomocą biblioteki standardowej `hashlib`. Zbadano zgodność **pierwszych k bitów** skrótów; nie są to pełne kolizje kryptograficzne MD5, SHA-1 ani SHA-256. Przeprowadzono {args.powtorzenia} powtórzeń dla każdej kombinacji algorytmu i długości zgodnego prefiksu. Każda próba wykorzystywała osobną serię modyfikacji dokumentów, a czas mierzono funkcją `time.perf_counter()`. Mierzony czas obejmuje także wykonanie kodu Pythona oraz obsługę struktury danych, a nie samo obliczenie skrótu.

Dokument A: `{source_a.name}`, {len(source_a.read_bytes())} B.  
Dokument B: `{source_b.name}`, {len(source_b.read_bytes())} B.  
Badane algorytmy: {', '.join(a.upper() for a in args.algorytmy)}.  
Wartości k: {', '.join(map(str, args.bity))} bitów.  
Środowisko pomiaru: Python {platform.python_version()}, {platform.system()} {platform.machine()}.

W wariancie **jednego dokumentu** modyfikowano wyłącznie dokument A, aż k-bitowy prefiks jego skrótu był równy prefiksowi stałego dokumentu B (częściowe dopasowanie do celu, nie pełna kolizja). W wariancie **dwóch dokumentów** tworzono warianty obu dokumentów i wyszukiwano k-bitowy prefiks występujący w obu zbiorach (mechanizm ataku urodzinowego). Modyfikacja polegała na dopisaniu odrębnego znacznika testowego. Liczbą prób jest liczba obliczonych hashy.

## 1.1. Próba ataku na funkcję skrótu

Utworzono dwa różne dokumenty. Program tworzył ich zmodyfikowane wersje i sprawdzał, czy pierwsze k bitów skrótów są identyczne. Ponieważ k jest mniejsze niż pełna długość hashy, wynik oznacza **kolizję skróconą do k bitów**, a nie kolizję pełnych wartości funkcji.

"""
    if ex1:
        text += f"Przykład jednego modyfikowanego dokumentu dla {example_alg.upper()} i k={example_bits}: liczba prób = **{ex1['count']}**, czas = **{ex1['sec']:.6f} s**. Wspólny prefiks: `{ex1['prefix']:0{(example_bits+3)//4}x}`. Pełny skrót A: `{ex1['hash_a']}`; pełny skrót B: `{ex1['hash_b']}`. Przykładowe pliki zapisano w `dowody/`.\n\n"
    if ex2:
        text += f"Przykład modyfikowania obu dokumentów dla {example_alg.upper()} i k={example_bits}: liczba prób = **{ex2['count']}**, czas = **{ex2['sec']:.6f} s**. Wspólny prefiks: `{ex2['prefix']:0{(example_bits+3)//4}x}`. Pełne skróty A i B pozostają różne.\n\n"
    text += f"""## 1.2. Wpływ parametrów eksperymentu

Zmieniano funkcję skrótu i liczbę bitów k, które musiały być jednakowe. Poniższe wartości są medianami z udanych powtórzeń. Puste pola oznaczają brak znalezienia dopasowania w ustalonym limicie prób (nie należy interpretować ich jako dowodu bezpieczeństwa).

{markdown_table(['Algorytm', 'k [bit]', 'Jeden dok.: próby', 'Jeden dok.: czas [s]', 'Dwa dok.: próby', 'Dwa dok.: czas [s]', 'Stosunek liczby prób'], comparison)}

## 1.3. Jak rośnie czas ataku wraz z k?

Przy dopasowaniu do stałego celu oczekiwana liczba prób jest rzędu **2^k**. Każdy dodatkowy bit podwaja przestrzeń, a dodatkowe 4 bity zwiększają oczekiwany koszt około 16 razy. W wariancie dwóch modyfikowanych dokumentów liczba obliczeń potrzebnych do znalezienia zgodności skróconego prefiksu jest rzędu **2^(k/2)** (paradoks urodzinowy). Konkretne czasy zależą od losowości dopasowań, algorytmu i kosztów implementacji.

![Liczba prób — jeden dokument](figury/01_jeden_dokument_proby.png)

![Liczba prób — dwa dokumenty](figury/02_dwa_dokumenty_proby.png)

## 1.4. Czy wybór funkcji skrótu ma wpływ na czas?

Dla ustalonego k przestrzeń k-bitowych prefiksów ma identyczną liczbę możliwości w MD5, SHA-1 i SHA-256 (przy założeniu prawidłowo zachowujących się prefiksów). Rzeczywisty czas zależy jednak od wydajności konkretnego algorytmu, implementacji `hashlib`, sprzętu i narzutu Pythona. Wyniki krótkich pomiarów nie dowodzą, że dany algorytm ma mniejszą odporność kryptograficzną; obliczono jedynie **częściowe zderzenia prefiksów**.

![Porównanie czasów dla algorytmów](figury/03_algorytmy_czasy.png)

## 1.5. Dlaczego modyfikacja dwóch dokumentów jest skuteczniejsza?

W przypadku modyfikacji jednego dokumentu poszukuje się zgodności z ustalonym prefiksem drugiego dokumentu. Szansa dopasowania pojedynczego k-bitowego skrótu wynosi około 1/2^k. Jeśli można modyfikować oba dokumenty, powstają dwa zbiory skrótów i można porównywać każdy element pierwszego z każdym elementem drugiego. Dlatego dzięki efektowi urodzinowemu oczekiwana liczba prób rośnie znacznie wolniej. Ceną jest zużycie pamięci na zapamiętanie prefiksów.

## 1.6. Czy możemy ufać funkcjom skrótu?

Tak, pod warunkiem doboru współczesnej, poprawnie zaimplementowanej funkcji do właściwego zastosowania. Pokazanie zgodności 8–20 bitów prefiksu nie świadczy o znalezieniu kolizji pełnego SHA-256 (256 bitów). Należy oddzielić **integralność** od **uwierzytelnienia nadawcy**: sam hash bez tajnego klucza nie potwierdza, kto stworzył wiadomość; do tego używa się np. HMAC albo podpisu cyfrowego.

## 1.7. Jakie problemy zidentyfikowano dla MD5 i SHA?

Dla **MD5** znane są praktyczne ataki pozwalające tworzyć pełne kolizje, więc nie należy używać go do zastosowań wymagających odporności na kolizje (np. podpisy dokumentów). **SHA-1** również ma wykazane praktyczne kolizje i jest przestarzały dla nowych zastosowań tego rodzaju. Nie należy utożsamiać SHA-1 z rodziną **SHA-2**, do której należy SHA-256 — nie ma znanej praktycznej metody generowania pełnych kolizji SHA-256. W eksperymencie porównywano zgodność krótkich prefiksów, nie wykorzystywano historycznych ataków na pełny MD5 ani SHA-1.

---

## 2. Wymiana klucza kryptograficznego — Diffie–Hellman

**Przebieg praktycznego ćwiczenia na Kali i Ubuntu Server:** patrz `INSTRUKCJA_VM.md`. Poniższe pola wymagają uzupełnienia po własnym uruchomieniu OpenSSL na **dwóch maszynach wirtualnych**. Nie przedstawiamy ich jako wykonanych automatycznie w Pythonie.

**Uzgodniona grupa/parametry:** ffdhe2048 (moduł grupy 2048-bitowej).  
**Klucz publiczny Ubuntu:** plik `ubuntu_public.pem` (początek: [uzupełnij]).  
**Klucz publiczny Kali:** plik `kali_public.pem` (początek: [uzupełnij]).  
**Wynik porównania sekretów:** [TAK/NIE, dowód z terminala].  
**Uzgodniony tajny klucz (hex, wyłącznie klucz testowy):** [wklej wynik `xxd -p -c 256 ubuntu_secret.bin` lub jego pełny odpowiednik z Kali].

### 2.1. RSA a DH — który sposób wymiany jest bezpieczniejszy?

Nie ma jednej odpowiedzi niezależnej od sposobu użycia. W klasycznym RSA można przekazać losowy klucz sesyjny zaszyfrowany kluczem publicznym odbiorcy. W DH strony wspólnie wyznaczają sekret bez przesyłania go bezpośrednio. Efemeryczny, poprawnie **uwierzytelniony** DH może zapewniać poufność przekazanych wcześniej sesji (forward secrecy), czego sam statyczny transport klucza RSA nie zapewnia. Oba mechanizmy wymagają poprawnej implementacji i odpowiedniej ochrony przed podszyciem się.

### 2.2. Jakie jest ryzyko przy DH?

Podstawowym zagrożeniem dla nieuwierzytelnionego DH jest atak **man-in-the-middle**: napastnik podmienia przekazywane klucze publiczne i osobno uzgadnia sekrety z każdą ze stron. Dlatego samo DH nie potwierdza tożsamości rozmówcy. Potrzebne jest uwierzytelnienie, np. podpisy cyfrowe i certyfikaty. Istotne są również walidacja parametrów i kluczy publicznych, jakość losowości oraz ochrona kluczy prywatnych.

### 2.3. Inne metody uzgadniania wspólnego klucza

Można wykorzystać ECDH/X25519, protokoły uzgadniania uwierzytelnione (np. odpowiednie protokoły PAKE dla wspólnego hasła) lub mechanizmy enkapsulacji klucza KEM, w tym rozwiązania postkwantowe. Wspólny sekret można także bezpiecznie przekazać z użyciem klucza publicznego odbiorcy, ale nie jest to to samo co uzgadnianie DH.

### 2.4. Co nie jest przesyłane w DH?

**Prywatne wykładniki (klucze prywatne) obu stron i sam uzgodniony sekret** nie są wysyłane w zwykłej wymianie DH. Wymienia się parametry publiczne i klucze publiczne. Każda strona oblicza sekret lokalnie z użyciem własnego klucza prywatnego oraz publicznego klucza drugiej strony.

### 2.5. Czy klucze z obu maszyn są identyczne?

Po wywołaniu `openssl pkeyutl -derive` porównaj pliki binarne lub ich odciski. Do sprawozdania dołącz polecenie weryfikacyjne i wynik. Instrukcja wymaga również pokazania zawartości **testowego** sekretu. Nie publikuj sekretów prawdziwych systemów.

---

## Wnioski końcowe

W części z funkcjami skrótu zaobserwowano wzrost kosztu znalezienia częściowej zgodności przy zwiększaniu liczby wymaganych bitów. Modyfikacja dwóch dokumentów pozwala wykorzystać efekt urodzinowy, co zmniejsza oczekiwaną liczbę prób względem dopasowania do stałego celu. Wyniki nie oznaczają złamania pełnych SHA-256/MD5/SHA-1. W części DH strony powinny otrzymać identyczny sekret bez przesyłania kluczy prywatnych; samo DH wymaga dodatkowego uwierzytelnienia, aby chronić przed podmianą kluczy publicznych.
"""
    (out / "raport.md").write_text(text, encoding="utf-8")


def graphs(out: Path, args, rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("UWAGA: brak matplotlib. Pomiary i raport zapisano, wykresy pominięto.")
        return
    figdir = out / "figury"
    figdir.mkdir(parents=True, exist_ok=True)
    # Skala liniowa: pokazuje wykładniczy wzrost, zgodnie z preferencją użytkownika.
    for mode, filename, title in [
        ("jeden", "01_jeden_dokument_proby.png", "Jedno modyfikowane wejście — liczba prób"),
        ("dwa", "02_dwa_dokumenty_proby.png", "Dwa modyfikowane wejścia — liczba prób"),
    ]:
        fig, ax = plt.subplots(figsize=(9.2, 5.3))
        for alg in args.algorytmy:
            data = []
            for bits in args.bity:
                sel = [r["liczba_prob"] for r in rows if r["algorytm"] == alg and r["bity"] == bits and r["metoda"] == mode and r["znaleziono"] == "TAK"]
                if sel:
                    data.append((bits, statistics.median(sel)))
            if data:
                ax.plot([d[0] for d in data], [d[1] for d in data], marker="o", linewidth=2, label=alg.upper())
        ax.set_title(title)
        ax.set_xlabel("Liczba wymaganych zgodnych bitów k")
        ax.set_ylabel("Mediana liczby obliczonych skrótów")
        ax.set_ylim(bottom=0)
        ax.set_xticks(args.bity)
        ax.grid(alpha=.25)
        ax.legend()
        fig.tight_layout()
        fig.savefig(figdir / filename, dpi=180)
        plt.close(fig)
    fig, ax = plt.subplots(figsize=(9.2, 5.3))
    for alg in args.algorytmy:
        data = []
        for bits in args.bity:
            sel = [r["czas_s"] for r in rows if r["algorytm"] == alg and r["bity"] == bits and r["metoda"] == "jeden" and r["znaleziono"] == "TAK"]
            if sel:
                data.append((bits, statistics.median(sel)))
        if data:
            ax.plot([d[0] for d in data], [d[1] for d in data], marker="o", linewidth=2, label=alg.upper())
    ax.set_title("Porównanie funkcji hash — dopasowanie do stałego celu")
    ax.set_xlabel("Wspólny prefiks k [bit]")
    ax.set_ylabel("Mediana czasu [s]")
    ax.set_ylim(bottom=0)
    ax.set_xticks(args.bity)
    ax.grid(alpha=.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figdir / "03_algorytmy_czasy.png", dpi=180)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dokument-a", type=Path, default=BASE_DIR / "dokumenty" / "A.txt")
    ap.add_argument("--dokument-b", type=Path, default=BASE_DIR / "dokumenty" / "B.txt")
    ap.add_argument("--algorytmy", nargs="+", default=["md5", "sha1", "sha256"])
    ap.add_argument("--bity", type=int, nargs="+", default=[8, 12, 16, 20])
    ap.add_argument("--powtorzenia", type=int, default=30)
    ap.add_argument("--max-prob", type=int, default=8_000_000, help="Limit obliczeń hash na pojedynczy pomiar")
    ap.add_argument("--output", type=Path, default=BASE_DIR / "raport")
    args = ap.parse_args()
    if not args.dokument_a.exists() or not args.dokument_b.exists():
        ap.error("Brak plików dokumentów A i B")
    if args.powtorzenia <= 0 or not args.bity or min(args.bity) < 1 or args.max_prob < 1:
        ap.error("Niepoprawne parametry powtórzeń, bitów lub limitu prób")
    for alg in args.algorytmy:
        try:
            size = hashlib.new(alg).digest_size * 8
        except ValueError:
            ap.error(f"Nieobsługiwany algorytm: {alg}")
        if max(args.bity) > size:
            ap.error(f"k nie może przekraczać {size} bitów dla {alg}")
    a, b = args.dokument_a.read_bytes(), args.dokument_b.read_bytes()
    if a == b:
        ap.error("Dokument A i dokument B muszą być różne")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    examples_dir = out / "dowody"
    examples_dir.mkdir(exist_ok=True)
    rows, examples = [], {}
    for alg in args.algorytmy:
        for k in args.bity:
            for repetition in range(1, args.powtorzenia + 1):
                for method, fn in [("jeden", single_target), ("dwa", two_documents)]:
                    limit = min(args.max_prob, max(1000, int(8 * 2**k)) if method == "jeden" else max(1000, int(14 * 2**(k/2))))
                    result = fn(alg, k, a, b, repetition, limit)
                    row = {"algorytm": alg, "bity": k, "powtorzenie": repetition,
                           "metoda": method, "znaleziono": "TAK" if result["ok"] else "NIE",
                           "liczba_prob": result["count"], "czas_s": result["sec"],
                           "limit_prob": limit}
                    rows.append(row)
                    print(f"{alg:7} k={k:2d} seria={repetition} {method:5} ",
                          f"proby={result['count']:>8} czas={result['sec']:.5f}s ",
                          "OK" if result["ok"] else "LIMIT", flush=True)
                    if result["ok"] and (alg, k, method) not in examples:
                        examples[(alg, k, method)] = result
                        if k == (16 if 16 in args.bity else args.bity[0]):
                            (examples_dir / f"{alg}_k{k}_{method}_A.txt").write_bytes(result["a"])
                            (examples_dir / f"{alg}_k{k}_{method}_B.txt").write_bytes(result["b"])
                            assert result["a"] != result["b"]
                            da = hashlib.new(alg, result["a"]).digest()
                            db = hashlib.new(alg, result["b"]).digest()
                            assert prefix_bits(da, k) == prefix_bits(db, k)
    with (out / "wyniki_surowe.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    report(out, args, rows, examples, args.dokument_a, args.dokument_b)
    graphs(out, args, rows)
    print(f"\nGOTOWE: {out / 'raport.md'}\nDane: {out / 'wyniki_surowe.csv'}")

if __name__ == "__main__":
    main()
