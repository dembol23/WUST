> **Dembny Wiktor, 284317**  

**22.10.2026**

## Metodyka

### Materiał badawczy

Wykorzystano trzy rodzaje tekstu jawnego (TJ) po **1200 bajtów**: jednorodny, średnio zróżnicowany i zróżnicowany. W badaniu okresowości użyto tekstów po **1600 bajtów**.

| Rodzaj TJ | Przykładowy fragment |
| :-- | :-- |
| Jednorodny | `AAAAAAAAAAAAAAAAAAAAAAAA…` |
| Średnio zróżnicowany | `abcd abcd test abcd abcd test…` |
| Zróżnicowany | `ea ipsum labore tempor irure consequat…` |

### Algorytmy i parametry

- **AES-128, AES-192 i AES-256:** blok 128-bitowy, odpowiednio klucze 128-, 192- i 256-bitowe.

- **DES:** blok 64-bitowy, klucz o długości efektywnej 56 bitów. W bibliotece `cryptography` zastosowano równoważną operację 3DES-EDE z trzema identycznymi podkluczami.

- **Tryby pracy:** ECB, CBC, CFB (segment 128-bitowy dla AES) oraz OFB.

- **IV:** długość równa długości bloku. Wartości IV zapisano lub odtworzono deterministycznie na potrzeby eksperymentów.

### Sposób oceny

Mierzono empiryczną entropię Shannona rozkładu bajtów oraz liczbę różnych pełnych bloków szyfrogramu:

$$
H=-\sum_x p(x)\log_2 p(x)\quad [\mathrm{bit/bajt}]
$$

Wyniki porównywano z histogramami częstości bajtów. **Unikalne bloki** oznaczają liczbę różnych wartości bloków wśród wszystkich bloków szyfrogramu, np. `2/76`.

### Odtwarzalność eksperymentów

```bash
lab3 --seed 42 --text-length 1200 --periodic-length 1600 \

  --key-trials 12 --reference-trials 24 --output raport
```

---

## 1. Algorytmy blokowe

### 1.1. Entropia tekstu jawnego i szyfrogramu

<table>
  <thead>
    <tr>
      <th>Algorytm</th>
      <th>TJ</th>
      <th>H(TJ)</th>
      <th>H(ECB)</th>
      <th>H(CBC)</th>
      <th>Unikalne bloki ECB</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="3" align="center"><strong>AES</strong></td>
      <td>jednorodny</td>
      <td align="right">0.000</td>
      <td align="right">4.088</td>
      <td align="right">7.838</td>
      <td align="right">2/76</td>
    </tr>
    <tr>
      <td>średnio zróżnicowany</td>
      <td align="right">2.923</td>
      <td align="right">7.189</td>
      <td align="right">7.840</td>
      <td align="right">16/76</td>
    </tr>
    <tr>
      <td>zróżnicowany</td>
      <td align="right">3.997</td>
      <td align="right">7.829</td>
      <td align="right">7.823</td>
      <td align="right">76/76</td>
    </tr>
    <tr>
      <td rowspan="3" align="center"><strong>DES</strong></td>
      <td>jednorodny</td>
      <td align="right">0.000</td>
      <td align="right">3.057</td>
      <td align="right">7.821</td>
      <td align="right">2/151</td>
    </tr>
    <tr>
      <td>średnio zróżnicowany</td>
      <td align="right">2.923</td>
      <td align="right">6.574</td>
      <td align="right">7.860</td>
      <td align="right">16/151</td>
    </tr>
    <tr>
      <td>zróżnicowany</td>
      <td align="right">3.997</td>
      <td align="right">7.813</td>
      <td align="right">7.831</td>
      <td align="right">140/151</td>
    </tr>
  </tbody>
</table>

**Tekst jednorodny:**

![Histogramy: jednorodny TJ oraz AES/DES ECB/CBC](figury/histogramy_1_1_jednorodny.png)

**Tekst średnio zróżnicowany:**

![Histogramy: średnio zróżnicowany TJ oraz AES/DES ECB/CBC](figury/histogramy_1_1_sredni.png)

**Tekst zróżnicowany:**

![Histogramy: zróżnicowany TJ oraz AES/DES ECB/CBC](figury/histogramy_1_1_zroznicowany.png)

