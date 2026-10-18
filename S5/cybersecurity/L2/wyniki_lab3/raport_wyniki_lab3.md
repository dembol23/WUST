# Wyniki eksperymentów – Laboratorium nr 3 (algorytmy blokowe)

Ziarno generatora: 42. Długość TJ: 1200 B. Biblioteka: PyCryptodome; tryby zaimplementowane ręcznie (zgodność z biblioteką sprawdzona testem).


## Zadanie 1.1 – entropia tekstu jawnego (TJ) i tajnego (TT)

Długość każdego TJ: 1200 znaków (bajtów). Entropia liczona na bajtach (0–8 bit/bajt). Szyfrogram ma długość 1200–1216 B; dla ECB/CBC dodano dopełnienie PKCS#7.

Wartość odniesienia: losowe bajty tej samej długości mają H = 7.840 ± 0.014 bit/bajt (nie 8,000 – próbka jest skończona), a χ² ≈ 255 ± 23.

| Algorytm | Tekst | H(TJ) | H(TT) ECB | H(TT) CBC | H(TT) CTR | χ² (CBC) | Różne bloki ECB |
|---|---|---|---|---|---|---|---|
| AES-128 | jednorodny | 0.000 | 3.974 | 7.843 | 7.840 | 245 | 2/76 |
| AES-128 | średnio zróżnicowany | 3.765 | 7.129 | 7.853 | 7.835 | 230 | 16/76 |
| AES-128 | zróżnicowany | 4.110 | 7.846 | 7.835 | 7.861 | 275 | 76/76 |
| AES-256 | jednorodny | 0.000 | 3.971 | 7.836 | 7.854 | 261 | 2/76 |
| AES-256 | średnio zróżnicowany | 3.765 | 7.195 | 7.847 | 7.856 | 232 | 16/76 |
| AES-256 | zróżnicowany | 4.110 | 7.841 | 7.876 | 7.855 | 202 | 76/76 |
| DES-64 | jednorodny | 0.000 | 2.809 | 7.825 | 7.844 | 271 | 2/151 |
| DES-64 | średnio zróżnicowany | 3.765 | 6.543 | 7.863 | 7.859 | 219 | 16/151 |
| DES-64 | zróżnicowany | 4.110 | 7.838 | 7.862 | 7.818 | 224 | 149/151 |
| 3DES-192 | jednorodny | 0.000 | 3.057 | 7.834 | 7.853 | 253 | 2/151 |
| 3DES-192 | średnio zróżnicowany | 3.765 | 6.491 | 7.840 | 7.831 | 255 | 16/151 |
| 3DES-192 | zróżnicowany | 4.110 | 7.829 | 7.816 | 7.845 | 301 | 149/151 |
| Blowfish-128 | jednorodny | 0.000 | 3.050 | 7.857 | 7.838 | 218 | 2/151 |
| Blowfish-128 | średnio zróżnicowany | 3.765 | 6.517 | 7.847 | 7.813 | 238 | 16/151 |
| Blowfish-128 | zróżnicowany | 4.110 | 7.834 | 7.797 | 7.836 | 317 | 149/151 |
| CAST5-128 | jednorodny | 0.000 | 3.057 | 7.835 | 7.822 | 263 | 2/151 |
| CAST5-128 | średnio zróżnicowany | 3.765 | 6.508 | 7.828 | 7.831 | 279 | 16/151 |
| CAST5-128 | zróżnicowany | 4.110 | 7.837 | 7.831 | 7.840 | 293 | 149/151 |

Klucze i IV użyte w tym eksperymencie (ziarno generatora decyduje o ich wartości):

| Algorytm | Klucz (hex) | IV (hex) |
|---|---|---|
| AES-128 | 9d79b1a37f31801cd11a6706fb40d6bd | 57526846903bb13ede562439e9c1b823 |
| AES-256 | a96089bca71f3d1a6d2d3cadb3669cbd50e165e434249d8b829f411669842a97 | 9911036cf3e822086ecaa0075a69fc17 |
| DES-64 | 8ba8f83718aa8f3b | d1f65e8144e61d9a |
| 3DES-192 | b30ecb07a7c1ad8f2907e632b00e4cb689d35ea78c088ab3 | f648818ba4a6656b |
| Blowfish-128 | e0cb6e382a5dff72ac1dda9690813747 | 8bd536cf4b778ade |
| CAST5-128 | 1fe7a9010b3341c2bd2b4acec46edf28 | 7a43b9b21175306c |

![Histogramy bajtów: TJ oraz TT (AES-128, ECB i CBC)](1_1_histogramy_AES-128.png)
*Histogramy bajtów: TJ oraz TT (AES-128, ECB i CBC)*

![Histogramy bajtów: TJ oraz TT (DES-64, ECB i CBC)](1_1_histogramy_DES-64.png)
*Histogramy bajtów: TJ oraz TT (DES-64, ECB i CBC)*


### Zadanie 1.1 (uzupełnienie) – entropia TT a długość tekstu

| Długość [B] | CBC, TJ jednorodny | CBC, TJ zróżnicowany | ECB, TJ jednorodny | losowe bajty |
|---|---|---|---|---|
| 100 | 6.287 | 6.497 | 4.518 | 6.286 |
| 300 | 7.370 | 7.334 | 4.297 | 7.292 |
| 1000 | 7.811 | 7.816 | 4.118 | 7.803 |
| 3000 | 7.950 | 7.942 | 4.048 | 7.938 |
| 10000 | 7.986 | 7.979 | 4.016 | 7.982 |
| 100000 | 7.998 | 7.998 | 4.002 | 7.998 |

![Entropia TT w funkcji długości tekstu (AES-128)](1_1_zbieznosc.png)
*Entropia TT w funkcji długości tekstu (AES-128)*

Dla krótkich tekstów entropia nawet idealnie losowych danych jest zaniżona (max ≈ log2 N bitów); wartość 8 bit/bajt osiąga się dopiero dla długich danych. Dlatego entropię TT należy porównywać z wartością odniesienia dla losowych bajtów tej samej długości.


