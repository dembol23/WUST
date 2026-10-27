# Laboratorium nr 3 — blokowe algorytmy szyfrowania

> Raport wygenerowany: 2026-10-20. Dane są wynikiem **nowego uruchomienia kodu**, a nie kopią wartości z poprzedniego sprawozdania.

## Cel i metodyka

Badano wpływ struktury tekstu jawnego, algorytmu, klucza i trybu pracy na kryptogram, a następnie propagację uszkodzeń oraz możliwość równoległego przetwarzania.
Wykorzystano trzy teksty po 1200 B (jednorodny, średnio zróżnicowany i zróżnicowany), dane okresowe po 1600 B oraz deterministyczne ziarno **42**.
Szyfry: AES-128/AES-192/AES-256 (blok 128 bitów) i DES (blok 64 bity, 56 bitów klucza efektywnego). DES realizuje równoważny wariant 3DES-EDE z trzema takimi samymi podkluczami. Biblioteka: `cryptography`. W ECB i CBC zastosowano PKCS#7 w testach statystycznych; w testach błędów użyto pełnych bloków **bez dopełnienia**. CFB ma segment równy pełnemu blokowi (CFB-128). IV ma długość bloku i w eksperymentach służy do odtwarzania wyników; nie jest tajny.

**Przykłady TJ:** jednorodny: `AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA…`, średnio zróżnicowany: `abcd abcd test abcd abcd test abcd abcd test abcd abcd …`, zróżnicowany: `ea ipsum labore tempor irure consequat cillum amet ad i…`.

**Metryki:** empiryczna entropia Shannona bajtów `H = -Σ p(x) log₂ p(x)` [bit/bajt], statystyka χ² względem równomiernych 256 wartości bajtowych oraz liczba różnych pełnych bloków.
Eksperymenty są dydaktyczne. Generator `random.Random` **nie nadaje się** do tworzenia prawdziwych kluczy. Wszystkie omawiane tryby bez osobnego MAC nie zapewniają integralności ani uwierzytelnienia.

## 1. Algorytmy blokowe

### 1.1 Entropia tekstu jawnego i tajnego

**Zasada DES (część demonstracyjna):** DES działa na blokach 64-bitowych, wykonuje 16 rund sieci Feistela, w których prawa i lewa połowa bloku są łączone z podkluczami pochodzącymi z 56-bitowego klucza efektywnego. Odszyfrowanie przeprowadza te same rundy w odwrotnej kolejności podkluczy.

| Algorytm | TJ | H(TJ) | H(ECB) | H(CBC) | χ²(CBC) | Unikalne bloki ECB |
| --- | --- | --- | --- | --- | --- | --- |
| AES | jednorodny | 0.000 | 4.088 | 7.838 | 261 | 2/76 |
| AES | średnio zróżnicowany | 2.923 | 7.189 | 7.840 | 255 | 16/76 |
| AES | zróżnicowany | 3.997 | 7.829 | 7.823 | 294 | 76/76 |
| DES | jednorodny | 0.000 | 3.057 | 7.821 | 288 | 2/151 |
| DES | średnio zróżnicowany | 2.923 | 6.574 | 7.860 | 222 | 16/151 |
| DES | zróżnicowany | 3.997 | 7.813 | 7.831 | 277 | 140/151 |

Punkt odniesienia: losowe bajty o długości 1216 B (`n=24`): H = **7.848 ± 0.017** bit/bajt.
Dla skończonego tekstu entropia próbki losowej jest zwykle niższa od 8 bit/bajt.

**Histogramy 1.1:** poniżej pokazano osobno każdy rodzaj TJ, a obok jego szyfrogramy z AES i DES w trybach ECB oraz CBC. W każdym panelu podano entropię empiryczną i liczbę bajtów; skale liczności (oś Y) są niezależne.

**Tekst jednorodny:**

![Histogramy: jednorodny TJ oraz AES/DES ECB/CBC](figury/histogramy_1_1_jednorodny.png)

**Obserwacja dla tego TJ:** H(TJ) = 0.000 bit/bajt. Dla AES: H(ECB) = 4.088, H(CBC) = 7.838, różne bloki ECB: 2/76. Dla DES: H(ECB) = 3.057, H(CBC) = 7.821, różne bloki ECB: 2/151. Powtarzalność bloków jest odrębną informacją od rozkładu pojedynczych bajtów.

**Tekst średnio zróżnicowany:**