**Wniosek — zadanie 1.1 (pytania 1.4, 1.7 i 1.9):** Przy jednorodnym TJ ECB zachowuje powtarzalne bloki, dlatego ma niską różnorodność kryptogramu i nietypowy histogram. CBC maskuje powtórzenia bloków. Wyniki dla AES i DES są zbliżone statystycznie w CBC, mimo że bezpieczeństwo AES i DES jest zupełnie różne. Na krótkiej próbce entropia TT nie jest wiarygodnym miernikiem bezpieczeństwa.

### 1.2, 1.6 i 1.8. Długość i wartość klucza

Próby szyfrowano w CBC, zawsze ten sam TJ; **w obrębie algorytmu stały IV**. Wartości kluczy zmieniały się między próbami.

| Szyfr | Długość klucza [bit] | Próby | Średnie H(TT) | Odch. stand. |
| :-- | --: | --: | --: | --: |
| AES | 128 | 12 | 7.8420 | 0.0145 |
| AES | 192 | 12 | 7.8398 | 0.0144 |
| AES | 256 | 12 | 7.8433 | 0.0144 |
| DES | 64 (efektywnie 56) | 12 | 7.8395 | 0.0140 |

**Przykład zmiany jednego bitu klucza AES-128:** H(TT) = 7.8226 → 7.8362 bit/bajt; zmieniło się 49.8% bitów TT (stałe TJ i IV). Przykładowy klucz `K = d03538496c43f2471a436fb734d31ddd`, `K′ = d13538496c43f2471a436fb734d31ddd`, `IV = aed4ea26f04dc6f2b01f180fd84af4fd`.

**Osobny test wartości klucza AES-128:** ten sam tekst zróżnicowany, tryb CBC oraz stały IV `9fbdefd60b5f9c4438f0727e89c5fa8b`. Klucze: zerowy, okresowy, losowy oraz klucz z jednym ustawionym bitem. Odsetek zmienionych bitów porównujemy z TT otrzymanym dla klucza zerowego:

| Rodzaj klucza | H(TJ) | H(TT) [bit/B] | Zmienione bity TT względem K = 0 |
| :-- | --: | --: | --: |
| Zerowy | 3.997 | 7.8408 | 0.0% |
| Okresowy | 3.997 | 7.8475 | 50.1% |
| Losowy | 3.997 | 7.8475 | 49.7% |
| Jeden ustawiony bit | 3.997 | 7.8356 | 50.1% |

Wartości kluczy AES-128 (hex):

```text
Zerowy:     00000000000000000000000000000000
Okresowy:   41424344414243444142434441424344
Losowy:     70fc1cc063eb1cdadabbdf310097de7a
Jeden bit:  01000000000000000000000000000000
```

Wszystkie cztery histogramy przedstawiają szyfrowanie **tego samego tekstu i z tym samym IV**. Zmienia się wyłącznie wartość klucza.

![Histogramy: ten sam TJ, klucze zerowy, okresowy, losowy i z jednym ustawionym bitem](figury/histogramy_1_2_klucze.png)

**Obserwacja (1.8):** różne klucze zmieniają poszczególne bity kryptogramu, ale histogram i empiryczna entropia same w sobie nie pozwalają ocenić odporności klucza na ataki. Nie oznacza to, że klucz zerowy jest bezpieczny w praktycznej konfiguracji systemu.

**Wniosek — zadanie 1.2 (pytania 1.6 i 1.8):** Zmiana długości lub wartości klucza nie powinna systematycznie zwiększać empirycznej entropii TT. Zmiany wartości entropii są niewielkie i zależą od skończonej próbki, a długość klucza wpływa przede wszystkim na trudność przeszukiwania kluczy.

### 1.3 i 1.5. Zastosowania i porównanie z szyframi klasycznymi

**1.3:** AES (blok 128 bitów, klucze 128/192/256 bitów) jest współczesnym standardem, m.in. w przechowywaniu i transmisji danych. Do nowych systemów zalecany jest tryb uwierzytelniany, np. AES-GCM; DES (efektywnie 56-bitowy klucz) nie nadaje się do współczesnej ochrony danych.

**1.5:** dla tego samego tekstu z alfabetu A–Z H(TJ) = 3.741, po szyfrze Cezara H = 3.741, po szyfrze Vigenère’a H = 4.584 bit/znak. Szyfr Cezara jest bijekcją symboli, więc histogram jedynie się przestawia. Entropii liter A–Z nie wolno bezpośrednio utożsamiać z entropią bajtów AES.

## 2. Tryby pracy szyfrów blokowych

### 2.1–2.4 i 2.7. Okresowość, histogramy i wygląd szyfrogramu

Szyfr AES-128, klucz i IV te same.

