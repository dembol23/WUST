# LAB6 — kompletne laboratorium z nowymi tekstami A i B

## Co zawiera zestaw?

- **`sprawozdanie.pdf`** — pełny, gotowy raport z zadaniami 1.1–1.7 (nowe wyniki dla obu tekstów) oraz 2.1–2.5 (wcześniejszy, rzeczywisty eksperyment DH).
- **`sprawozdanie.md`** — edytowalne sprawozdanie, ze ścieżkami względnymi do figur i screenów.
- **`sprawozdanie.html`** — wersja do przeglądarki.
- **`dokumenty/A.txt`**, **`dokumenty/B.txt`** — oryginalne, dokładnie przekazane teksty, nieprzefiltrowane i bez końcowej nowej linii.
- **`lab6_hash.py`** — właściwe pomiary hashy w Pythonie.
- **`generuj_sprawozdanie.py`** — buduje pełny Markdown z bieżących pomiarów, *razem z częścią DH*.
- **`uruchom_calosc.py`** — uruchamia pomiary i generator sprawozdania jedną komendą.
- **`wyniki/wyniki_surowe.csv`** — 720 pojedynczych pomiarów, z liczbą prób i czasem.
- **`wyniki/figury/`** — trzy wykresy wykonane z nowych pomiarów (w sprawozdaniu wykorzystano dwa, aby nie powtarzać tych samych danych).
- **`wyniki/dowody/`** — autentyczne pary wariantów plików dające zgodny prefiks hasha.
- **`zrzuty/`** — 7 screenów z poprzedniej, rzeczywistej wymiany DH Kali ↔ Ubuntu.
- **`materialy_DH/czesc_DH.md`** — zachowana część 2 raportu używana przy ponownym składaniu.
- **`INSTRUKCJA_VM.md`** — pełna procedura wykonywania doświadczenia na maszynach wirtualnych.
- **`OBRONA_wskazowki.md`** — odpowiedzi do obrony.

## Jak uruchomić ponownie na macOS?

Wejdź do katalogu rozpakowanej paczki i wykonaj:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python uruchom_calosc.py
```

Program **ponownie zmierzy czasy na Twoim Macu**, wygeneruje nowe `wyniki/wyniki_surowe.csv`, wykresy i pełny `sprawozdanie.md` z częścią DH. Wyniki mogą się różnić od przykładowych, bo zależą od czasu trafienia w prefiks i szybkości sprzętu. Wymiana DH nie jest ponawiana.

Aby ręcznie przeliczyć pełny Markdown z istniejącego CSV, bez powtarzania pomiarów:

```bash
python generuj_sprawozdanie.py
```

Aby utworzyć również HTML i PDF z nowo zmierzonych danych, opcjonalnie zainstaluj programy `pandoc` i `weasyprint`, a następnie uruchom:

```bash
python uruchom_calosc.py --pdf
```

Na macOS `pandoc` można uzyskać z Homebrew (`brew install pandoc`), a `weasyprint` przez `python -m pip install weasyprint` (w zależności od systemu może wymagać dodatkowych bibliotek). **Gotowy PDF jest już w paczce**, więc nie musisz instalować tych narzędzi, jeśli nie chcesz go regenerować.

## Jak czytać wyniki?

1. **Jeden dokument:** zmieniany jest tylko A, natomiast B pozostaje stałym celem. Dla wymaganych k zgodnych bitów oczekiwany koszt to rząd `2^k` obliczeń hashy.
2. **Dwa dokumenty:** zmieniamy A i B, szukamy dowolnego wspólnego k-bitowego prefiksu; koszt jest rzędu `2^(k/2)` (atak urodzinowy).
3. Przy MD5, SHA-1 i SHA-256 **nie znaleziono pełnych kolizji**; porównano tylko pierwsze 8/12/16/20 bitów.
4. W nowych danych SHA-256/16 mediana wyniosła **44 728,5** próby przy jednym dokumencie i **461,5** przy dwóch (różnica ~96,9×).
5. Część Linux/OpenSSL i testowy sekret DH pochodzą z **wcześniejszego eksperymentu**, a nie z nowych dokumentów A i B.

## Dowody poprawności

Podane teksty zostały zapisane w UTF-8 bez zmian. Skrypt zapisuje rzeczywiste pliki wariantów i sprawdza, że oba są różne, ich **pełne** hashe pozostają różne, ale żądany prefiks jest identyczny. Raport opiera wartości w tabelach na CSV zamiast wpisywać liczby ręcznie.

**Uwaga organizacyjna:** instrukcja LAB6 wskazuje CrypTool do części z hashami. Tutaj odtworzono eksperyment funkcjonalnie w Pythonie; akceptację tego zastępstwa warto uzgodnić z prowadzącą.

**Uwaga:** plik `wyniki/raport.md` to pomocniczy raport z oryginalnego programu pomiarowego, w którym mediany prób mogą być zaokrąglone. W kompletnym `sprawozdanie.md` mediany zachowują wartości połówkowe (np. 461,5).

**Aktualizacja:** dołączono 720 rzeczywistych wyników z nowego archiwum; wykresy i tabele odpowiadają tej serii. Generator ma domyślnie 30 powtórzeń.