### Zadanie 1.5 – porównanie z szyframi klasycznymi (ten sam tekst)

| Szyfr | H [bit/znak] | Liczba różnych symboli |
|---|---|---|
| Tekst jawny (litery A–Z) | 3.964 | 21 |
| Cezar k=3 | 3.964 | 21 |
| Vigenère (klucz KRYPTON) | 4.618 | 26 |
| AES-128-CBC (bajty) | 7.824 | 253 |
| Losowe bajty (ta sama dł.) | 7.840 | 256 |


## Zadania 1.2, 1.6, 1.8 – długość i wartość klucza a entropia TT

Dla każdej pary (algorytm, długość klucza) wykonano 100 szyfrowań tego samego TJ (CBC, 1200 B) różnymi losowymi kluczami i IV. Odniesienie (losowe bajty): 7.8401 ± 0.0136. Kolumna z = (średnia − odniesienie)/σ_odniesienia.

| Algorytm | Klucz [bit] | Średnie H | σ | min | max | z | Uwagi |
|---|---|---|---|---|---|---|---|
| AES | 128 | 7.8405 | 0.0146 | 7.807 | 7.878 | +0.04 |  |
| AES | 192 | 7.8429 | 0.0152 | 7.807 | 7.878 | +0.21 |  |
| AES | 256 | 7.8409 | 0.0141 | 7.794 | 7.868 | +0.06 |  |
| DES | 64 (efekt. 56) | 7.8370 | 0.0161 | 7.787 | 7.863 | -0.23 | efektywnie 56 bit (8 B z bitami parzystości) |
| 3DES | 128 | 7.8401 | 0.0146 | 7.802 | 7.873 | +0.00 | efektywnie 112 bit |
| 3DES | 192 | 7.8408 | 0.0157 | 7.802 | 7.875 | +0.05 |  |
| Blowfish | 40 | 7.8412 | 0.0138 | 7.791 | 7.878 | +0.08 |  |
| Blowfish | 64 | 7.8398 | 0.0146 | 7.807 | 7.874 | -0.02 |  |
| Blowfish | 128 | 7.8407 | 0.0140 | 7.803 | 7.870 | +0.05 |  |
| Blowfish | 256 | 7.8388 | 0.0147 | 7.778 | 7.867 | -0.09 |  |
| Blowfish | 448 | 7.8404 | 0.0132 | 7.811 | 7.881 | +0.03 |  |
| CAST5 | 40 | 7.8407 | 0.0131 | 7.814 | 7.875 | +0.05 |  |
| CAST5 | 80 | 7.8385 | 0.0140 | 7.796 | 7.876 | -0.11 |  |
| CAST5 | 128 | 7.8402 | 0.0112 | 7.813 | 7.868 | +0.01 |  |

![Entropia TT dla różnych algorytmów i długości klucza (średnia ± σ)](1_2_dlugosc_klucza.png)
*Entropia TT dla różnych algorytmów i długości klucza (średnia ± σ)*


### Wartość klucza (1.8): klucze „specjalne” i zmiana jednego bitu klucza

| Algorytm | Klucz | Klucz (hex) | H(TT) CBC | χ² |
|---|---|---|---|---|
| AES-128 | same zera | 00000000000000000000000000000000 | 7.8192 | 285 |
| AES-128 | same 0xFF | ffffffffffffffffffffffffffffffff | 7.8416 | 252 |
| AES-128 | ASCII 'AAAA…' | 41414141414141414141414141414141 | 7.8565 | 238 |
| AES-128 | 0,1,2,…,15 | 000102030405060708090a0b0c0d0e0f | 7.8102 | 304 |
| AES-128 | losowy | f44649aa795f9054a666edc973d65cdc | 7.8481 | 253 |
| DES | słaby 0101…01 [E(E(x)) = x] | 0101010101010101 | 7.8532 | 233 |
| DES | słaby FEFE…FE [E(E(x)) = x] | fefefefefefefefe | 7.8563 | 227 |
| DES | słaby E0E0E0E0F1F1F1F1 [E(E(x)) = x] | e0e0e0e0f1f1f1f1 | 7.8308 | 281 |
| DES | słaby 1F1F1F1F0E0E0E0E [E(E(x)) = x] | 1f1f1f1f0e0e0e0e | 7.8382 | 259 |
| DES | losowy [E(E(x)) ≠ x] | a138e5e1ff8a2353 | 7.8232 | 279 |

Zmiana jednego bitu klucza AES-128: H(TT) = 7.8413 → 7.8604, ale 50.2% bitów szyfrogramu się różni (efekt lawinowy). Entropia (statystyka rozkładu bajtów) nie widzi różnicy, choć szyfrogramy są zupełnie inne.


## Zadania 2.1–2.4, 2.7 – tryby pracy, tekst o strukturze okresowej

Algorytm: AES-128; klucz 61a6b92bd5044248a8d097c483dc3e59; IV/nonce 5998bc9a4d1d1e93a5e49c2042fd0882. Teksty jawne po 1600 B (zapis plików w folderze dane/).

