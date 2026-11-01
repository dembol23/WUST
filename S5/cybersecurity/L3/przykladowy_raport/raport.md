# Cyberbezpieczeństwo — Laboratorium nr 4

**Asymetryczne algorytmy szyfrowania — RSA bez OAEP (wariant dydaktyczny)**

*Data wygenerowania: 2026-10-28*

## Metodyka

W doświadczeniach użyto **podręcznikowego RSA bez losowego dopełnienia**, dla modułów 512, 1024 i 2048 bitów. Porównano trzy typy tekstów jawnych, entropię Shannona, autokorelację, czas szyfrowania/deszyfrowania oraz reakcje na modyfikacje szyfrogramów. Szyfrem symetrycznym użytym do porównania czasów jest AES-256-GCM.

**Ważne ograniczenie:** RSA bez OAEP i bez innego bezpiecznego kodowania **nie zapewnia bezpiecznego szyfrowania**. To wyłącznie ilustracja matematycznych własności RSA, a nie rozwiązanie do ochrony prawdziwych plików.

### Dane i sposób dzielenia na bloki

| Rodzaj TJ | Fragment |
| :-- | --: |
| jednorodny | `AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA…` |
| średnio zróżnicowany | `abcd testabcd testabcd testabcd testabcd testabcd testa…` |
| zróżnicowany | `deserunt dolor enim eiusmod occaecat sunt, sit adipisci…` |

Każdy tekst użyty przy statystykach ma **1200 bajtów**. Ziarno generatora tekstów wynosi `42`. Klucze RSA są generowane losowo przez system, więc wartości szyfrogramów i entropie mogą się zmieniać między uruchomieniami. Przy **tym samym kluczu i tym samym bloku TJ** szyfrogram jest jednak zawsze identyczny.

Szyfrowanie pojedynczego bloku ma postać `c = m^e mod n`, a deszyfrowanie `m = c^d mod n`. Aby jednoznacznie odzyskać długość danych (również początkowe bajty `00`), przed każdym fragmentem dodano **jeden bajt znacznika `01`**. Nie jest to bezpieczne dopełnienie: nie zapewnia losowości ani integralności. Fragment TJ może mieć maksymalnie **62, 126 lub 254 B**, a każdy blok TT ma odpowiednio **64, 128 lub 256 B**. Szyfrowanie jest deterministyczne i nie ukrywa powtórzeń pełnych bloków.

Klucze RSA-512 i RSA-1024 są zbyt krótkie do współczesnej ochrony. Klucze 1024/2048 generuje biblioteka `cryptography`, a 512-bitowe parametry generuje demonstracyjny kod. **Same operacje surowego RSA** są wykonywane w Pythonie za pomocą potęgowania modularnego i CRT, zatem porównanie czasów RSA i AES obejmuje także różnicę implementacji (Python kontra natywny backend AES).

**Miary:** `H = −Σ p(x) log₂ p(x)` [bit/bajt]; autokorelacja to korelacja Pearsona bajtów oddalonych o 1–300 pozycji. Dla jednorodnego TJ współczynnik Pearsona jest niezdefiniowany. Liczba unikalnych bloków pokazuje liczbę różnych pełnych fragmentów TT.

### Odtwarzalność

```bash
lab4 --seed 42 --text-length 1200 --max-lag 300 --benchmark-sample-kib 32 --benchmark-repeats 2 --output raport
```

Generator tworzy `raport.md`, `wyniki.json`, folder `figury/` oraz samodzielny `sprawozdanie.html` z osadzonymi obrazami. Ten ostatni plik można przesłać bez folderu PNG.

## 1. Algorytm RSA

### 1.1. Demonstracja działania

Wybrano `p=61`, `q=53`, `n=3233`, `φ(n)=3120`, `e=17`, `d=2753`. Wiadomość `M=65` przechodzi w szyfrogram `C=2790`, a odszyfrowanie zwraca `M=65`.

### 1.2. Wygenerowane klucze

