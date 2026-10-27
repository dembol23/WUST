# Laboratorium 3: szyfry blokowe — generator sprawozdania

Modularny projekt **Python 3.10+** do wykonania wybranych pomiarów z instrukcji
„Cyberbezpieczeństwo — laboratorium nr 3, Blokowe algorytmy szyfrowania”.
Generator zapisuje gotowy raport **Markdown**, sześć plansz histogramów PNG
oraz dwie mapy diagnostyczne PNG (powtórzenia bloków i propagacja błędów)
i wyniki liczbowe JSON. Przykładowy raport pochodzi z uruchomienia aplikacji.

## Instalacja

```bash
python -m venv .venv
source .venv/bin/activate               # Linux/macOS
# .venv\Scripts\activate                # Windows (PowerShell)
pip install -e ".[dev]"
```

Alternatywnie bez instalowania projektu (po zainstalowaniu zależności):

```bash
PYTHONPATH=src python -m lab3 --output raport
```

## Wygenerowanie raportu

```bash
lab3 --output raport
lab3 --output raport_kontrolny --seed 123 --key-trials 30
```

Wynik:

```text
raport/
├── raport.md
├── wyniki.json
└── figury/
    ├── histogramy_1_1_jednorodny.png
    ├── histogramy_1_1_sredni.png
    ├── histogramy_1_1_zroznicowany.png
    ├── histogramy_1_2_klucze.png
    ├── histogramy_2_3_okresowy.png
    ├── histogramy_2_3_zroznicowany.png
    ├── bloki_2_4.png
    └── bledy_2_8_bajty.png
```

### Jak dobierane są histogramy

- **1.1:** trzy plansze, osobno dla TJ jednorodnego, średnio zróżnicowanego i
  zróżnicowanego. Każda zawiera **TJ, AES-ECB, AES-CBC, DES-ECB, DES-CBC**.
- **2.3:** dwie plansze: TJ okresowy (`abcd...`) i TJ zróżnicowany.
  Każda zawiera **TJ, ECB, CBC, OFB, CFB** dla AES-128.
- Obliczenia entropii i liczbę bajtów pokazano w nagłówku każdego panelu.
  Histogram ma wszystkie 256 wartości bajtów; oś Y jest dopasowana osobno
  do każdej serii, więc dla porównania liczności należy czytać wartości osi.
- **1.2:** dodatkowa plansza dwóch histogramów AES-CBC dla tego samego TJ,
  IV i klucza zerowego/losowego; tabela rozszerza porównanie na klucze okresowy
  i różniący się jednym bitem (pozostałe parametry bez zmian).
- **2.4:** `bloki_2_4.png` pokazuje prawdziwą powtarzalność 12 bloków w ECB,
  CBC, OFB i CFB. Identyczne oznaczenia kolorystyczne dotyczą tylko jednego
  wiersza; identyczny kolor między trybami nie oznacza równości szyfrogramów.
- **2.5 / 2.8:** `bledy_2_8_bajty.png` pokazuje *dokładnie zmienione bajty*
  po przekłamaniu jednego bitu szyfrogramu; uzupełniają go fragmenty hex
  z `^^` pod błędnymi bajtami oraz tabela pięciu rodzajów modyfikacji.
- Pod każdą z trzech plansz zadania 1.1 znajduje się komentarz wygenerowany
  z liczb konkretnego pomiaru, a nie wpisany na sztywno.

Markdown można otworzyć w VS Code lub dowolnym edytorze z podglądem Markdown;
linki do wykresów są względne. Do przeniesienia raportu należy zachować `figury/`.

## Testowanie

```bash
pytest -q
```

## Podział na pakiety

```text
src/lab3/
├── config.py                  # parametry wspólne
├── cli.py                     # uruchomienie i zapis JSON
├── assets/kryptogramy.txt     # zadanie 2.6 (dosłowna transkrypcja)
├── core/
│   ├── crypto.py              # AES, DES (równoważny 3DES-EDE), ECB/CBC/CFB/OFB
│   ├── stats.py               # H, χ², bloki, porównanie bitów
│   └── data.py                # 3 typy TJ i teksty okresowe
├── experiments/
│   ├── entropy_lab.py         # 1.1–1.2, 1.5–1.9
│   ├── modes_lab.py           # 2.1–2.4 i 2.7
│   ├── errors_lab.py          # 2.5, 2.8, 2.9
│   ├── identify_lab.py        # 2.6
│   └── parallel_lab.py        # 2.11 (CBC)
└── report/
    ├── plots.py              # histogramy i mapy diagnostyczne PNG
    └── markdown.py           # skład raportu i wnioski
```

## Ograniczenia i poprawność eksperymentów

- **AES**: bloki 128-bitowe, klucze 128/192/256-bitowe.
- **DES**: bloki 64-bitowe, 56 efektywnych bitów klucza; algorytm jest
  odtworzony przez własność `3DES(K,K,K) == DES(K)` i nie służy do bezpiecznego
  zastosowania. DES wycofano z praktycznego użytku z uwagi na krótki klucz.
- **ECB, CBC**: padding PKCS#7 w pomiarach entropii, brak paddingu w testach
  błędów (aby nie mieszać efektów). W przypadku niepełnej liczby bloków
  deszyfrowanie zwraca błąd — brak sztucznego wyrównania zerami.
- **CFB** oznacza CFB z pełnoblokowym segmentem; CFB8 to osobny wariant.
- **OFB i CFB** nie potrzebują paddingu.
- Wyniki statystyczne **zależą od długości próbki i parametrów**; wysokie
  `H(TT)` nie jest dowodem bezpieczeństwa algorytmu.
- `random.Random` służy **jedynie do odtwarzalności**. Nigdy nie używać go
  do wytwarzania sekretów w prawdziwej aplikacji. Wymagane są CSPRNG i
  unikalne/odpowiednie wektory IV lub nonce.
- Tryby z tego laboratorium nie zapewniają uwierzytelnienia; dla nowych
  wdrożeń lepiej używać np. AES-GCM.
- Kryptogram `c` z instrukcji zawiera zapis o nieparzystej liczbie cyfr hex.
  Projekt go nie „naprawia” automatycznie; zgłasza problem.
- Równoległość CBC (deszyfrowania) pokazano **eksperymentalnie**; pozostałe
  tryby zestawiono w oparciu o zasady algorytmów.

## Rozszerzenia

Aby dodać algorytm, rozszerz `core.crypto.CipherSpec`; aby dodać eksperyment,
utwórz moduł w `experiments/`. Widok raportu jest odseparowany od obliczeń:
`report/markdown.py` przyjmuje wyniki bez ponownego szyfrowania.

## Co nowego w wersji 1.1

- Komentarze bezpośrednio pod histogramami dla trzech rodzajów TJ.
- Eksperyment porównawczy czterech wartości klucza AES-128 w stałych warunkach.
- Osobne histogramy dla klucza zerowego i losowego.
- Mapa rzeczywistych powtórzeń pełnych bloków we wszystkich trybach pracy.
- Bajtowa mapa propagacji błędów oraz porównanie fragmentów TJ hex przed/po.
- Zachowano wszystkie poprzednie eksperymenty i raport JSON.