| Tekst jawny | Tryb | H(TJ) | H(TT) | Różne bloki 16 B / wszystkie | Początek TT (hex) |
|---|---|---|---|---|---|
| 'A' (okres 1 B) | ECB | 0.000 | 3.956 | 2/101 | f11b9bc3bd0084ae8ca40309f4caca10f11b9bc3bd0084ae |
| 'A' (okres 1 B) | CBC | 0.000 | 7.883 | 101/101 | 43bcba760ce7e7eae38be94c249f91b765363635c28fd9ec |
| 'A' (okres 1 B) | CFB (segment = pelny blok) | 0.000 | 7.879 | 100/100 | 509cf3570e7ca9b5408c279190f29f2d79271a972fcad75b |
| 'A' (okres 1 B) | CFB-8 (segment 8 bitow, jak w OpenSSL/PHP) | 0.000 | 7.874 | 100/100 | 507eb4b9b1b602e948408acfd052a620e338d9602c8d384d |
| 'A' (okres 1 B) | OFB | 0.000 | 7.862 | 100/100 | 509cf3570e7ca9b5408c279190f29f2d9d01fbcc95d4de52 |
| 'A' (okres 1 B) | CTR | 0.000 | 7.886 | 100/100 | 509cf3570e7ca9b5408c279190f29f2d897ba93b7d40ac3e |
| 'abcd' (okres 4 B) | ECB | 2.000 | 4.075 | 2/101 | 3a9ee9534ca230a1137fe4b070b7ea8b3a9ee9534ca230a1 |
| 'abcd' (okres 4 B) | CBC | 2.000 | 7.872 | 101/101 | c25ff21b042eba9c314c617e496992941d1d82d8fe6485b2 |
| 'abcd' (okres 4 B) | CFB (segment = pelny blok) | 2.000 | 7.900 | 100/100 | 70bfd1722e5f8b9060af05b4b0d1bd08f62f637fc6f1a09d |
| 'abcd' (okres 4 B) | CFB-8 (segment 8 bitow, jak w OpenSSL/PHP) | 2.000 | 7.878 | 100/100 | 70b6a225d5085287bbf8169525f95046993f88364c322a12 |
| 'abcd' (okres 4 B) | OFB | 2.000 | 7.890 | 100/100 | 70bfd1722e5f8b9060af05b4b0d1bd08bd22d9e9b5f7fc77 |
| 'abcd' (okres 4 B) | CTR | 2.000 | 7.872 | 100/100 | 70bfd1722e5f8b9060af05b4b0d1bd08a9588b1e5d638e1b |
| '0123456789abcdef' (okres 16 B) | ECB | 4.000 | 4.070 | 2/101 | c09468c86385b2a078f517a4ea5eb14ec09468c86385b2a0 |
| '0123456789abcdef' (okres 16 B) | CBC | 4.000 | 7.881 | 101/101 | 8c33a7f3faa3183c180c08a2e862431f252e4bba16d3c624 |
| '0123456789abcdef' (okres 16 B) | CFB (segment = pelny blok) | 4.000 | 7.883 | 100/100 | 21ec80257b08dec339f407b2b2d7bb0a236f6f878738ba70 |
| '0123456789abcdef' (okres 16 B) | CFB-8 (segment 8 bitow, jak w OpenSSL/PHP) | 4.000 | 7.891 | 100/100 | 211013ae63537818ff7c2ea4f36525e8cceba008fdba9bb6 |
| '0123456789abcdef' (okres 16 B) | OFB | 4.000 | 7.890 | 100/100 | 21ec80257b08dec339f407b2b2d7bb0aec7188bee0a0a924 |
| '0123456789abcdef' (okres 16 B) | CTR | 4.000 | 7.891 | 100/100 | 21ec80257b08dec339f407b2b2d7bb0af80bda490834db48 |
| 'abcde' (okres 5 B, nie dzieli bloku) | ECB | 2.322 | 6.020 | 6/101 | 55636d8f37f10bda2e7268f2cce64c6244951e854915b663 |
| 'abcde' (okres 5 B, nie dzieli bloku) | CBC | 2.322 | 7.888 | 101/101 | 8a0c0c2003b4918999fef2f8680c91ca78ab0f8898422b36 |
| 'abcde' (okres 5 B, nie dzieli bloku) | CFB (segment = pelny blok) | 2.322 | 7.876 | 100/100 | 70bfd1722a5c8a9765a807b2b2d7bb0dca6d6b81e624e565 |
| 'abcde' (okres 5 B, nie dzieli bloku) | CFB-8 (segment 8 bitow, jak w OpenSSL/PHP) | 2.322 | 7.895 | 100/100 | 70b6a225d158ba26b51db303cbe3e638434caf8bfdb843b5 |
| 'abcde' (okres 5 B, nie dzieli bloku) | OFB | 2.322 | 7.882 | 100/100 | 70bfd1722a5c8a9765a807b2b2d7bb0dbe23dee8b5f7fc77 |
| 'abcde' (okres 5 B, nie dzieli bloku) | CTR | 2.322 | 7.887 | 100/100 | 70bfd1722a5c8a9765a807b2b2d7bb0daa598c1f5d638e1b |

![Histogramy TT dla tekstów okresowych i różnych trybów (AES-128)](2_3_histogramy_tryby.png)
*Histogramy TT dla tekstów okresowych i różnych trybów (AES-128)*


### Zawartość kryptogramu (2.4, 2.7) – pierwsze 4 bloki dla TJ „abcd…”

```
ECB  : 3a9ee9534ca230a1137fe4b070b7ea8b 3a9ee9534ca230a1137fe4b070b7ea8b 3a9ee9534ca230a1137fe4b070b7ea8b
CBC  : c25ff21b042eba9c314c617e49699294 1d1d82d8fe6485b2799bc43186a9279a f94fd619c70e302cc85d369bc8b92544
CFB  : 70bfd1722e5f8b9060af05b4b0d1bd08 f62f637fc6f1a09d2b28863d56ddab4e 9dfbfd2a74ced64593f52dc20a5e73de
CFB8 : 70b6a225d5085287bbf8169525f95046 993f88364c322a12531c53b17f6dca7d 94af42e3744bcb7d718a449ab244b066
OFB  : 70bfd1722e5f8b9060af05b4b0d1bd08 bd22d9e9b5f7fc778dcdfb6d7745daff a4e76c848dedb112bd1a5dd4ddd8d9f5
CTR  : 70bfd1722e5f8b9060af05b4b0d1bd08 a9588b1e5d638e1bd855a5b8d1753134 85991cc39305a8bd968e63b4bce6b0e3
```

Przydatność trybów do plików złożonych z powtarzających się bloków: ECB zachowuje powtórzenia bloków (identyczne bloki TJ → identyczne bloki TT), więc ujawnia strukturę danych. Tryby CBC, CFB, OFB i CTR ukrywają powtórzenia (przy unikalnym IV/nonce).

