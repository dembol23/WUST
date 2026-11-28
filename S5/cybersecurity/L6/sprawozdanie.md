# LABORATORIUM NR 6 — SPRAWOZDANIE

## Jednokierunkowe funkcje skrótu i algorytmy wymiany klucza

**Przedmiot:** Cyberbezpieczeństwo  
**Autor:** Wiktor Dembny, nr indeksu 284317  
**Pomiary funkcji skrótu:** 11 listopada 2026 r. (seria 30 powtórzeń)  
**Wymiana klucza DH:** 9 listopada 2026 r. (zachowane wyniki z dwóch maszyn wirtualnych)  
**Środowisko pomiarów hashy:** Python 3.13.5, Linux x86_64, `hashlib`.  
**Środowisko DH:** Ubuntu Server i Kali Linux, OpenSSL.

## Cel i zakres ćwiczenia

Celem zadania było porównanie kosztu wyszukiwania częściowych zgodności funkcji skrótu oraz praktyczne zademonstrowanie uzgodnienia sekretu Diffiego–Hellmana. Eksperymenty hashujące wykonano w Pythonie jako **funkcjonalny odpowiednik eksperymentów wskazanych w CrypTool**; interfejs CrypTool nie był używany. Część DH opiera się na **wcześniej wykonanym doświadczeniu** na Kali i Ubuntu — nie generowano nowych kluczy DH podczas zmiany tekstów A i B. W raporcie celowo pominięto instalację systemów i konfigurację VirtualBox.

---

# 1. Jednokierunkowe funkcje skrótu

## Metodyka i dokumenty wejściowe

Dokumenty zawierają dokładnie poniższe treści, zapisane w UTF-8, **bez końcowego znaku nowej linii**. Nazwy plików: `dokumenty/A.txt` i `dokumenty/B.txt`.

**Dokument A** (3 bajtów UTF-8):

> md5

**Dokument B** (495 bajtów UTF-8):

> Czy panowie muszą tak napierdalać od bladego świtu?! Że nie podbijam karty na zakładzie o siódmej rano, to już w waszym robolskim mniemaniu muszę być nierobem?! Już możecie inteligentowi jebać po uszach od brzasku! Żeby se czasem kałamarz nie pospał godzinkę dłużej kapkę od was, skoro zasnął dopiero nad ranem! I żeby się kompletnie spalił w blokach już na starcie! Grunt, że, kurwa, inteligent załatwiony na dzień cały! Wrócicie napierdalać jak siądę do pracy!

SHA-256 niezmodyfikowanego dokumentu A: `3ebff31b62c0637c54d4ffa990d5c100ea359994b35f4b342ff49797542148cd`.  
SHA-256 niezmodyfikowanego dokumentu B: `bf89f91ba36484438141c8bf4c6032032359b099e68858ff6d9e0f7ed8e55fbc`.

Aby tworzyć różne wiadomości bez zmiany cytowanej wypowiedzi, program dopisywał do dokumentów **znacznik laboratoryjny z numerem wariantu**. Modyfikacje występowały wyłącznie w dopisywanym sufiksie. Pierwotna treść pozostawała nienaruszona.

Zbadano **MD5, SHA-1 i SHA-256** przy wymaganej zgodności pierwszych **8, 12, 16 lub 20 bitów** skrótu. W każdej konfiguracji wykonano po **30 niezależnych powtórzeń** dla dwóch metod:

1. **Jeden dokument:** modyfikowano tylko A, a B pozostawał stałym celem. Szukano prefiksu równego ustalonemu prefiksowi hasha B.
2. **Dwa dokumenty:** modyfikowano A i B i szukano dowolnego prefiksu wspólnego dla obu rodzin wariantów.

Liczba prób oznacza **liczbę rzeczywiście obliczonych skrótów**, nie liczbę porównań wszystkich możliwych par. Czas mierzono `time.perf_counter()` i obejmował także narzut Pythona oraz słowników przechowujących prefiksy. Podsumowania są **medianami z 30 prób** (dla parzystej liczby prób: średnia 15. i 16. wartości); wszystkie 720 pomiarów zapisano w `wyniki/wyniki_surowe.csv`. Ze względu na pseudolosowy charakter wyników funkcji skrótu, liczba prób i czas konkretnych eksperymentów mogą się istotnie różnić pomiędzy seriami. Wskazane limity prób nie były dowodem gwarantowanego sukcesu, choć w zapisanych pomiarach znaleziono wszystkie dopasowania.