| TJ | Tryb | H(TJ) | H(TT) | Różne bloki TT | Dł. TT [B] |
| :-- | :-- | --: | --: | --: | --: |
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

Tekst zróznicowany

| Tryb | H(TJ) | H(TT) | Różne bloki TT |
| :-- | --: | --: | --: |
| ECB | 3.992 | 7.880 | 101/101 |
| CBC | 3.992 | 7.881 | 101/101 |
| CFB | 3.992 | 7.864 | 100/100 |
| OFB | 3.992 | 7.896 | 100/100 |

**Tekst okresowy `abcdabcd…`:**

![Histogramy: okresowy TJ oraz ECB/CBC/OFB/CFB](figury/histogramy_2_3_okresowy.png)

**Tekst zróżnicowany:**

![Histogramy: zróżnicowany TJ oraz ECB/CBC/OFB/CFB](figury/histogramy_2_3_zroznicowany.png)

**Powtarzalność bloków TT:** poniżej każdy prostokąt to pełny blok AES (16 bajtów), a jednakowy kolor i identyfikator `B1` w obrębie wiersza oznaczają dokładnie identyczne bajty TT. Kolory nie są miarą bezpieczeństwa.

![Mapa identycznych bloków w ECB/CBC/OFB/CFB](figury/bloki_2_4.png)

**Obserwacja (2.4):** w ECB dla okresu dzielącego rozmiar bloku wszystkie pełne bloki TJ są identyczne, a więc i bloki TT się powtarzają. W pozostałych trybach ten test nie ujawnił takiego wzorca.

Pierwsze **trzy bloki** kryptogramu dla TJ `abcdabcd...`:

```text

       Blok 1                            Blok 2                            Blok 3

TJ     61626364616263646162636461626364 | 61626364616263646162636461626364 | 61626364616263646162636461626364

ECB    2b427a174baf9496c95e48f7e3c7a71c | 2b427a174baf9496c95e48f7e3c7a71c | 2b427a174baf9496c95e48f7e3c7a71c

CBC    6cb8aec65f6972fd17b40e7434fda2b9 | 1b23a12235beadca18540ea90af4e46c | aab3d1bb2d0d76a037a60a709a6b82a6

CFB    c33c78abf14430aed53d26d3175a0e88 | 57186ced8dacdf2e0267cfbd6c65fea0 | afbc7bb152619039fb418423e2ce403a

OFB    c33c78abf14430aed53d26d3175a0e88 | 2daca37def7c4ad2816086527ee0b4c4 | c7810b529b1bd2cc8b76e1f04e0183c3

```

**Wniosek — pytania 2.4 i 2.7:** W ECB identyczne bloki TJ tworzą identyczne bloki TT (przeciek wzorca); CBC, CFB i OFB nie zachowują tego powtórzenia przy prawidłowym wykorzystaniu IV. ECB nie nadaje się do zwykłego szyfrowania wieloblokowych danych o powtarzalnej strukturze. Wysoka entropia TT w pozostałych trybach nie stanowi dowodu bezpieczeństwa.

### 2.5, 2.8 i 2.9. Błędy kryptogramu i utrata danych

AES-128, TJ = 192 B (12 bloków). Klucz: `c548012aff681a305eb0f4a626fb4864`; IV: `abe14b0cab572417c99d57005724c74d`. 
Wykonano sześć modyfikacji TT w każdym trybie. Tabela zawiera pięć reprezentatywnych rodzajów uszkodzeń; dodatkowo kod bada zmianę dwóch bitów w różnych blokach.