![Szyfrowanie obrazu 256×256 (1 B/piksel): ECB zachowuje kontury, CBC/CTR nie](2_4_obraz_ecb.png)
*Szyfrowanie obrazu 256×256 (1 B/piksel): ECB zachowuje kontury, CBC/CTR nie*

| Dane | H [bit/bajt] | Różne bloki 16 B / wszystkie |
|---|---|---|
| oryginał | 1.666 | 111/4096 |
| AES-128 ECB | 6.118 | 111/4096 |
| AES-128 CBC | 7.998 | 4096/4096 |
| AES-128 CTR | 7.997 | 4096/4096 |


## Zadania 2.5, 2.8, 2.9 – propagacja błędów i utrata części szyfrogramu

**AES** (blok 16 B): klucz ebc3591a4309db676c254bd1cd99dab6, IV 4951f8cb5f20631bd0326c535fd65f8e, TJ = 12 bloków (192 B), bez dopełnienia.

```
Officia mollit aute minim ad ea enim amet. Culpa
 incididunt nostrud dolor magna et qui eiusmod r
eprehenderit velit officia tempor. Veniam lorem 
ut esse irure sit laborum dolore non sint fugiat
```

| Tryb | Modyfikacja szyfrogramu | Bajty różne (pozycyjnie) | Odzyskane (okno 8 B) | Uszkodzone bloki (pozycyjnie) | Uwagi |
|---|---|---|---|---|---|
| ECB | 1 bit w bloku 4 | 16 | 92% | 4 | – |
| ECB | 2 bity w sąsiednich bajtach (blok 4) | 16 | 92% | 4 | – |
| ECB | 2 bity w odległych blokach (3 i 9) | 32 | 83% | 3,9 | – |
| ECB | wstawienie 1 bajtu (blok 5) | 144 | 33% | 5-13 | dł. ≠ k·16 B – wypełniono zerami |
| ECB | usunięcie 1 bajtu (blok 5) | 128 | 33% | 5-12 | dł. ≠ k·16 B – wypełniono zerami |
| ECB | wstawienie bloku (przed blokiem 6) | 122 | 100% | 6-13 | – |
| ECB | usunięcie bloku 6 | 106 | 92% | 6-12 | – |
| ECB | usunięcie pierwszego bloku | 184 | 92% | 1-12 | – |
| ECB | usunięcie 3 bloków (5–7) | 123 | 75% | 5-12 | – |
| ECB | ucięcie ostatniego bloku | 16 | 92% | 12 | – |
| CBC | 1 bit w bloku 4 | 17 | 89% | 4-5 | – |
| CBC | 2 bity w sąsiednich bajtach (blok 4) | 18 | 89% | 4-5 | – |
| CBC | 2 bity w odległych blokach (3 i 9) | 34 | 79% | 3-4,9-10 | – |
| CBC | wstawienie 1 bajtu (blok 5) | 143 | 33% | 5-13 | dł. ≠ k·16 B – wypełniono zerami |
| CBC | usunięcie 1 bajtu (blok 5) | 128 | 33% | 5-12 | dł. ≠ k·16 B – wypełniono zerami |
| CBC | wstawienie bloku (przed blokiem 6) | 122 | 92% | 6-13 | – |
| CBC | usunięcie bloku 6 | 107 | 83% | 6-12 | – |
| CBC | usunięcie pierwszego bloku | 186 | 83% | 1-12 | – |
| CBC | usunięcie 3 bloków (5–7) | 123 | 67% | 5-12 | – |
| CBC | ucięcie ostatniego bloku | 16 | 92% | 12 | – |
| CFB | 1 bit w bloku 4 | 17 | 91% | 4-5 | – |
| CFB | 2 bity w sąsiednich bajtach (blok 4) | 18 | 91% | 4-5 | – |
| CFB | 2 bity w odległych blokach (3 i 9) | 34 | 82% | 3-4,9-10 | – |
| CFB | wstawienie 1 bajtu (blok 5) | 121 | 37% | 5-13 | – |
| CFB | usunięcie 1 bajtu (blok 5) | 120 | 37% | 5-12 | – |
| CFB | wstawienie bloku (przed blokiem 6) | 123 | 92% | 6-13 | – |
| CFB | usunięcie bloku 6 | 107 | 83% | 6-12 | – |
| CFB | usunięcie pierwszego bloku | 186 | 83% | 1-12 | – |
| CFB | usunięcie 3 bloków (5–7) | 123 | 67% | 5-12 | – |
| CFB | ucięcie ostatniego bloku | 16 | 92% | 12 | – |
| CFB-8 | 1 bit w bloku 4 | 17 | 91% | 4-5 | – |
| CFB-8 | 2 bity w sąsiednich bajtach (blok 4) | 18 | 91% | 4-5 | – |
| CFB-8 | 2 bity w odległych blokach (3 i 9) | 34 | 82% | 3-4,9-10 | – |
| CFB-8 | wstawienie 1 bajtu (blok 5) | 120 | 92% | 5-13 | – |
| CFB-8 | usunięcie 1 bajtu (blok 5) | 119 | 91% | 5-12 | – |
| CFB-8 | wstawienie bloku (przed blokiem 6) | 123 | 92% | 6-13 | – |
| CFB-8 | usunięcie bloku 6 | 107 | 83% | 6-12 | – |
| CFB-8 | usunięcie pierwszego bloku | 186 | 83% | 1-12 | – |
| CFB-8 | usunięcie 3 bloków (5–7) | 123 | 67% | 5-12 | – |
| CFB-8 | ucięcie ostatniego bloku | 16 | 92% | 12 | – |
| OFB | 1 bit w bloku 4 | 1 | 99% | 4 | – |
| OFB | 2 bity w sąsiednich bajtach (blok 4) | 2 | 99% | 4 | – |
| OFB | 2 bity w odległych blokach (3 i 9) | 2 | 99% | 3,9 | – |
| OFB | wstawienie 1 bajtu (blok 5) | 121 | 37% | 5-13 | – |
| OFB | usunięcie 1 bajtu (blok 5) | 120 | 37% | 5-12 | – |
| OFB | wstawienie bloku (przed blokiem 6) | 128 | 42% | 6-13 | – |
| OFB | usunięcie bloku 6 | 112 | 42% | 6-12 | – |
| OFB | usunięcie pierwszego bloku | 192 | 0% | 1-12 | – |
| OFB | usunięcie 3 bloków (5–7) | 128 | 33% | 5-12 | – |
| OFB | ucięcie ostatniego bloku | 16 | 92% | 12 | – |
| CTR | 1 bit w bloku 4 | 1 | 99% | 4 | – |
| CTR | 2 bity w sąsiednich bajtach (blok 4) | 2 | 99% | 4 | – |
| CTR | 2 bity w odległych blokach (3 i 9) | 2 | 99% | 3,9 | – |
| CTR | wstawienie 1 bajtu (blok 5) | 122 | 37% | 5-13 | – |
| CTR | usunięcie 1 bajtu (blok 5) | 121 | 37% | 5-12 | – |
| CTR | wstawienie bloku (przed blokiem 6) | 127 | 42% | 6-13 | – |
| CTR | usunięcie bloku 6 | 111 | 42% | 6-12 | – |
| CTR | usunięcie pierwszego bloku | 191 | 0% | 1-12 | – |
| CTR | usunięcie 3 bloków (5–7) | 127 | 33% | 5-12 | – |
| CTR | ucięcie ostatniego bloku | 16 | 92% | 12 | – |