**Zastrzeżenie:** wykrywana jest zgodność skróconego, k-bitowego prefiksu, a nie pełna kolizja MD5, SHA-1 czy SHA-256. Dokumenty mogą być całkowicie różne; podobieństwo treści nie jest wymagane. Wszystkie pomiary są nowymi wynikami uzyskanymi dla wskazanych wyżej tekstów A i B.

## 1.1. Próba ataku na funkcję skrótu

Najpierw dla SHA-256 i k = **16 bitów** szukano wersji dokumentów, których cztery pierwsze znaki szesnastkowe hasha są jednakowe (4 znaki × 4 bity = 16 bitów).

**Jeden modyfikowany dokument — pojedyncza udana próba:** program znalazł dopasowanie po **15 362** obliczeniach skrótu w **0.008964 s**. Wspólny prefiks: `a6c6`.

- Hash A: `a6c6fd3cc46ed8519e81dafc425c2d2b7c474bae25da2bfdf22653bee84d55b4`.
- Hash B: `a6c60ab2550a9846c78579275c9d1a366bd7bcd5059c05b55924e95847682783`.

**Dwa modyfikowane dokumenty — pojedyncza udana próba:** dopasowanie znaleziono po **766** obliczeniach skrótu w **0.000537 s**. Wspólny prefiks: `23ea`.

- Hash A: `23ea4e737b2463a6ba5ec5d94ae075eca908d66ceb28a4cd7b798e49ef475f6e`.
- Hash B: `23ea618d22d34bccaa9cac4d489efccfd9714286aeb9158ac72428e260667aa4`.

W obu eksperymentach pełne hashe są różne. Konkretne wersje dokumentów zapisano w katalogu `wyniki/dowody/`.

**Wniosek:** program odnalazł częściowe zgodności skrótów dwóch różnych wiadomości. Jest to demonstracja wyszukiwania prefiksów, **nie złamanie pełnego SHA-256**.

## 1.2. Różne konfiguracje ataku

Zmieniano rodzaj funkcji skrótu, liczbę zgodnych bitów i sposób modyfikowania dokumentów. Zestawienie median liczby prób:

<table class="results"><thead><tr><th rowspan="2">Algorytm</th><th rowspan="2">Wspólne bity k</th><th colspan="2">Mediana liczby prób</th><th rowspan="2">Stosunek prób</th><th colspan="2">Mediana czasu [s]</th></tr><tr><th>Jeden dokument</th><th>Dwa dokumenty</th><th>Jeden dokument</th><th>Dwa dokumenty</th></tr></thead><tbody>
<tr><td rowspan="4"><strong>MD5</strong></td><td>8</td><td>153</td><td>32,5</td><td>4.7×</td><td>0.000140</td><td>0.000048</td></tr>
<tr><td>12</td><td>2 014,5</td><td>108</td><td>18.7×</td><td>0.002063</td><td>0.000178</td></tr>
<tr><td>16</td><td>53 370</td><td>451</td><td>118.3×</td><td>0.044033</td><td>0.000542</td></tr>
<tr><td>20</td><td>859 056,5</td><td>1 470,5</td><td>584.2×</td><td>0.718550</td><td>0.001748</td></tr>
<tr><td rowspan="4"><strong>SHA-1</strong></td><td>8</td><td>170,5</td><td>31,5</td><td>5.4×</td><td>0.000104</td><td>0.000026</td></tr>
<tr><td>12</td><td>2 652,5</td><td>106,5</td><td>24.9×</td><td>0.001523</td><td>0.000085</td></tr>
<tr><td>16</td><td>68 731</td><td>440,5</td><td>156.0×</td><td>0.040034</td><td>0.000318</td></tr>
<tr><td>20</td><td>783 530</td><td>1 786</td><td>438.7×</td><td>0.465020</td><td>0.001355</td></tr>
<tr><td rowspan="4"><strong>SHA-256</strong></td><td>8</td><td>178,5</td><td>31</td><td>5.8×</td><td>0.000112</td><td>0.000028</td></tr>
<tr><td>12</td><td>3 248</td><td>102</td><td>31.8×</td><td>0.001976</td><td>0.000086</td></tr>
<tr><td>16</td><td>44 728,5</td><td>461,5</td><td>96.9×</td><td>0.026383</td><td>0.000362</td></tr>
<tr><td>20</td><td>705 143,5</td><td>1 845</td><td>382.2×</td><td>0.413056</td><td>0.001390</td></tr>
</tbody></table>

