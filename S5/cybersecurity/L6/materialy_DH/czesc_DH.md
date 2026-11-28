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