Odszyfrowane TJ po zmianie **1 bitu** w czwartym bloku szyfrogramu (znaki niedrukowalne = „·”):

*ECB*

```
Officia mollit aute minim ad ea enim amet. Culpa
·n···········Fa·rud dolor magna et qui eiusmod r
eprehenderit velit officia tempor. Veniam lorem 
ut esse irure sit laborum dolore non sint fugiat
```

*CBC*

```
Officia mollit aute minim ad ea enim amet. Culpa
··sd·9··qQ77g···rud dnlor magna et qui eiusmod r
eprehenderit velit officia tempor. Veniam lorem 
ut esse irure sit laborum dolore non sint fugiat
```

*CFB*

```
Officia mollit aute minim ad ea enim amet. Culpa
 incieidunt nost·Y.@U······]O··aet qui eiusmod r
eprehenderit velit officia tempor. Veniam lorem 
ut esse irure sit laborum dolore non sint fugiat
```

*CFB8*

```
Officia mollit aute minim ad ea enim amet. Culpa
 incie2·4···rK··)$··2·lor magna et qui eiusmod r
eprehenderit velit officia tempor. Veniam lorem 
ut esse irure sit laborum dolore non sint fugiat
```

*OFB*

```
Officia mollit aute minim ad ea enim amet. Culpa
 incieidunt nostrud dolor magna et qui eiusmod r
eprehenderit velit officia tempor. Veniam lorem 
ut esse irure sit laborum dolore non sint fugiat
```

*CTR*

```
Officia mollit aute minim ad ea enim amet. Culpa
 incieidunt nostrud dolor magna et qui eiusmod r
eprehenderit velit officia tempor. Veniam lorem 
ut esse irure sit laborum dolore non sint fugiat
```

**AES** – skutki zmiany TJ dla szyfrogramu (to samo IV i klucz):

| Tryb | Modyfikacja TJ | Bajty TT różne | Różnica bitów TT | Zmienione bloki TT (pozycyjnie) | Bloki TT występujące też w oryginale |
|---|---|---|---|---|---|
| ECB | 1 bit w bloku 4 | 16 | 3.5% | 4 | 12/13 |
| ECB | 2 bity w odległych blokach (3 i 9) | 32 | 8.2% | 3,9 | 11/13 |
| ECB | wstawienie 1 bajtu (blok 5) | 144 | 36.8% | 5-13 | 4/13 |
| ECB | usunięcie 1 bajtu (blok 5) | 143 | 30.3% | 5-13 | 4/12 |
| ECB | wstawienie bloku (przed blokiem 6) | 144 | 31.1% | 6-14 | 13/14 |
| ECB | usunięcie bloku 6 | 128 | 28.9% | 6-13 | 12/12 |
| CBC | 1 bit w bloku 4 | 159 | 38.4% | 4-13 | 3/13 |
| CBC | 2 bity w odległych blokach (3 i 9) | 175 | 42.8% | 3-13 | 2/13 |
| CBC | wstawienie 1 bajtu (blok 5) | 144 | 34.9% | 5-13 | 4/13 |
| CBC | usunięcie 1 bajtu (blok 5) | 143 | 33.1% | 5-13 | 4/12 |
| CBC | wstawienie bloku (przed blokiem 6) | 143 | 28.5% | 6-14 | 5/14 |
| CBC | usunięcie bloku 6 | 127 | 29.2% | 6-13 | 5/12 |
| CFB | 1 bit w bloku 4 | 128 | 32.0% | 4-12 | 3/12 |
| CFB | 2 bity w odległych blokach (3 i 9) | 145 | 38.0% | 3-12 | 2/12 |
| CFB | wstawienie 1 bajtu (blok 5) | 122 | 29.9% | 5-13 | 4/12 |
| CFB | usunięcie 1 bajtu (blok 5) | 121 | 30.8% | 5-12 | 4/11 |
| CFB | wstawienie bloku (przed blokiem 6) | 128 | 28.8% | 6-13 | 5/13 |
| CFB | usunięcie bloku 6 | 111 | 25.9% | 6-12 | 5/11 |
| CFB-8 | 1 bit w bloku 4 | 139 | 36.8% | 4-12 | 3/12 |
| CFB-8 | 2 bity w odległych blokach (3 i 9) | 156 | 41.4% | 3-12 | 2/12 |
| CFB-8 | wstawienie 1 bajtu (blok 5) | 122 | 31.8% | 5-13 | 4/12 |
| CFB-8 | usunięcie 1 bajtu (blok 5) | 121 | 32.9% | 5-12 | 4/11 |
| CFB-8 | wstawienie bloku (przed blokiem 6) | 128 | 28.6% | 6-13 | 5/13 |
| CFB-8 | usunięcie bloku 6 | 111 | 25.9% | 6-12 | 5/11 |
| OFB | 1 bit w bloku 4 | 1 | 0.1% | 4 | 11/12 |
| OFB | 2 bity w odległych blokach (3 i 9) | 2 | 0.1% | 3,9 | 10/12 |
| OFB | wstawienie 1 bajtu (blok 5) | 120 | 22.6% | 5-13 | 4/12 |
| OFB | usunięcie 1 bajtu (blok 5) | 119 | 22.5% | 5-12 | 4/11 |
| OFB | wstawienie bloku (przed blokiem 6) | 122 | 20.1% | 6-13 | 5/13 |
| OFB | usunięcie bloku 6 | 106 | 17.9% | 6-12 | 5/11 |
| CTR | 1 bit w bloku 4 | 1 | 0.1% | 4 | 11/12 |
| CTR | 2 bity w odległych blokach (3 i 9) | 2 | 0.1% | 3,9 | 10/12 |
| CTR | wstawienie 1 bajtu (blok 5) | 120 | 22.6% | 5-13 | 4/12 |
| CTR | usunięcie 1 bajtu (blok 5) | 119 | 22.5% | 5-12 | 4/11 |
| CTR | wstawienie bloku (przed blokiem 6) | 122 | 20.1% | 6-13 | 5/13 |
| CTR | usunięcie bloku 6 | 106 | 17.9% | 6-12 | 5/11 |