*Stosunek prób jest ilorazem median liczby prób. Przy 30 powtórzeniach mediana liczby prób może kończyć się na 0,5 — jest wtedy średnią z 15. i 16. wyniku, a nie liczbą prób pojedynczego uruchomienia.*

**Interpretacja:** wynik stanowi medianę z 30 prób dla każdej konfiguracji, co ogranicza wpływ przypadkowych szybkich lub późnych trafień. Dla tej samej wartości k prawdopodobieństwo dopasowania prefiksu jest zbliżone dla wszystkich trzech funkcji; różne liczby prób wynikają z konkretnych trafień. Również 30 powtórzeń nie stanowi porównania odporności na pełne kolizje ani precyzyjnego benchmarku szybkości samej funkcji hashującej.

## 1.3. Wpływ długości wspólnego ciągu bitów

Przy dopasowaniu do jednego, stałego prefiksu każdy nowy kandydat ma prawdopodobieństwo sukcesu około `1 / 2^k`. Stąd oczekiwana liczba obliczeń skrótu jest rzędu **2^k**; dodanie czterech bitów zwiększa tę wartość około **16 razy**. Dla dwóch modyfikowanych dokumentów można porównywać wiele prefiksów po obu stronach, dlatego koszt ma rząd wielkości **2^(k/2)** (efekt urodzinowy). Dokładne wyniki nie rosną idealnie monotonicznie z powodu losowości trafienia, narzutu programu oraz zmienności czasów wykonania.

![Mediana liczby prób przy dopasowaniu dokumentu A do stałego B](wyniki/figury/01_jeden_dokument_proby.png)

*Rys. 1. Liczba obliczonych hashy przy modyfikowaniu jednego dokumentu; oś Y jest liniowa.*

![Mediana liczby prób przy modyfikowaniu A i B](wyniki/figury/02_dwa_dokumenty_proby.png)

*Rys. 2. Liczba obliczonych hashy przy modyfikowaniu obu dokumentów.*

## 1.4. Wpływ wyboru funkcji skrótu na czas

Przy tym samym k MD5, SHA-1 i SHA-256 mają po **2^k potencjalnych prefiksów k-bitowych**. Różnice czasu zależą od wydajności algorytmu i biblioteki, liczby prób do trafienia oraz narzutu obliczeń w Pythonie. W szczególności nie należy interpretować szybszego pojedynczego trafienia jako dowodu większej słabości kryptograficznej.

**Wniosek:** wybór funkcji może zmieniać czas realizacji eksperymentu, lecz ten test nie pozwala porównać odporności na **pełne** kolizje. Wyniki czasu i liczby prób znajdują się w jednej tabeli w punkcie 1.2; nie powielano ich na dodatkowym wykresie.

## 1.5. Przewaga modyfikowania dwóch dokumentów

Dla jednego dokumentu trzeba trafić w konkretny prefiks B. Przy dwóch dokumentach wystarczy dowolny wspólny prefiks z dwóch zbiorów, co daje wiele potencjalnych dopasowań i pozwala wykorzystać atak urodzinowy. Przykładowo dla SHA-256 i k = 16 mediana wyniosła **44 728,5** prób w wariancie jednego dokumentu oraz **461,5** prób dla dwóch dokumentów (w tej serii ok. **96.9 raza** mniej). Wynik konkretnej próby nie musi pokrywać się z wartościami teoretycznymi, które opisują **średnie oczekiwania**, a nie gwarantowane liczby prób.

*Te same serie pomiarowe stanowią podstawę punktów 1.2–1.5; nie były to odrębne doświadczenia.*

## 1.6. Czy funkcjom skrótu można ufać?

Tak, jeśli stosuje się odpowiedni, współczesny algorytm i właściwy sposób weryfikacji. Znalezienie jednakowych 8–20 bitów początku skrótu nie oznacza znalezienia pełnej kolizji SHA-256. Sam hash nie uwierzytelnia autora danych — do tego służą m.in. podpis cyfrowy lub HMAC. Istotne jest także, aby wzorcowy hash pochodził z zaufanego źródła.

## 1.7. Znane problemy MD5 i funkcji SHA