![Histogramy: średnio zróżnicowany TJ oraz AES/DES ECB/CBC](figury/histogramy_1_1_sredni.png)

**Obserwacja dla tego TJ:** H(TJ) = 2.923 bit/bajt. Dla AES: H(ECB) = 7.189, H(CBC) = 7.840, różne bloki ECB: 16/76. Dla DES: H(ECB) = 6.574, H(CBC) = 7.860, różne bloki ECB: 16/151. Powtarzalność bloków jest odrębną informacją od rozkładu pojedynczych bajtów.

**Tekst zróżnicowany:**

![Histogramy: zróżnicowany TJ oraz AES/DES ECB/CBC](figury/histogramy_1_1_zroznicowany.png)

**Obserwacja dla tego TJ:** H(TJ) = 3.997 bit/bajt. Dla AES: H(ECB) = 7.829, H(CBC) = 7.823, różne bloki ECB: 76/76. Dla DES: H(ECB) = 7.813, H(CBC) = 7.831, różne bloki ECB: 140/151. Powtarzalność bloków jest odrębną informacją od rozkładu pojedynczych bajtów.

**Wniosek (1.4, 1.7, 1.9):** przy jednorodnym TJ ECB zachowuje powtarzalne bloki, dlatego ma niską różnorodność kryptogramu i nietypowy histogram. CBC maskuje powtórzenia bloków. Wyniki dla AES i DES są zbliżone statystycznie w CBC, mimo że bezpieczeństwo AES i DES jest zupełnie różne. Na krótkiej próbce entropia TT nie jest wiarygodnym miernikiem bezpieczeństwa.

### 1.2, 1.6, 1.8 Długość i wartość klucza

Próby szyfrowano w CBC, zawsze ten sam TJ; **w obrębie algorytmu stały IV**. Wartości kluczy zmieniały się między próbami. W ten sposób wpływu klucza nie mylimy ze zmianą IV.

| Szyfr | Długość klucza [bit] | Próby | Średnie H(TT) | Odch. stand. |
| --- | --- | --- | --- | --- |
| AES | 128 | 12 | 7.8420 | 0.0145 |
| AES | 192 | 12 | 7.8398 | 0.0144 |
| AES | 256 | 12 | 7.8433 | 0.0144 |
| DES | 64 (efektywnie 56) | 12 | 7.8395 | 0.0140 |

**Przykład zmiany jednego bitu klucza AES-128:** H(TT) = 7.8226 → 7.8362 bit/bajt; zmieniło się 49.8% bitów TT (stałe TJ i IV). Przykładowy klucz `K = d03538496c43f2471a436fb734d31ddd`, `K′ = d13538496c43f2471a436fb734d31ddd`, `IV = aed4ea26f04dc6f2b01f180fd84af4fd`.

**Osobny test wartości klucza AES-128:** ten sam tekst zróżnicowany, tryb CBC oraz stały IV `9fbdefd60b5f9c4438f0727e89c5fa8b`. Klucze: zerowy, okresowy, losowy oraz klucz z jednym ustawionym bitem. Odsetek zmienionych bitów porównujemy z TT otrzymanym dla klucza zerowego:

| Klucz | H(TJ) | H(TT) [bit/B] | Różne bity TT względem K=0 | Wartość K (hex) |
| --- | --- | --- | --- | --- |
| zerowy | 3.997 | 7.8408 | 0.0% | `00000000000000000000000000000000` |
| okresowy | 3.997 | 7.8475 | 50.1% | `41424344414243444142434441424344` |
| losowy | 3.997 | 7.8475 | 49.7% | `70fc1cc063eb1cdadabbdf310097de7a` |
| jeden_bit | 3.997 | 7.8356 | 50.1% | `01000000000000000000000000000000` |

![Histogramy: ten sam TJ, klucz zerowy i losowy](figury/histogramy_1_2_klucze.png)

**Obserwacja (1.8):** różne klucze zmieniają poszczególne bity kryptogramu, ale histogram i empiryczna entropia same w sobie nie pozwalają ocenić odporności klucza na ataki. Nie oznacza to, że klucz zerowy jest bezpieczny w praktycznej konfiguracji systemu.

**Wniosek (1.6 i 1.8):** zmiana długości lub wartości klucza nie powinna systematycznie zwiększać empirycznej entropii TT. Zmiany wartości entropii są niewielkie i zależą od skończonej próbki, a długość klucza wpływa przede wszystkim na trudność przeszukiwania kluczy.