**DES** (blok 8 B): klucz a27242a60b132812, IV 0fc1dcca009d574d, TJ = 12 bloków (96 B), bez dopełnienia.

```
Reprehenderit nostrud ut quis labore aute culpa 
ut aliqua mollit. Consequat sit deserunt minim q
```

| Tryb | Modyfikacja szyfrogramu | Bajty różne (pozycyjnie) | Odzyskane (okno 8 B) | Uszkodzone bloki (pozycyjnie) | Uwagi |
|---|---|---|---|---|---|
| ECB | 1 bit w bloku 4 | 8 | 92% | 4 | – |
| ECB | 2 bity w sąsiednich bajtach (blok 4) | 7 | 92% | 4 | – |
| ECB | 2 bity w odległych blokach (3 i 9) | 16 | 83% | 3,9 | – |
| ECB | wstawienie 1 bajtu (blok 5) | 72 | 33% | 5-13 | dł. ≠ k·8 B – wypełniono zerami |
| ECB | usunięcie 1 bajtu (blok 5) | 64 | 33% | 5-12 | dł. ≠ k·8 B – wypełniono zerami |
| ECB | wstawienie bloku (przed blokiem 6) | 60 | 100% | 6-13 | – |
| ECB | usunięcie bloku 6 | 52 | 92% | 6-12 | – |
| ECB | usunięcie pierwszego bloku | 88 | 92% | 1-12 | – |
| ECB | usunięcie 3 bloków (5–7) | 58 | 75% | 5-12 | – |
| ECB | ucięcie ostatniego bloku | 8 | 92% | 12 | – |
| CBC | 1 bit w bloku 4 | 9 | 85% | 4-5 | – |
| CBC | 2 bity w sąsiednich bajtach (blok 4) | 10 | 85% | 4-5 | – |
| CBC | 2 bity w odległych blokach (3 i 9) | 18 | 75% | 3-4,9-10 | – |
| CBC | wstawienie 1 bajtu (blok 5) | 72 | 33% | 5-13 | dł. ≠ k·8 B – wypełniono zerami |
| CBC | usunięcie 1 bajtu (blok 5) | 64 | 33% | 5-12 | dł. ≠ k·8 B – wypełniono zerami |
| CBC | wstawienie bloku (przed blokiem 6) | 61 | 92% | 6-13 | – |
| CBC | usunięcie bloku 6 | 53 | 83% | 6-12 | – |
| CBC | usunięcie pierwszego bloku | 89 | 83% | 1-12 | – |
| CBC | usunięcie 3 bloków (5–7) | 59 | 67% | 5-12 | – |
| CBC | ucięcie ostatniego bloku | 8 | 92% | 12 | – |
| CFB | 1 bit w bloku 4 | 9 | 89% | 4-5 | – |
| CFB | 2 bity w sąsiednich bajtach (blok 4) | 10 | 88% | 4-5 | – |
| CFB | 2 bity w odległych blokach (3 i 9) | 18 | 73% | 3-4,9-10 | – |
| CFB | wstawienie 1 bajtu (blok 5) | 58 | 41% | 5-13 | – |
| CFB | usunięcie 1 bajtu (blok 5) | 57 | 41% | 5-12 | – |
| CFB | wstawienie bloku (przed blokiem 6) | 61 | 92% | 6-13 | – |
| CFB | usunięcie bloku 6 | 53 | 83% | 6-12 | – |
| CFB | usunięcie pierwszego bloku | 89 | 83% | 1-12 | – |
| CFB | usunięcie 3 bloków (5–7) | 58 | 67% | 5-12 | – |
| CFB | ucięcie ostatniego bloku | 8 | 92% | 12 | – |
| CFB-8 | 1 bit w bloku 4 | 9 | 91% | 4-5 | – |
| CFB-8 | 2 bity w sąsiednich bajtach (blok 4) | 10 | 90% | 4-5 | – |
| CFB-8 | 2 bity w odległych blokach (3 i 9) | 18 | 81% | 3-4,9-10 | – |
| CFB-8 | wstawienie 1 bajtu (blok 5) | 57 | 92% | 5-13 | – |
| CFB-8 | usunięcie 1 bajtu (blok 5) | 56 | 91% | 5-12 | – |
| CFB-8 | wstawienie bloku (przed blokiem 6) | 61 | 92% | 6-13 | – |
| CFB-8 | usunięcie bloku 6 | 53 | 83% | 6-12 | – |
| CFB-8 | usunięcie pierwszego bloku | 89 | 83% | 1-12 | – |
| CFB-8 | usunięcie 3 bloków (5–7) | 59 | 67% | 5-12 | – |
| CFB-8 | ucięcie ostatniego bloku | 8 | 92% | 12 | – |
| OFB | 1 bit w bloku 4 | 1 | 99% | 4 | – |
| OFB | 2 bity w sąsiednich bajtach (blok 4) | 2 | 98% | 4 | – |
| OFB | 2 bity w odległych blokach (3 i 9) | 2 | 98% | 3,9 | – |
| OFB | wstawienie 1 bajtu (blok 5) | 58 | 41% | 5-13 | – |
| OFB | usunięcie 1 bajtu (blok 5) | 57 | 41% | 5-12 | – |
| OFB | wstawienie bloku (przed blokiem 6) | 64 | 42% | 6-13 | – |
| OFB | usunięcie bloku 6 | 56 | 42% | 6-12 | – |
| OFB | usunięcie pierwszego bloku | 96 | 0% | 1-12 | – |
| OFB | usunięcie 3 bloków (5–7) | 64 | 33% | 5-12 | – |
| OFB | ucięcie ostatniego bloku | 8 | 92% | 12 | – |
| CTR | 1 bit w bloku 4 | 1 | 99% | 4 | – |
| CTR | 2 bity w sąsiednich bajtach (blok 4) | 2 | 98% | 4 | – |
| CTR | 2 bity w odległych blokach (3 i 9) | 2 | 98% | 3,9 | – |
| CTR | wstawienie 1 bajtu (blok 5) | 58 | 41% | 5-13 | – |
| CTR | usunięcie 1 bajtu (blok 5) | 57 | 41% | 5-12 | – |
| CTR | wstawienie bloku (przed blokiem 6) | 64 | 42% | 6-13 | – |
| CTR | usunięcie bloku 6 | 56 | 42% | 6-12 | – |
| CTR | usunięcie pierwszego bloku | 96 | 0% | 1-12 | – |
| CTR | usunięcie 3 bloków (5–7) | 64 | 33% | 5-12 | – |
| CTR | ucięcie ostatniego bloku | 8 | 92% | 12 | – |

