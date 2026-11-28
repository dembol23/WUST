# Cyberbezpieczeństwo — laboratorium nr 6

**Temat:** Jednokierunkowe funkcje skrótu i wymiana klucza Diffiego–Hellmana  
**Autor:** [imię, nazwisko, numer indeksu]  
**Data:** [data wykonywania ćwiczenia]

## Metodologia i ważne ograniczenie

Część 1.1–1.5 zrealizowano **w Pythonie zamiast w interfejsie CrypTool** za pomocą biblioteki standardowej `hashlib`. Zbadano zgodność **pierwszych k bitów** skrótów; nie są to pełne kolizje kryptograficzne MD5, SHA-1 ani SHA-256. Przeprowadzono 30 powtórzeń dla każdej kombinacji algorytmu i długości zgodnego prefiksu. Każda próba wykorzystywała osobną serię modyfikacji dokumentów, a czas mierzono funkcją `time.perf_counter()`. Mierzony czas obejmuje także wykonanie kodu Pythona oraz obsługę struktury danych, a nie samo obliczenie skrótu.

Dokument A: `A.txt`, 180 B.  
Dokument B: `B.txt`, 495 B.  
Badane algorytmy: MD5, SHA1, SHA256.  
Wartości k: 8, 12, 16, 20 bitów.  
Środowisko pomiaru: Python 3.11.9, Darwin arm64.

W wariancie **jednego dokumentu** modyfikowano wyłącznie dokument A, aż k-bitowy prefiks jego skrótu był równy prefiksowi stałego dokumentu B (częściowe dopasowanie do celu, nie pełna kolizja). W wariancie **dwóch dokumentów** tworzono warianty obu dokumentów i wyszukiwano k-bitowy prefiks występujący w obu zbiorach (mechanizm ataku urodzinowego). Modyfikacja polegała na dopisaniu odrębnego znacznika testowego. Liczbą prób jest liczba obliczonych hashy.

## 1.1. Próba ataku na funkcję skrótu

Utworzono dwa różne dokumenty. Program tworzył ich zmodyfikowane wersje i sprawdzał, czy pierwsze k bitów skrótów są identyczne. Ponieważ k jest mniejsze niż pełna długość hashy, wynik oznacza **kolizję skróconą do k bitów**, a nie kolizję pełnych wartości funkcji.

Przykład jednego modyfikowanego dokumentu dla SHA256 i k=16: liczba prób = **15362**, czas = **0.009728 s**. Wspólny prefiks: `a6c6`. Pełny skrót A: `a6c6fd3cc46ed8519e81dafc425c2d2b7c474bae25da2bfdf22653bee84d55b4`; pełny skrót B: `a6c60ab2550a9846c78579275c9d1a366bd7bcd5059c05b55924e95847682783`. Przykładowe pliki zapisano w `dowody/`.

Przykład modyfikowania obu dokumentów dla SHA256 i k=16: liczba prób = **766**, czas = **0.000561 s**. Wspólny prefiks: `23ea`. Pełne skróty A i B pozostają różne.

## 1.2. Wpływ parametrów eksperymentu

Zmieniano funkcję skrótu i liczbę bitów k, które musiały być jednakowe. Poniższe wartości są medianami z udanych powtórzeń. Puste pola oznaczają brak znalezienia dopasowania w ustalonym limicie prób (nie należy interpretować ich jako dowodu bezpieczeństwa).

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

## 1.3. Jak rośnie czas ataku wraz z k?

Przy dopasowaniu do stałego celu oczekiwana liczba prób jest rzędu **2^k**. Każdy dodatkowy bit podwaja przestrzeń, a dodatkowe 4 bity zwiększają oczekiwany koszt około 16 razy. W wariancie dwóch modyfikowanych dokumentów liczba obliczeń potrzebnych do znalezienia zgodności skróconego prefiksu jest rzędu **2^(k/2)** (paradoks urodzinowy). Konkretne czasy zależą od losowości dopasowań, algorytmu i kosztów implementacji.

![Liczba prób — jeden dokument](figury/01_jeden_dokument_proby.png)

![Liczba prób — dwa dokumenty](figury/02_dwa_dokumenty_proby.png)

## 1.4. Czy wybór funkcji skrótu ma wpływ na czas?

Dla ustalonego k przestrzeń k-bitowych prefiksów ma identyczną liczbę możliwości w MD5, SHA-1 i SHA-256 (przy założeniu prawidłowo zachowujących się prefiksów). Rzeczywisty czas zależy jednak od wydajności konkretnego algorytmu, implementacji `hashlib`, sprzętu i narzutu Pythona. Wyniki krótkich pomiarów nie dowodzą, że dany algorytm ma mniejszą odporność kryptograficzną; obliczono jedynie **częściowe zderzenia prefiksów**.

![Porównanie czasów dla algorytmów](figury/03_algorytmy_czasy.png)

## 1.5. Dlaczego modyfikacja dwóch dokumentów jest skuteczniejsza?

W przypadku modyfikacji jednego dokumentu poszukuje się zgodności z ustalonym prefiksem drugiego dokumentu. Szansa dopasowania pojedynczego k-bitowego skrótu wynosi około 1/2^k. Jeśli można modyfikować oba dokumenty, powstają dwa zbiory skrótów i można porównywać każdy element pierwszego z każdym elementem drugiego. Dlatego dzięki efektowi urodzinowemu oczekiwana liczba prób rośnie znacznie wolniej. Ceną jest zużycie pamięci na zapamiętanie prefiksów.