<table>
  <thead>
    <tr>
      <th>Tryb</th>
      <th>Modyfikacja szyfrogramu</th>
      <th>Wynik odszyfrowania</th>
      <th>Uszkodzone bloki TJ</th>
      <th>Uwagi</th>
    </tr>
  </thead>
  <tbody>
    <!-- ECB -->
    <tr>
      <td rowspan="5" align="center"><strong>ECB</strong></td>
      <td>Zamiana 1 bitu w bloku 4</td>
      <td align="center">✓</td>
      <td align="center">4</td>
      <td>Poprawnych bloków: 11/12</td>
    </tr>
    <tr>
      <td>Wstawienie 1 B w bloku 5</td>
      <td align="center">✕</td>
      <td align="center">—</td>
      <td>Długość TT nie jest wielokrotnością 16 B</td>
    </tr>
    <tr>
      <td>Usunięcie 1 B w bloku 5</td>
      <td align="center">✕</td>
      <td align="center">—</td>
      <td>Długość TT nie jest wielokrotnością 16 B</td>
    </tr>
    <tr>
      <td>Wstawienie 1 bloku przed 6</td>
      <td align="center">✓</td>
      <td align="center">6</td>
      <td>Poprawnych bloków: 12/13</td>
    </tr>
    <tr>
      <td>Usunięcie bloku 6</td>
      <td align="center">✓</td>
      <td align="center">—</td>
      <td>Poprawnych bloków: 11/11</td>
    </tr>
    <!-- CBC -->
    <tr>
      <td rowspan="5" align="center"><strong>CBC</strong></td>
      <td>Zamiana 1 bitu w bloku 4</td>
       <td align="center">✓</td>
      <td align="center">4, 5</td>
      <td>Poprawnych bloków: 10/12</td>
    </tr>
    <tr>
      <td>Wstawienie 1 B w bloku 5</td>
       <td align="center">✕</td>
      <td align="center">—</td>
      <td>Długość TT nie jest wielokrotnością 16 B</td>
    </tr>
    <tr>
      <td>Usunięcie 1 B w bloku 5</td>
       <td align="center">✕</td>
      <td align="center">—</td>
      <td>Długość TT nie jest wielokrotnością 16 B</td>
    </tr>
    <tr>
      <td>Wstawienie 1 bloku przed 6</td>
       <td align="center">✓</td>
      <td align="center">6, 7</td>
      <td>Poprawnych bloków: 11/13</td>
    </tr>
    <tr>
      <td>Usunięcie bloku 6</td>
       <td align="center">✓</td>
      <td align="center">6</td>
      <td>Poprawnych bloków: 10/11</td>
    </tr>
    <!-- CFB -->
    <tr>
      <td rowspan="5" align="center"><strong>CFB</strong></td>
      <td>Zamiana 1 bitu w bloku 4</td>
       <td align="center">✓</td>
      <td align="center">4, 5</td>
      <td>Poprawnych bloków: 10/12</td>
    </tr>
    <tr>
      <td>Wstawienie 1 B w bloku 5</td>
      <td align="center">✓</td>
      <td align="center">5–12</td>
      <td>Poprawnych bloków: 4/12</td>
    </tr>
    <tr>
      <td>Usunięcie 1 B w bloku 5</td>
      <td align="center">✓</td>
      <td align="center">5–11</td>
      <td>Poprawnych bloków: 4/11</td>
    </tr>
    <tr>
      <td>Wstawienie 1 bloku przed 6</td>
      <td align="center">✓</td>
      <td align="center">6, 7</td>
      <td>Poprawnych bloków: 11/13</td>
    </tr>
    <tr>
      <td>Usunięcie bloku 6</td>
       <td align="center">✓</td>
      <td align="center">6</td>
      <td>Poprawnych bloków: 10/11</td>
    </tr>
    <!-- OFB -->
    <tr>
      <td rowspan="5" align="center"><strong>OFB</strong></td>
      <td>Zamiana 1 bitu w bloku 4</td>
      <td align="center">✓</td>
      <td align="center">4</td>
      <td>Poprawnych bloków: 11/12</td>
    </tr>
    <tr>
      <td>Wstawienie 1 B w bloku 5</td>
      <td align="center">✓</td>
      <td align="center">5–12</td>
      <td>Poprawnych bloków: 4/12</td>
    </tr>
    <tr>
      <td>Usunięcie 1 B w bloku 5</td>
      <td align="center">✓</td>
      <td align="center">5–11</td>
      <td>Poprawnych bloków: 4/11</td>
    </tr>
    <tr>
      <td>Wstawienie 1 bloku przed 6</td>
      <td align="center">✓</td>
      <td align="center">6–13</td>
      <td>Poprawnych bloków: 5/13</td>
    </tr>
    <tr>
      <td>Usunięcie bloku 6</td>
      <td align="center">✓</td>
      <td align="center">6–11</td>
      <td>Poprawnych bloków: 5/11</td>
    </tr>
  </tbody>
</table>

![Mapa propagacji przekłamanego bitu szyfrogramu](figury/bledy_2_8_bajty.png)

**Wniosek — pytania 2.8 i 2.9:** 
ECB uszkadza wyłącznie odszyfrowanie tego samego bloku; 
CBC uszkadza cały blok i odwraca odpowiadający bit w następnym. 
W pełnoblokowym CFB bit zmienia się w bieżącym bloku, a cały następny blok odszyfrowuje się błędnie. 
OFB zmienia tylko odpowiedni bit. 