### 1.3 i 1.5 Zastosowania i porównanie z szyframi klasycznymi

**1.3:** AES (blok 128 bitów, klucze 128/192/256 bitów) jest współczesnym standardem, m.in. w przechowywaniu i transmisji danych. Do nowych systemów zalecany jest tryb uwierzytelniany, np. AES-GCM; DES (efektywnie 56-bitowy klucz) nie nadaje się do współczesnej ochrony danych.

**1.5:** dla tego samego tekstu z alfabetu A–Z H(TJ) = 3.741, po szyfrze Cezara H = 3.741, po szyfrze Vigenère’a H = 4.584 bit/znak. Szyfr Cezara jest bijekcją symboli, więc histogram jedynie się przestawia. Entropii liter A–Z nie wolno bezpośrednio utożsamiać z entropią bajtów AES.

## 2. Tryby pracy szyfrów blokowych

### 2.1–2.4 i 2.7 Okresowość, histogramy i wygląd TT

Szyfr AES-128, `K=f2c0c9c9ae6862cb9477105a19fcba27`, `IV=d45446e0d1469dc121363af76d3a1d59`. Testy obejmują TJ o okresie 1 B, 4 B oraz 5 B (okres 5 B nie dzieli długości bloku AES).

| TJ | Tryb | H(TJ) | H(TT) | Różne bloki TT | Dł. TT [B] |
| --- | --- | --- | --- | --- | --- |
| A | ECB | 0.000 | 4.064 | 2/101 | 1616 |
| A | CBC | 0.000 | 7.881 | 101/101 | 1616 |
| A | CFB | 0.000 | 7.873 | 100/100 | 1600 |
| A | OFB | 0.000 | 7.890 | 100/100 | 1600 |
| abcd | ECB | 2.000 | 4.069 | 2/101 | 1616 |
| abcd | CBC | 2.000 | 7.881 | 101/101 | 1616 |
| abcd | CFB | 2.000 | 7.883 | 100/100 | 1600 |
| abcd | OFB | 2.000 | 7.904 | 100/100 | 1600 |
| abcde | ECB | 2.322 | 6.091 | 6/101 | 1616 |
| abcde | CBC | 2.322 | 7.888 | 101/101 | 1616 |
| abcde | CFB | 2.322 | 7.844 | 100/100 | 1600 |
| abcde | OFB | 2.322 | 7.888 | 100/100 | 1600 |

Dodatkowo, zgodnie z zadaniem 2.2, ten sam **tekst zróżnicowany** zaszyfrowano w czterech trybach:

| Tryb | H(TJ) | H(TT) | Różne bloki TT |
| --- | --- | --- | --- |
| ECB | 3.992 | 7.880 | 101/101 |
| CBC | 3.992 | 7.881 | 101/101 |
| CFB | 3.992 | 7.864 | 100/100 |
| OFB | 3.992 | 7.896 | 100/100 |

**Histogramy 2.3:** dwa zestawy porównawcze pokazują te same cztery tryby ECB/CBC/OFB/CFB. Pierwszy bada powtarzający się tekst (najlepiej ujawnia problem ECB), drugi tekst zróżnicowany (zgodnie z zadaniem 2.2).

**Tekst okresowy `abcdabcd…`:**

![Histogramy: okresowy TJ oraz ECB/CBC/OFB/CFB](figury/histogramy_2_3_okresowy.png)

**Tekst zróżnicowany:**

![Histogramy: zróżnicowany TJ oraz ECB/CBC/OFB/CFB](figury/histogramy_2_3_zroznicowany.png)

**Powtarzalność bloków TT:** poniżej każdy prostokąt to pełny blok AES (16 bajtów), a jednakowy kolor i identyfikator `B1` w obrębie wiersza oznaczają dokładnie identyczne bajty TT. Kolory nie są miarą bezpieczeństwa.

![Mapa identycznych bloków w ECB/CBC/OFB/CFB](figury/bloki_2_4.png)

**Obserwacja (2.4):** w ECB dla okresu dzielącego rozmiar bloku wszystkie pełne bloki TJ są identyczne, a więc i bloki TT się powtarzają. W pozostałych trybach ten test nie ujawnił takiego wzorca.

Pierwsze **trzy bloki** kryptogramu dla TJ `abcdabcd...`:

```text
TJ   61626364616263646162636461626364 61626364616263646162636461626364 61626364616263646162636461626364
ECB  2b427a174baf9496c95e48f7e3c7a71c 2b427a174baf9496c95e48f7e3c7a71c 2b427a174baf9496c95e48f7e3c7a71c
CBC  6cb8aec65f6972fd17b40e7434fda2b9 1b23a12235beadca18540ea90af4e46c aab3d1bb2d0d76a037a60a709a6b82a6
CFB  c33c78abf14430aed53d26d3175a0e88 57186ced8dacdf2e0267cfbd6c65fea0 afbc7bb152619039fb418423e2ce403a
OFB  c33c78abf14430aed53d26d3175a0e88 2daca37def7c4ad2816086527ee0b4c4 c7810b529b1bd2cc8b76e1f04e0183c3
```

**Wniosek (2.4, 2.7):** w ECB identyczne bloki TJ tworzą identyczne bloki TT (przeciek wzorca); CBC, CFB i OFB nie zachowują tego powtórzenia przy prawidłowym wykorzystaniu IV. ECB nie nadaje się do zwykłego szyfrowania wieloblokowych danych o powtarzalnej strukturze. Wysoka entropia TT w pozostałych trybach nie stanowi dowodu bezpieczeństwa.

### 2.5, 2.8 i 2.9 Błędy kryptogramu i utrata danych

AES-128, TJ = 192 B (12 bloków), **bez paddingu**. Klucz: `c548012aff681a305eb0f4a626fb4864`; IV: `abe14b0cab572417c99d57005724c74d`. Wykonano sześć modyfikacji TT w każdym trybie. Tabela zawiera pięć reprezentatywnych rodzajów uszkodzeń; dodatkowo kod bada zmianę dwóch bitów w różnych blokach.

| Tryb | Modyfikacja | Wynik | Uszkodzone bloki TJ | Uwaga |
| --- | --- | --- | --- | --- |
| ECB | Zamiana 1 bitu w bloku 4 | ODSZYFROWANO | 4 | poprawnych pełnych bloków 11/12 |
| ECB | Wstawienie 1 B w bloku 5 | ODRZUCONE | nie dotyczy | Długość szyfrogramu nie jest wielokrotnością rozmiaru bloku |
| ECB | Usunięcie 1 B w bloku 5 | ODRZUCONE | nie dotyczy | Długość szyfrogramu nie jest wielokrotnością rozmiaru bloku |
| ECB | Wstawienie 1 bloku przed 6 | ODSZYFROWANO | 6 | poprawnych pełnych bloków 12/13 |
| ECB | Usunięcie bloku 6 | ODSZYFROWANO | brak | poprawnych pełnych bloków 11/11 |
| CBC | Zamiana 1 bitu w bloku 4 | ODSZYFROWANO | 4, 5 | poprawnych pełnych bloków 10/12 |
| CBC | Wstawienie 1 B w bloku 5 | ODRZUCONE | nie dotyczy | Długość szyfrogramu nie jest wielokrotnością rozmiaru bloku |
| CBC | Usunięcie 1 B w bloku 5 | ODRZUCONE | nie dotyczy | Długość szyfrogramu nie jest wielokrotnością rozmiaru bloku |
| CBC | Wstawienie 1 bloku przed 6 | ODSZYFROWANO | 6, 7 | poprawnych pełnych bloków 11/13 |
| CBC | Usunięcie bloku 6 | ODSZYFROWANO | 6 | poprawnych pełnych bloków 10/11 |
| CFB | Zamiana 1 bitu w bloku 4 | ODSZYFROWANO | 4, 5 | poprawnych pełnych bloków 10/12 |
| CFB | Wstawienie 1 B w bloku 5 | ODSZYFROWANO | 5, 6, 7, 8, 9, 10, 11, 12 | poprawnych pełnych bloków 4/12 |
| CFB | Usunięcie 1 B w bloku 5 | ODSZYFROWANO | 5, 6, 7, 8, 9, 10, 11 | poprawnych pełnych bloków 4/11 |
| CFB | Wstawienie 1 bloku przed 6 | ODSZYFROWANO | 6, 7 | poprawnych pełnych bloków 11/13 |
| CFB | Usunięcie bloku 6 | ODSZYFROWANO | 6 | poprawnych pełnych bloków 10/11 |
| OFB | Zamiana 1 bitu w bloku 4 | ODSZYFROWANO | 4 | poprawnych pełnych bloków 11/12 |
| OFB | Wstawienie 1 B w bloku 5 | ODSZYFROWANO | 5, 6, 7, 8, 9, 10, 11, 12 | poprawnych pełnych bloków 4/12 |
| OFB | Usunięcie 1 B w bloku 5 | ODSZYFROWANO | 5, 6, 7, 8, 9, 10, 11 | poprawnych pełnych bloków 4/11 |
| OFB | Wstawienie 1 bloku przed 6 | ODSZYFROWANO | 6, 7, 8, 9, 10, 11, 12, 13 | poprawnych pełnych bloków 5/13 |
| OFB | Usunięcie bloku 6 | ODSZYFROWANO | 6, 7, 8, 9, 10, 11 | poprawnych pełnych bloków 5/11 |