## 1.6. Czy możemy ufać funkcjom skrótu?

Tak, pod warunkiem doboru współczesnej, poprawnie zaimplementowanej funkcji do właściwego zastosowania. Pokazanie zgodności 8–20 bitów prefiksu nie świadczy o znalezieniu kolizji pełnego SHA-256 (256 bitów). Należy oddzielić **integralność** od **uwierzytelnienia nadawcy**: sam hash bez tajnego klucza nie potwierdza, kto stworzył wiadomość; do tego używa się np. HMAC albo podpisu cyfrowego.

## 1.7. Jakie problemy zidentyfikowano dla MD5 i SHA?

Dla **MD5** znane są praktyczne ataki pozwalające tworzyć pełne kolizje, więc nie należy używać go do zastosowań wymagających odporności na kolizje (np. podpisy dokumentów). **SHA-1** również ma wykazane praktyczne kolizje i jest przestarzały dla nowych zastosowań tego rodzaju. Nie należy utożsamiać SHA-1 z rodziną **SHA-2**, do której należy SHA-256 — nie ma znanej praktycznej metody generowania pełnych kolizji SHA-256. W eksperymencie porównywano zgodność krótkich prefiksów, nie wykorzystywano historycznych ataków na pełny MD5 ani SHA-1.

---

## 2. Wymiana klucza kryptograficznego — Diffie–Hellman

**Przebieg praktycznego ćwiczenia na Kali i Ubuntu Server:** patrz `INSTRUKCJA_VM.md`. Poniższe pola wymagają uzupełnienia po własnym uruchomieniu OpenSSL na **dwóch maszynach wirtualnych**. Nie przedstawiamy ich jako wykonanych automatycznie w Pythonie.

**Uzgodniona grupa/parametry:** ffdhe2048 (moduł grupy 2048-bitowej).  
**Klucz publiczny Ubuntu:** plik `ubuntu_public.pem` (początek: [uzupełnij]).  
**Klucz publiczny Kali:** plik `kali_public.pem` (początek: [uzupełnij]).  
**Wynik porównania sekretów:** [TAK/NIE, dowód z terminala].  
**Uzgodniony tajny klucz (hex, wyłącznie klucz testowy):** [wklej wynik `xxd -p -c 256 ubuntu_secret.bin` lub jego pełny odpowiednik z Kali].

### 2.1. RSA a DH — który sposób wymiany jest bezpieczniejszy?

Nie ma jednej odpowiedzi niezależnej od sposobu użycia. W klasycznym RSA można przekazać losowy klucz sesyjny zaszyfrowany kluczem publicznym odbiorcy. W DH strony wspólnie wyznaczają sekret bez przesyłania go bezpośrednio. Efemeryczny, poprawnie **uwierzytelniony** DH może zapewniać poufność przekazanych wcześniej sesji (forward secrecy), czego sam statyczny transport klucza RSA nie zapewnia. Oba mechanizmy wymagają poprawnej implementacji i odpowiedniej ochrony przed podszyciem się.

### 2.2. Jakie jest ryzyko przy DH?

Podstawowym zagrożeniem dla nieuwierzytelnionego DH jest atak **man-in-the-middle**: napastnik podmienia przekazywane klucze publiczne i osobno uzgadnia sekrety z każdą ze stron. Dlatego samo DH nie potwierdza tożsamości rozmówcy. Potrzebne jest uwierzytelnienie, np. podpisy cyfrowe i certyfikaty. Istotne są również walidacja parametrów i kluczy publicznych, jakość losowości oraz ochrona kluczy prywatnych.

### 2.3. Inne metody uzgadniania wspólnego klucza

Można wykorzystać ECDH/X25519, protokoły uzgadniania uwierzytelnione (np. odpowiednie protokoły PAKE dla wspólnego hasła) lub mechanizmy enkapsulacji klucza KEM, w tym rozwiązania postkwantowe. Wspólny sekret można także bezpiecznie przekazać z użyciem klucza publicznego odbiorcy, ale nie jest to to samo co uzgadnianie DH.

### 2.4. Co nie jest przesyłane w DH?

**Prywatne wykładniki (klucze prywatne) obu stron i sam uzgodniony sekret** nie są wysyłane w zwykłej wymianie DH. Wymienia się parametry publiczne i klucze publiczne. Każda strona oblicza sekret lokalnie z użyciem własnego klucza prywatnego oraz publicznego klucza drugiej strony.

### 2.5. Czy klucze z obu maszyn są identyczne?

Po wywołaniu `openssl pkeyutl -derive` porównaj pliki binarne lub ich odciski. Do sprawozdania dołącz polecenie weryfikacyjne i wynik. Instrukcja wymaga również pokazania zawartości **testowego** sekretu. Nie publikuj sekretów prawdziwych systemów.

---

## Wnioski końcowe

W części z funkcjami skrótu zaobserwowano wzrost kosztu znalezienia częściowej zgodności przy zwiększaniu liczby wymaganych bitów. Modyfikacja dwóch dokumentów pozwala wykorzystać efekt urodzinowy, co zmniejsza oczekiwaną liczbę prób względem dopasowania do stałego celu. Wyniki nie oznaczają złamania pełnych SHA-256/MD5/SHA-1. W części DH strony powinny otrzymać identyczny sekret bez przesyłania kluczy prywatnych; samo DH wymaga dodatkowego uwierzytelnienia, aby chronić przed podmianą kluczy publicznych.