**DES** – skutki zmiany TJ dla szyfrogramu (to samo IV i klucz):

| Tryb | Modyfikacja TJ | Bajty TT różne | Różnica bitów TT | Zmienione bloki TT (pozycyjnie) | Bloki TT występujące też w oryginale |
|---|---|---|---|---|---|
| ECB | 1 bit w bloku 4 | 8 | 4.0% | 4 | 12/13 |
| ECB | 2 bity w odległych blokach (3 i 9) | 16 | 7.8% | 3,9 | 11/13 |
| ECB | wstawienie 1 bajtu (blok 5) | 72 | 34.5% | 5-13 | 4/13 |
| ECB | usunięcie 1 bajtu (blok 5) | 72 | 33.2% | 5-13 | 4/12 |
| ECB | wstawienie bloku (przed blokiem 6) | 72 | 29.7% | 6-14 | 13/14 |
| ECB | usunięcie bloku 6 | 64 | 27.6% | 6-13 | 12/12 |
| CBC | 1 bit w bloku 4 | 80 | 38.0% | 4-13 | 3/13 |
| CBC | 2 bity w odległych blokach (3 i 9) | 88 | 40.9% | 3-13 | 2/13 |
| CBC | wstawienie 1 bajtu (blok 5) | 72 | 34.9% | 5-13 | 4/13 |
| CBC | usunięcie 1 bajtu (blok 5) | 72 | 34.6% | 5-13 | 4/12 |
| CBC | wstawienie bloku (przed blokiem 6) | 72 | 30.4% | 6-14 | 5/14 |
| CBC | usunięcie bloku 6 | 64 | 28.6% | 6-13 | 5/12 |
| CFB | 1 bit w bloku 4 | 64 | 32.4% | 4-12 | 3/12 |
| CFB | 2 bity w odległych blokach (3 i 9) | 73 | 37.6% | 3-12 | 2/12 |
| CFB | wstawienie 1 bajtu (blok 5) | 58 | 30.1% | 5-13 | 4/12 |
| CFB | usunięcie 1 bajtu (blok 5) | 56 | 29.9% | 5-12 | 4/11 |
| CFB | wstawienie bloku (przed blokiem 6) | 64 | 26.7% | 6-13 | 5/13 |
| CFB | usunięcie bloku 6 | 54 | 23.3% | 6-12 | 5/11 |
| CFB-8 | 1 bit w bloku 4 | 67 | 35.0% | 4-12 | 3/12 |
| CFB-8 | 2 bity w odległych blokach (3 i 9) | 77 | 39.7% | 3-12 | 2/12 |
| CFB-8 | wstawienie 1 bajtu (blok 5) | 58 | 29.9% | 5-13 | 4/12 |
| CFB-8 | usunięcie 1 bajtu (blok 5) | 57 | 30.0% | 5-12 | 4/11 |
| CFB-8 | wstawienie bloku (przed blokiem 6) | 64 | 28.6% | 6-13 | 5/13 |
| CFB-8 | usunięcie bloku 6 | 55 | 23.7% | 6-12 | 5/11 |
| OFB | 1 bit w bloku 4 | 1 | 0.1% | 4 | 11/12 |
| OFB | 2 bity w odległych blokach (3 i 9) | 2 | 0.3% | 3,9 | 10/12 |
| OFB | wstawienie 1 bajtu (blok 5) | 57 | 19.9% | 5-13 | 4/12 |
| OFB | usunięcie 1 bajtu (blok 5) | 56 | 19.5% | 5-12 | 4/11 |
| OFB | wstawienie bloku (przed blokiem 6) | 60 | 19.1% | 6-13 | 5/13 |
| OFB | usunięcie bloku 6 | 52 | 17.3% | 6-12 | 5/11 |
| CTR | 1 bit w bloku 4 | 1 | 0.1% | 4 | 11/12 |
| CTR | 2 bity w odległych blokach (3 i 9) | 2 | 0.3% | 3,9 | 10/12 |
| CTR | wstawienie 1 bajtu (blok 5) | 57 | 19.9% | 5-13 | 4/12 |
| CTR | usunięcie 1 bajtu (blok 5) | 56 | 19.5% | 5-12 | 4/11 |
| CTR | wstawienie bloku (przed blokiem 6) | 60 | 19.1% | 6-13 | 5/13 |
| CTR | usunięcie bloku 6 | 52 | 17.3% | 6-12 | 5/11 |

