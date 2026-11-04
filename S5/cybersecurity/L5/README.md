# LAB5 – wersja bez zadań wymagających osobnych plików

Projekt opracowany na podstawie instrukcji LAB5 „Analiza współczesnych algorytmów”.

## Zakres

- **1.1–1.10:** eksperymenty brute force i odpowiedzi (AES-128/Camellia-128, teoretyczne przestrzenie kluczy 64/128/192/256 bitów, 4–24+ nieznanych bitów, pozycje, weryfikacja klucza, rozmiar szyfrogramu, kompresja).
- **2.1:** rozkład liczby powstałej z połączenia numeru indeksu, roku, miesiąca, dnia, godziny i minuty.
- **2.2:** liczby pierwsze – czasy wyszukiwania i liczba pierwszych w przedziałach.
- **2.6–2.9:** odpowiedzi **teoretyczne** dotyczące bezpieczeństwa RSA.
- **Pominięte 2.3–2.5:** zadania z plikami `lab_5_numbers.txt` / `lab_5_number.txt`; brak kodu Sage i brak niepotrzebnych prób z podpowiedzią.

## Instalacja (macOS, Python 3.11)

W terminalu otwartym w tym folderze:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Jeżeli masz już aktywne `.venv`, wykonaj tylko `python -m pip install -r requirements.txt`.

## Uruchomienie

```bash
python lab5.py --index 284317 --output raport
```

Zostaną utworzone: `raport/wyniki.json`, `raport/raport.md` i `raport/figury/*.png`.
Dane 2.1 biorą bieżący czas ze strefy Europe/Warsaw; możesz ustalić datę i godzinę, np.:

```bash
python lab5.py --index 284317 --datetime 2026-11-01T23:24 --output raport
```

W spakowanym katalogu `wyniki_przykladowe/` znajduje się gotowy przykład na tym indeksie i jawnie ustalonej dacie 2026-11-01 23:24. **Czasy pomiarów zależą od komputera**, więc na Macu otrzymasz inne wyniki.

## Kontrola programu

```bash
python -m unittest discover -s tests -v
```

## Raport PDF i HTML (opcjonalnie)

`wyniki_przykladowe` zawiera gotowe `raport.pdf` oraz `sprawozdanie.html`. Po wygenerowaniu własnych wyników możesz utworzyć PDF i HTML na komputerze z Pandoc i WeasyPrint:

```bash
brew install pandoc
python -m pip install weasyprint
python renderuj_pdf.py --output raport
```

To **opcjonalne**: podstawowy skrypt działa bez Pandoc i WeasyPrint.

## Uczciwość wyników

- Pomiary w raporcie powstają przez faktyczne uruchomienie programu. Przeszukiwanie dużych przestrzeni klucza jest oszacowaniem, nie realnym łamaniem pełnego AES-128.
- Wartości czasu zależą od sprzętu, a parametry do generowania danych testowych nie są przeznaczone do ochrony informacji.
- 2.6–2.9: odpowiedzi teoretyczne bez eksperymentów 2.3–2.5, co jest oznaczone w raporcie.
- Jeśli termin wykonania laboratorium był inny, uruchom program z odpowiednim czasem dla zadania 2.1.
