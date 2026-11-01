# LAB4 — asymetryczne algorytmy szyfrowania: RSA BEZ OAEP

Cały projekt przerobiono na **podręcznikowe, deterministyczne RSA bez OAEP**. Kod, wykresy, eksperyment 1.6, raport Markdown/HTML, benchmark i testy działają w tym samym wariancie.

> **Wyłącznie do nauki.** Surowe RSA (nawet z dużym modułem) nie jest bezpiecznym sposobem szyfrowania wiadomości. Nie używaj tego programu do zabezpieczania realnych danych.

## Instalacja (Python 3.10+)

Otwórz terminal w katalogu z tym plikiem i `pyproject.toml`:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
python -m pip install -e ".[dev]"
```

## Uruchomienie

```bash
lab4 --output raport
# albo python -m lab4 --output raport
```

Domyślnie generator tworzy **szybki podgląd** i **tylko szacuje** czasy RSA/AES dla plików 1/2/5 MiB na podstawie próbki 32 KiB. **Nie przedstawiaj tych liczb jako realnych pomiarów.**

Rzeczywiste pomiary wymagane w zadaniu 1.4:

```bash
lab4 --full-benchmark --benchmark-repeats 2 --output raport
```

**Uwaga o wydajności:** RSA bez OAEP wykonuje potęgowanie modularne z CRT w Pythonie; pełny benchmark może być dużo wolniejszy niż wcześniejszy wariant z backendem OpenSSL. Czas odzwierciedla też różnicę implementacji między Pythonem i natywnym AES.

## Wyniki

```text
raport/
├── raport.md            # Sprawozdanie do edycji
├── sprawozdanie.html    # Jeden plik z osadzonymi histogramami — ePortal
├── wyniki.json          # Dane eksperymentów
└── figury/              # 8 plików PNG
```

`sprawozdanie.html` działa bez Internetu i bez osobnego katalogu z wykresami.

## Jak działa RSA w tym projekcie?

- RSA-512/1024/2048 ma blok szyfrogramu odpowiednio **64/128/256 B**.
- Aby nie gubić długości i początkowych zer, kod przed fragmentem TJ umieszcza **znacznik bajtowy `01`**. Pozwala to kodować maksymalnie **62/126/254 B** w jednym bloku, bez żadnej losowości.
- Szyfrowanie bloku: `c = m^e mod n`. Deszyfrowanie bloku: `m = c^d mod n` (przyspieszone chińskim twierdzeniem o resztach).
- Identyczne fragmenty TJ zawsze produkują identyczne bloki TT przy tym samym kluczu.
- **Brak wykrywania uszkodzeń:** program badawczy oznacza blok „zniekształcony” dopiero po porównaniu z oryginalnym TJ. Surowy RSA nie wie, czy dane są poprawne.
- Usunięcie całego bloku TT (64/128/256 B) powoduje w eksperymencie 1.6 utratę **62/126/254 B TJ** — nie myl tych liczb.
- SHA-1 i SHA-256 **nie są w tym wariancie używane do RSA**; SHA i OAEP nie biorą udziału w szyfrowaniu.

## Struktura

```text
src/lab4/
├── core/         rsa.py, data.py, stats.py, symmetric.py
├── experiments/  entropy_lab.py, benchmark_lab.py, damage_lab.py
├── report/       markdown.py, plots.py, html.py
├── config.py
└── cli.py
```

## Testy

```bash
python -m pytest -q
```

Dane i raport muszą pochodzić z nowego przebiegu generatora. Nie łącz starszych wykresów OAEP z wynikami surowego RSA.