Odczyt: ECB – błąd lub zmiana dotyczy tylko jednego bloku; po wstawieniu/usunięciu całego bloku reszta jest nienaruszona (ale wstawienie/usunięcie pojedynczego bajtu psuje wszystko od tego miejsca). CBC – uszkodzony blok TT psuje cały odpowiadający blok TJ i zmienia 1 bit w następnym; utrata bloku psuje jeden następny blok. CFB (blok) – analogicznie, ale odwrotnie (1 bit w tym samym bloku i zniszczony następny). CFB-8 – błąd obejmuje 1 bajt + kolejnych bs bajtów, po czym szyfr się samosynchronizuje, także po wstawieniu/usunięciu pojedynczego bajtu. OFB i CTR – błąd bitu nie propaguje się (1 bit w TJ), ale wstawienie/usunięcie danych rozsynchronizowuje strumień klucza i niszczy całą resztę.


## Zadanie 2.6 – rozpoznanie trybu pracy i długości bloku

Uwaga (kryptogram c): linia 7 ma nieparzystą liczbę cyfr hex (31) – prawdopodobnie ucięte wiodące zero; dopisano '0' na początku.

| Kryptogram | Zakładany blok [B] | Długość [B] | Liczba bloków | Różne bloki | Minimalny okres [bloków] |
|---|---|---|---|---|---|
| a | 8 | 112 | 14 | 2 | 2 |
| a | 16 | 112 | 7 | 1 | 1 |
| a | 32 | 112 | 3 (+ niepełny: 16 B) | 1 | 1 |
| b | 8 | 160 | 20 | 4 | 4 |
| b | 16 | 160 | 10 | 2 | 2 |
| b | 32 | 160 | 5 | 1 | 1 |
| c | 8 | 112 | 14 | 14 | 14 |
| c | 16 | 112 | 7 | 7 | 7 |
| c | 32 | 112 | 3 (+ niepełny: 16 B) | 3 | 3 |

Interpretacja (kryptogram a): przy bloku 16 B wszystkie 7 bloków jest identycznych → w trybie z łańcuchowaniem (CBC/CFB/OFB/CTR) prawdopodobieństwo takiego zdarzenia jest pomijalne; to sygnatura ECB dla TJ będącego powtórzeniem jednego bloku. (b): bloki 16 B naprzemiennie X, Y, X, Y… (okres 2 bloki = 32 B) → ECB i TJ z okresem 32 B. (c): żadne dwa bloki nie są takie same (dla B = 8, 16 i 32) → nie jest to ECB zastosowany do tekstu okresowego; pozostaje CBC, CFB albo OFB (samego szyfrogramu nie da się rozróżnić bez dodatkowej wiedzy: znanego TJ, IV, długości). Wskazówka pomocnicza: ECB i CBC (z PKCS#7) dają długość będącą wielokrotnością bloku, a CFB/OFB mogą mieć dowolną długość.

Długość bloku: wszystkie trzy kryptogramy zapisano w liniach po 16 B, a długości są (po uzupełnieniu zerem w c) wielokrotnością 16 B, więc najprostsza hipoteza to blok 128-bitowy (AES). Blok 64-bitowy (DES, 3DES) nie jest wykluczony, bo 16 B = 2 bloki; w (a) oznaczałoby to jednak TJ złożony z dwóch różnych bloków 8 B powtarzanych cyklicznie (mniej prawdopodobne niż jeden blok 16 B).


## Zadanie 2.11 – równoległość szyfrowania i deszyfrowania

TJ: 192 B podzielone na 4 fragmenty po 3 bloki (AES-128). Kolumny: (A) fragmenty szyfrowane niezależnie tym samym IV/nonce; (B) fragmenty z poprawnym stanem startowym wyznaczalnym z góry; (C) fragmenty deszyfrowane niezależnie przy stanie początkowym zaczerpniętym tylko z szyfrogramu (poprzedni blok TT albo licznik). Wynik 'TAK' oznacza zgodność z przetwarzaniem sekwencyjnym.

| Tryb | (A) szyfrowanie niezależne, ten sam IV | (B) szyfrowanie z właściwym stanem | (C) deszyfrowanie równoległe |
|---|---|---|---|
| ECB | TAK | TAK (brak stanu) | TAK |
| CBC | NIE | nie dotyczy – stan zależy od wyniku poprzedniego fragmentu | TAK |
| CFB | NIE | nie dotyczy – stan zależy od wyniku poprzedniego fragmentu | TAK |
| CFB-8 | NIE | nie dotyczy – stan zależy od wyniku poprzedniego fragmentu | TAK |
| OFB | NIE | nie dotyczy – stan zależy od wyniku poprzedniego fragmentu | NIE |
| CTR | NIE | TAK | TAK |

Wniosek: szyfrowanie równoległe możliwe jest w ECB i CTR (w CTR z odpowiednio przesuniętym licznikiem); deszyfrowanie równoległe możliwe jest w ECB, CBC, CFB i CTR (wystarczy znać poprzedni blok szyfrogramu lub licznik), nie w OFB (strumień klucza trzeba wygenerować sekwencyjnie). Jedynie ECB i CTR pozwalają dzielić TJ/TT na niezależne części, które połączone dają ten sam wynik – ECB bez żadnych warunków, CTR pod warunkiem właściwej wartości licznika na początku fragmentu.
