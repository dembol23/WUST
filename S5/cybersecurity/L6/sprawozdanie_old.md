# LABORATORIUM NR 6

## Jednokierunkowe funkcje skrótu i algorytmy wymiany klucza

**Autor:** Wiktor Dembny, nr indeksu 284317  

# 1. Jednokierunkowe funkcje skrótu

## Metodyka i dokumenty wejściowe

**Dokument A** (180 bajtów UTF-8):

> Wspaniały to był rok, nie zapomnę go nigdy. A czego sobie życzę w 97? Tego samego co w 96. Dużo pieniędzy miałem, dużo wódki piłem, bo bardzo ją lubię, i dużo spałem

**Dokument B** (495 bajtów UTF-8):

> Czy panowie muszą tak napierdalać od bladego świtu?! Że nie podbijam karty na zakładzie o siódmej rano, to już w waszym robolskim mniemaniu muszę być nierobem?! Już możecie inteligentowi jebać po uszach od brzasku! Żeby se czasem kałamarz nie pospał godzinkę dłużej kapkę od was, skoro zasnął dopiero nad ranem! I żeby się kompletnie spalił w blokach już na starcie! Grunt, że, kurwa, inteligent załatwiony na dzień cały! Wrócicie napierdalać jak siądę do pracy!

Aby tworzyć różne wiadomości bez zmiany cytowanej wypowiedzi, program dopisywał do dokumentów **znacznik laboratoryjny z numerem wariantu**. Modyfikacje występowały wyłącznie w dopisywanym sufiksie. Pierwotna treść pozostawała nienaruszona.

## 1.1. Próba ataku na funkcję skrótu

**Jeden modyfikowany dokument:** program znalazł dopasowanie po **15 362** obliczeniach skrótu w **0.008997 s**. Wspólny prefiks: `a6c6`.

- Hash A: `a6c6fd3cc46ed8519e81dafc425c2d2b7c474bae25da2bfdf22653bee84d55b4`.
- Hash B: `a6c60ab2550a9846c78579275c9d1a366bd7bcd5059c05b55924e95847682783`.

**Dwa modyfikowane dokumenty:** dopasowanie znaleziono po **766** obliczeniach skrótu w **0.000561 s**. Wspólny prefiks: `23ea`.

- Hash A: `23ea4e737b2463a6ba5ec5d94ae075eca908d66ceb28a4cd7b798e49ef475f6e`.
- Hash B: `23ea618d22d34bccaa9cac4d489efccfd9714286aeb9158ac72428e260667aa4`.

## 1.2. Różne konfiguracje ataku

| Algorytm | k [bit] | Jeden dok.: próby | Jeden dok.: czas [s] | Dwa dok.: próby | Dwa dok.: czas [s] | Stosunek liczby prób |
| --- | --- | --- | --- | --- | --- | --- |
| MD5 | 8 | 153 | 0.000134 | 32 | 0.000042 | 4.7× |
| MD5 | 12 | 2,014 | 0.001616 | 108 | 0.000143 | 18.7× |
| MD5 | 16 | 53,370 | 0.043175 | 451 | 0.000530 | 118.3× |
| MD5 | 20 | 859,056 | 0.711788 | 1,470 | 0.001735 | 584.2× |
| SHA1 | 8 | 170 | 0.000107 | 32 | 0.000029 | 5.4× |
| SHA1 | 12 | 2,652 | 0.001581 | 106 | 0.000086 | 24.9× |
| SHA1 | 16 | 68,731 | 0.041049 | 440 | 0.000335 | 156.0× |
| SHA1 | 20 | 783,530 | 0.469688 | 1,786 | 0.001364 | 438.7× |
| SHA256 | 8 | 178 | 0.000118 | 31 | 0.000030 | 5.8× |
| SHA256 | 12 | 3,248 | 0.001974 | 102 | 0.000086 | 31.8× |
| SHA256 | 16 | 44,728 | 0.026374 | 462 | 0.000373 | 96.9× |
| SHA256 | 20 | 705,144 | 0.412602 | 1,845 | 0.001373 | 382.2× |