| Klucz | Moduł [B] | Maks. TJ/blok [B] | Wykładnik e | Fragment n (hex) |
| :-- | --: | --: | --: | --: |
| RSA-512 | 64 | 62 | 65537 | `9f0b0d37c0545b74…` |
| RSA-1024 | 128 | 126 | 65537 | `c1de57bf61ac6462…` |
| RSA-2048 | 256 | 254 | 65537 | `c92b6e4e21a84b68…` |

W raporcie podano wyłącznie parametry publiczne. Klucz prywatny nie jest publikowany.

### 1.3. Entropia i autokorelacja TJ oraz TT

<table>
<thead><tr><th>Rodzaj TJ</th><th>RSA</th><th>H(TJ)</th><th>H(TT)</th><th>TJ [B]</th><th>TT [B]</th><th>Unikalne bloki TT</th></tr></thead>
<tbody>

<tr><td rowspan="3"><strong>jednorodny</strong></td><td>RSA-512</td><td align="right">0.000</td><td align="right">5.905</td><td align="right">1200</td><td align="right">1280</td><td align="right">2/20</td></tr>

<tr><td>RSA-1024</td><td align="right">0.000</td><td align="right">6.890</td><td align="right">1200</td><td align="right">1280</td><td align="right">2/10</td></tr>

<tr><td>RSA-2048</td><td align="right">0.000</td><td align="right">7.461</td><td align="right">1200</td><td align="right">1280</td><td align="right">2/5</td></tr>

<tr><td rowspan="3"><strong>średnio zróżnicowany</strong></td><td>RSA-512</td><td align="right">2.948</td><td align="right">7.698</td><td align="right">1200</td><td align="right">1280</td><td align="right">10/20</td></tr>

<tr><td>RSA-1024</td><td align="right">2.948</td><td align="right">6.892</td><td align="right">1200</td><td align="right">1280</td><td align="right">2/10</td></tr>

<tr><td>RSA-2048</td><td align="right">2.948</td><td align="right">7.832</td><td align="right">1200</td><td align="right">1280</td><td align="right">5/5</td></tr>

<tr><td rowspan="3"><strong>zróżnicowany</strong></td><td>RSA-512</td><td align="right">4.089</td><td align="right">7.877</td><td align="right">1200</td><td align="right">1280</td><td align="right">20/20</td></tr>

<tr><td>RSA-1024</td><td align="right">4.089</td><td align="right">7.835</td><td align="right">1200</td><td align="right">1280</td><td align="right">10/10</td></tr>

<tr><td>RSA-2048</td><td align="right">4.089</td><td align="right">7.861</td><td align="right">1200</td><td align="right">1280</td><td align="right">5/5</td></tr>

</tbody></table>

Pierwsze **32 bajty TT** (dla jednorodnego TJ):

| Klucz | Hex |
| :-- | --: |
| RSA-512 | `73f4bb4e4ee814f6242ea4eb8c75a227dc8ea7fdf472d48fbe48c40929434a62` |
| RSA-1024 | `66d4d09f9518bc246e9d5a5d7c62a8760ae79aca142b416e1d85571a3f1af44b` |
| RSA-2048 | `7aac3afeb642e61cce4eafd0c3ac52016d89052e54a0cce466f08bae4b3a4fa1` |

**Sprawdzenie determinizmu:** ten sam fragment TJ zaszyfrowany dwukrotnie tym samym kluczem daje **identyczny szyfrogram**. Przykład RSA-2048:

- TJ: `41414141414141414141414141414141`

- TT próba 1: `24245a5cd8300d62ba322fcc2f8fe94a65652815c281e7b45b0218ba3260e3e1`

- TT próba 2: `24245a5cd8300d62ba322fcc2f8fe94a65652815c281e7b45b0218ba3260e3e1`

#### Tekst jednorodny

![Rys. 1. Histogramy TJ i TT dla RSA — jednorodny](figury/histogramy_1_jednorodny.png)

*Rys. 1. Histogramy TJ i TT dla RSA — jednorodny*

![Rys. 2. Autokorelacja TJ i TT — jednorodny](figury/autokorelacja_1_jednorodny.png)