`Uszkodzone bloki` są numerowane od 1; po wstawieniu/usunięciu **całego** bloku porównano odszyfrowanie z odpowiednio wyrównanym TJ. W przypadku wstawienia bloku porównawczo przyjęto zerową zawartość wstawionego bloku; nie oznacza to, że można odzyskać jego pierwotną treść. Dla wstawienia/usunięcia **jednego bajtu** w ECB/CBC odszyfrowanie jest odrzucane z powodu niewłaściwej długości TT; program nie dopisuje zer.

**Mapa uszkodzonych bajtów** przy zmianie jednego bitu w czwartym bloku szyfrogramu. Każda komórka przedstawia **jeden bajt** po odszyfrowaniu; granice bloków zaznaczono pionowymi liniami:

![Mapa propagacji przekłamanego bitu szyfrogramu](figury/bledy_2_8_bajty.png)

**Uwaga:** w trybie OFB czerwony powinien być dokładnie jeden bajt; CFB i CBC uszkadzają również następny blok, ale w inny sposób. Zielone pola oznaczają bajty identyczne z oryginalnym TJ.

Przykład: skutki **jednego przekłamanego bitu TT** (porównanie bloków 4–5 odszyfrowanego tekstu, heksadecymalnie):

**ECB** — łącznie zmienionych bajtów: 16

```text
PRZED: 20 69 6e 63 69 64 69 64 75 6e 74 20 6e 6f 73 74 72 75 64 20 64 6f 6c 6f 72 20 6d 61 67 6e 61 20
PO:    6a e1 c5 ab e7 74 59 92 cb 70 8b 55 99 aa ad 76 72 75 64 20 64 6f 6c 6f 72 20 6d 61 67 6e 61 20
        ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^                                                
```
**CBC** — łącznie zmienionych bajtów: 17

```text
PRZED: 20 69 6e 63 69 64 69 64 75 6e 74 20 6e 6f 73 74 72 75 64 20 64 6f 6c 6f 72 20 6d 61 67 6e 61 20
PO:    c1 6f 0f c4 03 b3 5e 73 62 81 8b 94 b8 d4 4d 03 72 75 64 20 65 6f 6c 6f 72 20 6d 61 67 6e 61 20
        ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^             ^^                                 
```
**CFB** — łącznie zmienionych bajtów: 17

```text
PRZED: 20 69 6e 63 69 64 69 64 75 6e 74 20 6e 6f 73 74 72 75 64 20 64 6f 6c 6f 72 20 6d 61 67 6e 61 20
PO:    20 69 6e 63 68 64 69 64 75 6e 74 20 6e 6f 73 74 8f 82 fc 6e e6 9e 50 1d e3 fc 02 79 8f db e4 b3
                    ^^                                  ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^ ^^
```
**OFB** — łącznie zmienionych bajtów: 1

```text
PRZED: 20 69 6e 63 69 64 69 64 75 6e 74 20 6e 6f 73 74 72 75 64 20 64 6f 6c 6f 72 20 6d 61 67 6e 61 20
PO:    20 69 6e 63 68 64 69 64 75 6e 74 20 6e 6f 73 74 72 75 64 20 64 6f 6c 6f 72 20 6d 61 67 6e 61 20
                    ^^                                                                                 
```