**MD5** i **SHA-1** mają znane, praktyczne ataki na pełne kolizje i nie powinny być używane w nowych zastosowaniach wymagających odporności na kolizje. **SHA-256** z rodziny SHA-2 nie ma znanej praktycznej metody znalezienia pełnej kolizji. W niniejszych pomiarach nie wykorzystywano realnych kryptograficznych słabości MD5 ani SHA-1 — sprawdzano jedynie zgodność krótkich prefiksów, którą można uzyskać także w bezpiecznych funkcjach skrótu.

---

# 2. Wymiana klucza kryptograficznego — Diffie–Hellman

### Przebieg eksperymentu

Do praktycznej wymiany sekretu wykorzystano dwie osobne maszyny wirtualne: **Ubuntu Server** i **Kali Linux**. W OpenSSL wybrano standardową grupę finite-field Diffiego–Hellmana **`ffdhe2048`**, której publiczne parametry mają **2048 bitów**. Parametry grupy przygotowano na Ubuntu i przekazano Kali. Następnie każda strona wygenerowała **własną** parę kluczy: prywatny i publiczny.

![Parametry DH na Ubuntu](zrzuty/01_parametry_dh_ubuntu.png)

*Rys. 3. Wspólne parametry grupy `ffdhe2048` wygenerowane na Ubuntu.*

![Para kluczy na Ubuntu](zrzuty/02_klucze_ubuntu.png)

*Rys. 4. Generowanie klucza prywatnego i publicznego na Ubuntu Server.*

![Para kluczy na Kali](zrzuty/03_klucze_kali.png)

*Rys. 5. Generowanie analogicznej, ale niezależnej pary kluczy na Kali Linux.*

Przez `scp` przesłano **wyłącznie pliki z parametrami publicznymi oraz kluczami publicznymi**. Klucze prywatne pozostały na odpowiednich maszynach.

![Przesyłanie kluczy publicznych](zrzuty/04_wymiana_publicznych.png)

*Rys. 6. Wymiana publicznych części kluczy między klientami.*

Na Ubuntu obliczono sekret na podstawie klucza prywatnego Ubuntu i publicznego klucza Kali; na Kali — na podstawie klucza prywatnego Kali i publicznego klucza Ubuntu. Użyto `openssl pkeyutl -derive`. Uzyskano pliki `ubuntu_secret.bin` i `kali_secret.bin` o długości **256 bajtów**.

![Sekret na Ubuntu](zrzuty/05_sekret_ubuntu.png)

*Rys. 7. Sekret wyznaczony na Ubuntu Server; wynik `wc -c` i zapis szesnastkowy `xxd`.*

![Sekret na Kali](zrzuty/06_sekret_kali.png)

*Rys. 8. Sekret wyznaczony na Kali Linux; widoczne również 256 bajtów oraz jego SHA-256.*

**Weryfikacja:** wynik bezpośredniego porównania plików binarnych poleceniem `cmp` to **`match`**. Oznacza to identyczność obu sekretów bajt po bajcie.

![Porównanie sekretów](zrzuty/07_porownanie_cmp.png)

*Rys. 9. Końcowe porównanie sekretów z Ubuntu i Kali — `match`.*

## 2.1. RSA czy Diffie–Hellman — co jest bezpieczniejsze?

Nie ma uniwersalnej odpowiedzi niezależnej od schematu i zastosowania. W RSA można dostarczyć losowy klucz sesyjny, szyfrując go kluczem publicznym odbiorcy. W DH strony **uzgadniają** wspólny sekret, nie przesyłając go wprost. Poprawnie uwierzytelniona, **efemeryczna** wymiana DH może zapewniać *forward secrecy* — późniejsze ujawnienie długoterminowego klucza uwierzytelniającego nie powinno ujawnić kluczy dawnych sesji. Statyczny transport klucza RSA z zasady takiej własności nie zapewnia. W obu przypadkach bezpieczeństwo zależy od prawidłowej implementacji i uwierzytelnienia stron.

## 2.2. Jakie ryzyko występuje w DH?

Najbardziej znanym zagrożeniem jest atak **man-in-the-middle**, gdy napastnik podmienia klucze publiczne i uzgadnia odrębny sekret z każdą stroną. Sam mechanizm DH **nie uwierzytelnia tożsamości** rozmówcy. W rzeczywistych systemach powinien być łączony z uwierzytelnieniem, np. podpisami i certyfikatami. Znaczenie mają też wiarygodne parametry, walidacja kluczy i bezpieczne generowanie liczb losowych.

## 2.3. Inne sposoby uzgadniania lub przekazywania klucza