*Rys. 2. Autokorelacja TJ i TT — jednorodny*

**Obserwacja:** identyczne bloki TJ mają identyczne kryptogramy. Dlatego w TT widoczne są powtarzające się bloki, a empiryczna entropia bajtowa może być mniejsza, szczególnie przy krótkim module. Wysoka entropia pojedynczego powtarzanego bloku nie oznacza bezpieczeństwa.

#### Tekst średnio zróżnicowany

![Rys. 3. Histogramy TJ i TT dla RSA — średnio zróżnicowany](figury/histogramy_2_srednio_zroznicowany.png)

*Rys. 3. Histogramy TJ i TT dla RSA — średnio zróżnicowany*

![Rys. 4. Autokorelacja TJ i TT — średnio zróżnicowany](figury/autokorelacja_2_srednio_zroznicowany.png)

*Rys. 4. Autokorelacja TJ i TT — średnio zróżnicowany*

**Obserwacja:** okresowość w TJ może przenosić się na powtarzalność całych bloków TT, jeśli granice bloków pokrywają się z okresem danych. Autokorelacja bajtowa i liczba unikalnych bloków pozwalają oceniać różne aspekty takiej struktury.

#### Tekst zróżnicowany

![Rys. 5. Histogramy TJ i TT dla RSA — zróżnicowany](figury/histogramy_3_zroznicowany.png)

*Rys. 5. Histogramy TJ i TT dla RSA — zróżnicowany*

![Rys. 6. Autokorelacja TJ i TT — zróżnicowany](figury/autokorelacja_3_zroznicowany.png)

*Rys. 6. Autokorelacja TJ i TT — zróżnicowany*

**Obserwacja:** zróżnicowany TJ zawiera mniej powtarzających się fragmentów; szyfrogram zwykle ma więcej unikalnych bloków. Sama entropia nie jest miarą odporności RSA na ataki.

### Odpowiedzi 1.7–1.9

**1.7. Czy długość klucza wpływa na entropię TT?** Dla jednorodnego TJ entropie RSA-512/1024/2048 wyniosły odpowiednio 5.905, 6.890, 7.461 bit/B. Przy surowym RSA wynik zależy między innymi od liczby powtórzonych bloków, długości bloku i skończonej próbki. Nie oznacza to, że sama entropia pozwala ocenić bezpieczeństwo klucza.

**1.8. Czy długość klucza wpływa na autokorelację TT?** Sprawdzono maksymalną wartość bezwzględną współczynnika korelacji na wybranym zakresie opóźnień:

| TJ | RSA-512 max |r| | RSA-1024 max |r| | RSA-2048 max |r| |
| :-- | --: | --: | --: |
| jednorodny | 0.944 | 0.882 | 0.752 |
| średnio zróżnicowany | 0.151 | 0.876 | 0.083 |
| zróżnicowany | 0.088 | 0.088 | 0.084 |

Przy surowym RSA warto oglądać szczególnie opóźnienia odpowiadające wielokrotnościom **64, 128 i 256 bajtów**, gdyż mogą pojawić się cykliczne powtórzenia bloków szyfrogramu. Współczynnik Pearsona nie jest równoważny z testem identyczności całych bloków.

**1.9. Czy H(TT) zależy od H(TJ)?** Dla RSA-2048 porównanie H(TJ) → H(TT) daje: 0.000 → 7.461, 2.948 → 7.832, 4.089 → 7.861 bit/B. Przy tekście jednorodnym powtarzanie identycznych bloków może obniżyć H(TT), ale **to zależność pośrednia**; wynik zależy od podziału TJ na bloki i danych w obrębie pojedynczego bloku. Samo RSA bez OAEP jest deterministyczne.

### 1.4 i 1.5. Czas szyfrowania RSA i AES-256-GCM

**UWAGA: SZACUNKI, NIE POMIARY 1/2/5 MiB.** Zmierzono jedynie próbkę 32 KiB, a wyniki przeskalowano liniowo. Do oddania pomiarów dużych plików należy wykonać `lab4 --full-benchmark --output raport`.

