# Cyberbezpieczeństwo — Laboratorium nr 4

> **Dembny Wiktor, 284317**  

**29.10.2026**

### Dane

| Rodzaj TJ | Fragment |
| :-- | --: |
| jednorodny | `AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA…` |
| średnio zróżnicowany | `abcd testabcd testabcd testabcd testabcd testabcd testa…` |
| zróżnicowany | `deserunt dolor enim eiusmod occaecat sunt, sit adipisci…` |

```bash
lab4 --seed 42 --text-length 1200 --max-lag 300 --benchmark-sample-kib 32 --benchmark-repeats 2 --full-benchmark --output raport
```

## 1. Algorytm RSA

### 1.3. Entropia i autokorelacja TJ oraz TT

<table>
<thead><tr><th>Rodzaj TJ</th><th>RSA</th><th>H(TJ)</th><th>H(TT)</th><th>TJ [B]</th><th>TT [B]</th><th>Unikalne bloki TT</th></tr></thead>
<tbody>

<tr><td rowspan="3"><strong>jednorodny</strong></td><td>RSA-512</td><td align="right">0.000</td><td align="right">5.999</td><td align="right">1200</td><td align="right">1280</td><td align="right">2/20</td></tr>

<tr><td>RSA-1024</td><td align="right">0.000</td><td align="right">6.972</td><td align="right">1200</td><td align="right">1280</td><td align="right">2/10</td></tr>

<tr><td>RSA-2048</td><td align="right">0.000</td><td align="right">7.482</td><td align="right">1200</td><td align="right">1280</td><td align="right">2/5</td></tr>

<tr><td rowspan="3"><strong>średnio zróżnicowany</strong></td><td>RSA-512</td><td align="right">2.948</td><td align="right">7.643</td><td align="right">1200</td><td align="right">1280</td><td align="right">10/20</td></tr>

<tr><td>RSA-1024</td><td align="right">2.948</td><td align="right">6.774</td><td align="right">1200</td><td align="right">1280</td><td align="right">2/10</td></tr>

<tr><td>RSA-2048</td><td align="right">2.948</td><td align="right">7.834</td><td align="right">1200</td><td align="right">1280</td><td align="right">5/5</td></tr>

<tr><td rowspan="3"><strong>zróżnicowany</strong></td><td>RSA-512</td><td align="right">4.089</td><td align="right">7.864</td><td align="right">1200</td><td align="right">1280</td><td align="right">20/20</td></tr>

<tr><td>RSA-1024</td><td align="right">4.089</td><td align="right">7.841</td><td align="right">1200</td><td align="right">1280</td><td align="right">10/10</td></tr>

<tr><td>RSA-2048</td><td align="right">4.089</td><td align="right">7.850</td><td align="right">1200</td><td align="right">1280</td><td align="right">5/5</td></tr>

</tbody></table>


**Sprawdzenie determinizmu:** ten sam fragment TJ zaszyfrowany dwukrotnie tym samym kluczem daje **identyczny szyfrogram**. Przykład RSA-2048:

- TJ: `41414141414141414141414141414141`

- TT próba 1: `634ccdad5a427a13e5765bb6596a23b02c1d6a08cc07fe01fdf9e0af03a9fec6`

- TT próba 2: `634ccdad5a427a13e5765bb6596a23b02c1d6a08cc07fe01fdf9e0af03a9fec6`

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

**1.7. Czy długość klucza wpływa na entropię TT?** Dla jednorodnego TJ entropie RSA-512/1024/2048 wyniosły odpowiednio 5.999, 6.972, 7.482 bit/B. Przy surowym RSA wynik zależy między innymi od liczby powtórzonych bloków, długości bloku i skończonej próbki. Nie oznacza to, że sama entropia pozwala ocenić bezpieczeństwo klucza.

**1.8. Czy długość klucza wpływa na autokorelację TT?**:

| TJ | RSA-512 max r | RSA-1024 max r | RSA-2048 max r |
| :-- | --: | --: | --: |
| jednorodny | 0.931 | 0.888 | 0.731 |
| średnio zróżnicowany | 0.135 | 0.867 | 0.113 |
| zróżnicowany | 0.097 | 0.091 | 0.116 |

**1.9. Czy H(TT) zależy od H(TJ)?** Dla RSA-2048 porównanie H(TJ) → H(TT) daje: 0.000 → 7.482, 2.948 → 7.834, 4.089 → 7.850 bit/B. Przy tekście jednorodnym powtarzanie identycznych bloków może obniżyć H(TT), ale **to zależność pośrednia**; wynik zależy od podziału TJ na bloki i danych w obrębie pojedynczego bloku.

### 1.4 i 1.5. Czas szyfrowania RSA i AES-256-GCM