Do uzgadniania sekretu można wykorzystać **ECDH/X25519** (wymianę opartą na krzywych eliptycznych), protokoły **PAKE** przeznaczone do uzgadniania z użyciem wspólnego hasła czy nowsze mechanizmy **KEM**, w tym postkwantowe. Alternatywą jest także bezpieczne **przekazanie** klucza sesyjnego przy użyciu szyfrowania asymetrycznego, np. RSA-OAEP — to jednak transport, nie uzgadnianie w sensie DH.

## 2.4. Które elementy DH nie są przesyłane?

**Klucze prywatne** obu stron oraz wynikowy wspólny sekret **nie są przesyłane**. Publiczne parametry DH i klucze publiczne mogą być przekazywane drugiej stronie. Każdy klient lokalnie oblicza sekret z własnego klucza prywatnego oraz klucza publicznego drugiego klienta. Dzięki temu sam kanał wymiany danych publicznych nie przenosi sekretu, ale nadal wymaga ochrony przed podszyciem się.

## 2.5. Sprawdzenie zgodności uzgodnionych kluczy

W eksperymencie każda strona obliczyła wspólny sekret o długości **256 bajtów (2048 bitów)**. Na Kali odczytano SHA-256 pliku z sekretem:

`a6d6a9b1c7d050c2236bd602a0da262d0a3823ddd2a35f8e387f5e0c284e958b`

Za pomocą SSH pobrano strumień sekretu z Ubuntu i porównano go lokalnie z sekretem Kali. Polecenie `cmp` zakończyło się komunikatem **`match`** — pliki są identyczne.

**Treść uzgodnionego sekretu testowego (hex; osiem wierszy po 32 bajty):**

```text
6c19a7ab8f2a513f03960af0928f466c30368971355ca46ef53c6b280289df59
b421aa64385aa147b28774edbc2060a2a351d7efc6cf5fa1cb078ad10ab15610
fabbbc08b7d5993a7e794c08e7d7d3b67d307ef28727d320d0087cbf5c4b409d
17910ab963eae8ec4d2b3275435800201e035f3ae9cb32af4368049eb85d83e6
dc23c74bb21430ba60741991af8aa11e0641fc0d0963f2de44839468343b38da
b0cea14aa0984d4ccd34a46d74aa16eb3eb2462d7f9a0d4416a37fcd5fc16de1
ae1856a5415d2e500119e7ae17c55277f236ff50323634caa394c5d52fb61953
2f58596d1ec9adf9a922717c577f2c81f03e2f2b00e6cb7a14a9c7a3df8796ea
```

Pełną wartość odtworzono z załączonego zrzutu ekranu `xxd` i dodatkowo sprawdzono, że zdekodowany ciąg ma **256 bajtów**, a jego SHA-256 jest zgodny z wynikiem widocznym na Kali. Wartość dotyczy wyłącznie laboratoryjnego sekretu testowego — jej ujawnienie w raporcie oznacza, że nie może być wykorzystana do ochrony rzeczywistych danych.

**Wniosek:** protokół Diffiego–Hellmana umożliwił dwóm niezależnym klientom obliczenie dokładnie tego samego sekretu bez przesyłania kluczy prywatnych i samego sekretu w ramach wymiany DH.

---



## Wnioski końcowe

Na podstawie **720 nowych pomiarów (30 powtórzeń każdej konfiguracji)** dla zastąpionych tekstów A i B stwierdzono, że koszt uzyskania dłuższego wspólnego prefiksu rośnie bardzo szybko, a umożliwienie modyfikowania dwóch dokumentów zmniejsza spodziewaną liczbę prób dzięki efektowi urodzinowemu. Pomiar pojedynczego trafienia jest zmienny i nie stanowi samodzielnego dowodu statystycznego. Żaden z eksperymentów nie oznacza pełnego złamania SHA-256.

W **wcześniejszym eksperymencie OpenSSL** Ubuntu Server i Kali Linux wyznaczyły jednakowy 256-bajtowy sekret DH (co potwierdzono `cmp`). Dowodzi to poprawności wymiany w warunkach laboratoryjnych, ale nieuwierzytelnione DH nie chroni samo z siebie przed podszyciem się pod uczestnika.

**Załączniki:** dokumenty A/B, 720 surowych pomiarów CSV, 3 wykresy, przykłady znalezionych dopasowań, zachowane zrzuty eksperymentu DH, skrypt pomiarowy i instrukcja.