**Uczciwe porównanie implementacji:** surowe RSA jest liczone w Pythonie (CRT), natomiast AES-GCM wykorzystuje zoptymalizowaną bibliotekę kryptograficzną. Uzyskane różnice odzwierciedlają również implementacje, nie są wyłącznie porównaniem abstrakcyjnych algorytmów.

| Plik [MiB] | Algorytm | Szyfr. [s] | Deszyfr. [s] | Wynik |
| :-- | --: | --: | --: | --: |
| 1 | RSA-512 | 0.2990 | 3.2735 | szacunek |
| 1 | RSA-1024 | 0.3594 | 8.6828 | szacunek |
| 1 | RSA-2048 | 0.6062 | 25.0481 | szacunek |
| 1 | AES-256-GCM | 0.0064 | 0.0003 | szacunek |
| 2 | RSA-512 | 0.5980 | 6.5470 | szacunek |
| 2 | RSA-1024 | 0.7187 | 17.3655 | szacunek |
| 2 | RSA-2048 | 1.2124 | 50.0962 | szacunek |
| 2 | AES-256-GCM | 0.0128 | 0.0007 | szacunek |
| 5 | RSA-512 | 1.4951 | 16.3674 | szacunek |
| 5 | RSA-1024 | 1.7969 | 43.4139 | szacunek |
| 5 | RSA-2048 | 3.0310 | 125.2405 | szacunek |
| 5 | AES-256-GCM | 0.0320 | 0.0017 | szacunek |

![Rys. 7. Czasy RSA i AES dla 1, 2 i 5 MiB (oś pionowa logarytmiczna)](figury/porownanie_czasow.png)

*Rys. 7. Czasy RSA i AES dla 1, 2 i 5 MiB (oś pionowa logarytmiczna)*

**Wnioski 1.10 i 1.11:** czas rośnie wraz z liczbą bloków RSA. Do szyfrowania dużych plików nadają się szyfry symetryczne, np. AES, a kryptografia asymetryczna powinna służyć głównie do zabezpieczania kluczy sesyjnych.

### 1.6. Uszkadzanie szyfrogramu

Wykorzystano **po 9 bloków** na klucz, dzięki czemu granice bloków są łatwe do pokazania. Długości TJ wynoszą dla RSA-512/1024/2048 odpowiednio 558, 1134, 2286 B. W trzecim bloku zmieniono 1 bajt, usunięto 1 B, usunięto 32 B albo cały blok szyfrogramu (odpowiednio **64 / 128 / 256 B TT**).

**Uwaga do statusów:** „zgodny” lub „zniekształcony” określono poprzez **porównanie z oryginalnym TJ** w programie badawczym. Samo surowe RSA nie wykrywa podmiany jednego bajtu i nie weryfikuje integralności szyfrogramu. „Niepełny” oznacza za krótki końcowy blok TT.

<table>
<thead><tr><th>Klucz</th><th>Modyfikacja TT</th><th>Zgodne bloki</th><th>Zniekształcone / niepełne</th><th>Wynik całości</th></tr></thead><tbody>

<tr><td rowspan="4"><strong>RSA-512</strong></td><td>zamiana 1 B</td><td align="right">8</td><td align="right">1</td><td>odszyfrowano, ale TJ niezgodny</td></tr>

<tr><td>usunięcie 1 B</td><td align="right">2</td><td align="right">7</td><td>odrzucono (niepełna długość TT)</td></tr>

<tr><td>usunięcie 32 B</td><td align="right">2</td><td align="right">7</td><td>odrzucono (niepełna długość TT)</td></tr>

<tr><td>usunięcie 1 bloku RSA</td><td align="right">8</td><td align="right">0</td><td>odszyfrowano, ale TJ niezgodny</td></tr>

<tr><td rowspan="4"><strong>RSA-1024</strong></td><td>zamiana 1 B</td><td align="right">8</td><td align="right">1</td><td>odszyfrowano, ale TJ niezgodny</td></tr>