**Wniosek (2.8, 2.9):** ECB uszkadza wyłącznie odszyfrowanie tego samego bloku; CBC uszkadza cały blok i odwraca odpowiadający bit w następnym. W pełnoblokowym CFB bit zmienia się w bieżącym bloku, a cały następny blok odszyfrowuje się błędnie. OFB zmienia tylko odpowiedni bit. CBC i CFB mogą odzyskać synchronizację po utracie pełnego bloku przy znanej granicy bloków; OFB pozostaje rozsynchronizowany, jeśli nie wyrównamy pozycji strumienia klucza. Są to wnioski z eksperymentu bez weryfikacji MAC.

### 2.6 Rozpoznawanie kryptogramów z instrukcji

- **a:** 112 B; dla bloku 8 B: 2/14 unikalnych, okres 2 blok(ów); dla bloku 16 B: 1/7 unikalnych, okres 1 blok(ów).
- **b:** 160 B; dla bloku 8 B: 4/20 unikalnych, okres 4 blok(ów); dla bloku 16 B: 2/10 unikalnych, okres 2 blok(ów).
- **c:** nie da się analizować całego ciągu jako bajtów: Nieparzysta liczba cyfr hex — brak jednego półbajtu (cyfr hex: 223). Nie dopisano automatycznie brakującego półbajtu.

**Interpretacja:** w `a` dla 16 B powtarza się jeden blok, w `b` naprzemiennie dwa bloki 16 B — silna przesłanka dla ECB i powtarzalnego tekstu jawnego. Nie można jednak jednoznacznie wyznaczyć algorytmu ani rozmiaru bloku z samych powtórzeń (blok 8 B też jest możliwy). W `c` uszkodzenie zapisu uniemożliwia rzetelną analizę całości, a nawet poprawne, niepowtarzalne TT nie pozwala rozróżnić CBC, CFB i OFB bez dodatkowych informacji.

### 2.10 Zastosowania ECB i CBC

ECB można rozważać wyłącznie dla pojedynczych, niezależnych bloków, gdy ujawnienie ich powtórzeń jest akceptowalne; nie jest odpowiedni do plików. CBC ukrywa powtarzalne bloki przy świeżym, nieprzewidywalnym IV i właściwym dopełnieniu, ale sam nie zapewnia integralności i wymaga zabezpieczeń przed atakami na padding. Do nowych wdrożeń należy preferować uwierzytelnione szyfrowanie (np. AES-GCM).

### 2.11 Równoległość szyfrowania i deszyfrowania

| Tryb | Szyfrowanie bloków równoległe | Deszyfrowanie bloków równoległe | Uwagi |
| --- | --- | --- | --- |
| ECB | TAK | TAK | Bloki niezależne |
| CBC | NIE | TAK | Każdy blok TT jest znany; do deszyfrowania potrzebny poprzedni blok TT |
| CFB (pełny blok) | NIE | TAK | Przy deszyfrowaniu wejście AES = poprzedni blok TT |
| OFB | NIE (generacja strumienia) | NIE (generacja strumienia) | Kolejne stany zależne od poprzednich; XOR można równoleglić po wytworzeniu strumienia |

**Pomiar kontrolny:** odszyfrowanie CBC w 4 niezależnych fragmentach po 48 B z poprzednim blokiem TT jako wektorem startowym: **ZGODNE** z wynikiem sekwencyjnym. Podzielenie na fragmenty nie znosi konieczności przekazania właściwego stanu.

## Wnioski końcowe

1. O sile zabezpieczenia nie rozstrzyga wysoka empiryczna entropia kryptogramu. DES może dawać zbliżony histogram do AES, mimo krótkiego klucza.
2. ECB ujawnia regularną strukturę, zaś CBC, CFB i OFB w testowanych warunkach ją maskują.
3. Tryby różnią się propagacją błędów i możliwościami synchronizacji; nie należy tego utożsamiać z uwierzytelnieniem.
4. Podczas dzielenia danych do równoległego przetwarzania trzeba zachować prawidłowy stan początkowy dla każdego fragmentu.

## Odtwarzalność

Uruchomienie: `lab3 --seed 42 --text-length 1200 --periodic-length 1600 --key-trials 12 --reference-trials 24 --output raport`. Skrypt zapisuje też `wyniki.json`, a rysunki w katalogu `figury/`. W raporcie podano reprezentatywne klucze i IV; pozostałe generuje deterministycznie konfiguracja w kodzie.

### Źródła

- Instrukcja prowadzącego: *Cyberbezpieczeństwo — Laboratorium nr 3, Blokowe algorytmy szyfrowania* (01.10.2024).
- Własne eksperymenty wygenerowane tym programem.