### 2.6. Rozpoznawanie trybu pracy i długości bloku na podstawie kryptogramu

#### Kryptogram a

- **Blok 8 B:** 2 różne bloki spośród 14, powtarzające się naprzemiennie.
- **Blok 16 B:** 1 różny blok spośród 7, czyli wszystkie bloki są identyczne.

**Interpretacja:** Regularne powtarzanie tego samego 16-bajtowego fragmentu silnie sugeruje zastosowanie trybu **ECB**. Wynik jest zgodny z szyfrowaniem tekstu jawnego zawierającego powtarzające się bloki. Możliwy jest szyfr o bloku 128-bitowym, ale nie można wykluczyć także bloku 64-bitowego, ponieważ powtarzać może się para takich bloków.

#### Kryptogram b

- **Blok 8 B:** 4 różne bloki spośród 20.
- **Blok 16 B:** 2 różne bloki spośród 10.

**Interpretacja:** Szyfrogram zawiera powtarzający się wzorzec o okresie 32 bajtów. Podobnie jak w przypadku kryptogramu `a`, wskazuje to na możliwość wykorzystania trybu **ECB**, tym razem dla tekstu zawierającego dwa naprzemiennie powtarzane bloki 16-bajtowe. Długość bloku 128 bitów jest możliwa, ale sama okresowość nie pozwala jej jednoznacznie potwierdzić.

#### Kryptogram c

W odróżnieniu od poprzednich przykładów kryptogram `c` nie wykazuje widocznych, regularnych powtórzeń.

Dodatkowo ciąg podany w instrukcji zawiera **223 cyfry szesnastkowe**, czyli nieparzystą liczbę znaków. Ponieważ każdy bajt zapisuje się za pomocą dwóch cyfr hex, zapis jest niekompletny i nie pozwala jednoznacznie odtworzyć całego szyfrogramu.

**Interpretacja:** Brak widocznej okresowości jest zgodny z działaniem trybów CBC, CFB lub OFB, które zwykle maskują powtarzalną strukturę tekstu jawnego. Nie pozwala to jednak wykluczyć ECB, ponieważ przy niepowtarzających się blokach tekstu jawnego również ten tryb może generować niepowtarzający się szyfrogram.

Ze względu na niekompletny zapis oraz brak dodatkowych informacji nie można wiarygodnie określić ani trybu pracy, ani długości bloku.

#### Zestawienie wyników

| Kryptogram | Zaobserwowana struktura | Sugerowany tryb | Długość bloku |
| :-- | :-- | :-- | :-- |
| **a** | Jeden powtarzający się blok 16 B | ECB | 128 lub 64 bity |
| **b** | Dwa naprzemienne bloki po 16 B | ECB | 128 lub 64 bity |
| **c** | Brak widocznych powtórzeń; niekompletny zapis | Nieustalony | Nieustalona |

**Wniosek:** Analiza powtarzalności bloków pozwala wskazać ECB jako najbardziej prawdopodobny tryb dla kryptogramów `a` i `b`. Nie umożliwia jednak jednoznacznego określenia długości bloku ani identyfikacji algorytmu. W przypadku kryptogramu `c` nie można wyciągnąć równie konkretnych wniosków ze względu na brak regularnych powtórzeń oraz niekompletny zapis danych.

### 2.10. Zastosowania ECB i CBC

ECB można rozważać wyłącznie dla pojedynczych, niezależnych bloków, gdy ujawnienie ich powtórzeń jest akceptowalne; nie jest odpowiedni do plików. CBC ukrywa powtarzalne bloki przy świeżym, nieprzewidywalnym IV i właściwym dopełnieniu, ale sam nie zapewnia integralności i wymaga zabezpieczeń przed atakami na padding.

### 2.11. Równoległość szyfrowania i deszyfrowania

| Tryb | Szyfrowanie bloków równoległe | Deszyfrowanie bloków równoległe | Uwagi |
| :-- | :-- | :-- | :-- |
| ECB | TAK | TAK | Bloki niezależne |
| CBC | NIE | TAK | Każdy blok TT jest znany; do deszyfrowania potrzebny poprzedni blok TT |
| CFB (pełny blok) | NIE | TAK | Przy deszyfrowaniu wejście AES = poprzedni blok TT |
| OFB | NIE (generacja strumienia) | NIE (generacja strumienia) | Kolejne stany zależne od poprzednich; XOR można równoleglić po wytworzeniu strumienia |