<tr><td>usunięcie 1 B</td><td align="right">2</td><td align="right">7</td><td>odrzucono (niepełna długość TT)</td></tr>

<tr><td>usunięcie 32 B</td><td align="right">2</td><td align="right">7</td><td>odrzucono (niepełna długość TT)</td></tr>

<tr><td>usunięcie 1 bloku RSA</td><td align="right">8</td><td align="right">0</td><td>odszyfrowano, ale TJ niezgodny</td></tr>

<tr><td rowspan="4"><strong>RSA-2048</strong></td><td>zamiana 1 B</td><td align="right">8</td><td align="right">1</td><td>odszyfrowano, ale TJ niezgodny</td></tr>

<tr><td>usunięcie 1 B</td><td align="right">2</td><td align="right">7</td><td>odrzucono (niepełna długość TT)</td></tr>

<tr><td>usunięcie 32 B</td><td align="right">2</td><td align="right">7</td><td>odrzucono (niepełna długość TT)</td></tr>

<tr><td>usunięcie 1 bloku RSA</td><td align="right">8</td><td align="right">0</td><td>odszyfrowano, ale TJ niezgodny</td></tr>

</tbody></table>

![Rys. 8. Zgodne i uszkodzone bloki tekstu (ocena przez porównanie z oryginałem)](figury/uszkodzenia_rsa.png)

*Rys. 8. Zgodne i uszkodzone bloki tekstu (ocena przez porównanie z oryginałem)*

**Przykład luki po usunięciu pełnego bloku:**

- RSA-512: ` Lorem ipsum dolor s[UTRACONO 62 B]a i symetryczna - te`

- RSA-1024: `amet, consectetur ad[UTRACONO 126 B]grafia asymetryczna `

- RSA-2048: `a asymetryczna i sym[UTRACONO 254 B] consectetur adipisc`

Jeden usunięty blok TT odpowiada w tych próbkach utracie **62 / 126 / 254 B TJ**. Ponieważ każdy test ma dziewięć bloków, utrata wynosi 1/9 TJ (około 11,1%).

**Wnioski 1.12 i 1.13:** zmiana bajtu wewnątrz jednego bloku najczęściej zniekształca odtworzony fragment bez zgłoszenia błędu kryptograficznego. Usunięcie niepełnej liczby bloków przesuwa granice dalszych fragmentów. Usunięcie całego bloku zachowuje możliwość odzyskania pozostałych fragmentów w tym formacie, ale utracone dane nie wracają.

### 1.14 i 1.15. Zalety, wady i zastosowania

RSA korzysta z klucza publicznego i prywatnego, co upraszcza zabezpieczanie niewielkich sekretów. Jest znacznie wolniejszy i ma większy narzut danych od AES. **Do prawdziwych zastosowań NIE używa się surowego RSA bez OAEP.** RSA-OAEP jest przykładem bezpieczniejszego kodowania do szyfrowania krótkich sekretów, a RSA-PSS służy do podpisów cyfrowych. W nowoczesnym TLS uzgadnianie klucza odbywa się zwykle poprzez (EC)DHE.

AES-GCM szyfruje duże pliki oraz transmisje i zapewnia uwierzytelnienie, ale strony muszą wcześniej uzgodnić klucz i stosować unikalne nonce. W praktyce stosuje się **szyfrowanie hybrydowe**: klucz publiczny do zabezpieczenia klucza sesyjnego, szyfr symetryczny do ochrony zawartości. Szyfry symetryczne stosuje się także do dysków i kopii zapasowych.

Skalowalność: przy `n` stronach zwykle wystarcza po jednej parze kluczy publiczny/prywatny na stronę, natomiast osobne klucze wspólne dla każdej pary wymagają `n(n−1)/2` kluczy. To uproszczony model.

### Źródła

- Instrukcja LAB4: *Asymetryczne algorytmy szyfrowania* (01.10.2024).

- Własne wyniki z programu `lab4`; szczegóły w `wyniki.json`.