<table>
  <thead>
    <tr>
      <th>Dł. klucza</th>
      <th colspan="2">512 bitów</th>
      <th colspan="2">1024 bity</th>
      <th colspan="2">2048 bitów</th>
      <th colspan="2">AES</th>
    </tr>
    <tr>
      <th>Rozmiar</th>
      <th>szyfr.</th>
      <th>deszyfr.</th>
      <th>szyfr.</th>
      <th>deszyfr.</th>
      <th>szyfr.</th>
      <th>deszyfr.</th>
      <th>szyfr.</th>
      <th>deszyfr.</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>1 MiB</td>
      <td>0.2454</td>
      <td>2.6901</td>
      <td>0.2950</td>
      <td>9.0151</td>
      <td>0.5075</td>
      <td>20.7602</td>
            <td>0.0002</td>
      <td>0.0001</td>
    </tr>
    <tr>
      <td>2 MiB</td>
      <td>0.4932</td>
      <td>5.4200</td>
      <td>0.5896</td>
      <td>18.0812</td>
      <td>1.0188</td>
      <td>41.5077</td>
            <td>0.0004</td>
      <td>0.0003</td>
    </tr>
    <tr>
      <td>5 MiB</td>
      <td>1.1985</td>
      <td>13.2135</td>
      <td>1.4703</td>
      <td>44.7833</td>
      <td>2.5653</td>
      <td>104.4310</td>
            <td>0.0012</td>
      <td>0.0007</td>
    </tr>
  </tbody>
</table>

![Rys. 7. Czasy RSA i AES dla 1, 2 i 5 MiB (oś pionowa logarytmiczna)](figury/porownanie_czasow.png)

### 1.6. Uszkadzanie szyfrogramu

<table>
  <thead>
    <tr>
      <th>Modyfikacja TT</th>
      <th>Zgodne bloki</th>
      <th>Zniekształcone / niepełne</th>
      <th>Wynik całości</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Zamiana 1 B</td>
      <td align="right">8</td>
      <td align="right">1</td>
      <td>Odszyfrowano, ale TJ niezgodny</td>
    </tr>
    <tr>
      <td>Usunięcie 1 B</td>
      <td align="right">2</td>
      <td align="right">7</td>
      <td>Odrzucono (niepełna długość TT)</td>
    </tr>
    <tr>
      <td>Usunięcie 32 B</td>
      <td align="right">2</td>
      <td align="right">7</td>
      <td>Odrzucono (niepełna długość TT)</td>
    </tr>
    <tr>
      <td>Usunięcie 1 bloku RSA</td>
      <td align="right">8</td>
      <td align="right">0</td>
      <td>Odszyfrowano, ale TJ niekompletny</td>
    </tr>
  </tbody>
</table>

*Wyniki były identyczne dla RSA-512, RSA-1024 i RSA-2048. We wszystkich przypadkach wykorzystano 9 bloków szyfrogramu, modyfikując trzeci blok. Usunięcie pełnego bloku oznaczało usunięcie odpowiednio 64, 128 lub 256 B TT.*


![Rys. 8. Zgodne i uszkodzone bloki tekstu (ocena przez porównanie z oryginałem)](figury/uszkodzenia_rsa.png)

Jeden usunięty blok TT odpowiada w tych próbkach utracie **62 / 126 / 254 B TJ**. Ponieważ każdy test ma dziewięć bloków, utrata wynosi 1/9 TJ (około 11,1%).

**Wnioski 1.12 i 1.13:** zmiana bajtu wewnątrz jednego bloku najczęściej zniekształca odtworzony fragment bez zgłoszenia błędu kryptograficznego. Usunięcie niepełnej liczby bloków przesuwa granice dalszych fragmentów. Usunięcie całego bloku zachowuje możliwość odzyskania pozostałych fragmentów w tym formacie, ale utracone dane nie wracają.

### 1.14 i 1.15. Zalety, wady i zastosowania

RSA korzysta z klucza publicznego i prywatnego, co upraszcza zabezpieczanie niewielkich sekretów. Jest znacznie wolniejszy i ma większy narzut danych od AES. **Do prawdziwych zastosowań NIE używa się surowego RSA bez OAEP.** RSA-OAEP jest przykładem bezpieczniejszego kodowania do szyfrowania krótkich sekretów, a RSA-PSS służy do podpisów cyfrowych. W nowoczesnym TLS uzgadnianie klucza odbywa się zwykle poprzez (EC)DHE.

AES-GCM szyfruje duże pliki oraz transmisje i zapewnia uwierzytelnienie, ale strony muszą wcześniej uzgodnić klucz i stosować unikalne nonce. W praktyce stosuje się **szyfrowanie hybrydowe**: klucz publiczny do zabezpieczenia klucza sesyjnego, szyfr symetryczny do ochrony zawartości. Szyfry symetryczne stosuje się także do dysków i kopii zapasowych.