**Interpretacja:** dla tej samej wartości k prawdopodobieństwo dopasowania prefiksu jest zbliżone dla wszystkich trzech funkcji; różne liczby prób wynikają z konkretnych trafień. Same wyniki z trzech powtórzeń nie wystarczają do precyzyjnego rankingu wydajności algorytmów.

## 1.3. Wpływ długości wspólnego ciągu bitów

![Mediana liczby prób przy dopasowaniu dokumentu A do stałego B](wyniki/figury/01_jeden_dokument_proby.png)

![Mediana liczby prób przy modyfikowaniu A i B](wyniki/figury/02_dwa_dokumenty_proby.png)

## 1.4. Wpływ wyboru funkcji skrótu na czas

![Mediany czasu ataku dla MD5, SHA-1 i SHA-256](wyniki/figury/03_algorytmy_czasy.png)

**Wniosek:** wybór funkcji może zmieniać czas realizacji eksperymentu, lecz ten test nie pozwala porównać odporności na **pełne** kolizje.

## 1.5. Przewaga modyfikowania dwóch dokumentów

Dla jednego dokumentu trzeba trafić w konkretny prefiks B. Przy dwóch dokumentach wystarczy dowolny wspólny prefiks z dwóch zbiorów, co daje wiele potencjalnych dopasowań.

## 1.6. Czy funkcjom skrótu można ufać?

Tak, jeśli stosuje się odpowiedni, współczesny algorytm i właściwy sposób weryfikacji. Znalezienie jednakowych 8–20 bitów początku skrótu nie oznacza znalezienia pełnej kolizji SHA-256. Sam hash nie uwierzytelnia autora danych — do tego służą m.in. podpis cyfrowy lub HMAC. Istotne jest także, aby wzorcowy hash pochodził z zaufanego źródła.

## 1.7. Znane problemy MD5 i funkcji SHA

**MD5** i **SHA-1** mają znane, praktyczne ataki na pełne kolizje i nie powinny być używane w nowych zastosowaniach wymagających odporności na kolizje. **SHA-256** z rodziny SHA-2 nie ma znanej praktycznej metody znalezienia pełnej kolizji.

---

# 2. Wymiana klucza kryptograficznego — Diffie–Hellman

### Przebieg eksperymentu

![Parametry DH na Ubuntu](zrzuty/01_parametry_dh_ubuntu.png)

*Rys. 4. Wspólne parametry grupy `ffdhe2048` wygenerowane na Ubuntu.*

![Para kluczy na Ubuntu](zrzuty/02_klucze_ubuntu.png)

*Rys. 5. Generowanie klucza prywatnego i publicznego na Ubuntu Server.*

![Para kluczy na Kali](zrzuty/03_klucze_kali.png)

*Rys. 6. Generowanie analogicznej, ale niezależnej pary kluczy na Kali Linux.*

Przez `scp` przesłano **wyłącznie pliki z parametrami publicznymi oraz kluczami publicznymi**. Klucze prywatne pozostały na odpowiednich maszynach.

![Przesyłanie kluczy publicznych](zrzuty/04_wymiana_publicznych.png)

*Rys. 7. Wymiana publicznych części kluczy między klientami.*

Na Ubuntu obliczono sekret na podstawie klucza prywatnego Ubuntu i publicznego klucza Kali; na Kali — na podstawie klucza prywatnego Kali i publicznego klucza Ubuntu. Użyto `openssl pkeyutl -derive`. Uzyskano pliki `ubuntu_secret.bin` i `kali_secret.bin` o długości **256 bajtów**.

![Sekret na Ubuntu](zrzuty/05_sekret_ubuntu.png)

*Rys. 8. Sekret wyznaczony na Ubuntu Server; wynik `wc -c` i zapis szesnastkowy `xxd`.*

![Sekret na Kali](zrzuty/06_sekret_kali.png)

*Rys. 9. Sekret wyznaczony na Kali Linux; widoczne również 256 bajtów oraz jego SHA-256.*

**Weryfikacja:** wynik bezpośredniego porównania plików binarnych poleceniem `cmp` to **`match`**. Oznacza to identyczność obu sekretów bajt po bajcie.

![Porównanie sekretów](zrzuty/07_porownanie_cmp.png)

*Rys. 10. Końcowe porównanie sekretów z Ubuntu i Kali — `match`.*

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
