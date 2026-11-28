# LAB6 — powtórka do obrony

## 1.1. Co robiłem?
Przygotowałem dwa różne pliki i próbowałem znaleźć ich modyfikacje, których skróty mają **takie same pierwsze k bitów**. To celowo skrócone porównanie, nie pełna kolizja SHA-256.

## 1.2. Co zmieniałem?
Algorytm MD5/SHA-1/SHA-256 oraz liczbę k=8,12,16,20 jednakowych początkowych bitów. Dodatkowo porównałem dwa sposoby modyfikowania dokumentów.

## 1.3. Dlaczego czas rośnie?
Przy dopasowaniu do stałego dokumentu oczekujemy około 2^k prób. Dodanie 4 bitów zwiększa oczekiwaną liczbę prób 16-krotnie. Liczba rzeczywistych prób losowo się waha.

## 1.4. Czy wybór funkcji ma znaczenie?
Tak dla czasu pojedynczego obliczenia, ale dla idealnych k-bitowych prefiksów oczekiwana liczba kandydatów jest podobna niezależnie od nazwy hash. Czas zależy również od Pythona i komputera.

## 1.5. Dlaczego dwa dokumenty pomagają?
Przy jednym dokumencie szukam konkretnego prefiksu: około 2^k prób. Przy dwóch buduję dwie grupy skrótów, dzięki czemu mogę znaleźć dowolną zgodną parę: koszt rzędu 2^(k/2). To tzw. atak urodzinowy.

## 1.6. Czy hash zapewnia autentyczność?
Sam hash może ujawnić zmianę danych, jeśli mamy zaufaną wartość kontrolną, ale nie potwierdza tożsamości nadawcy. Do uwierzytelnienia potrzeba np. HMAC lub podpisu cyfrowego.

## 1.7. Jak rozróżnić MD5, SHA-1 i SHA-256?
MD5 i SHA-1 są znane z praktycznych pełnych kolizji i nie są zalecane do zastosowań wymagających odporności na kolizje. SHA-256 pozostaje standardową, bezpieczną funkcją skrótu. Krótkie zgodności prefiksów z laboratorium nie dowodzą, że złamaliśmy SHA-256.

## 2. DH — co robiłem na VM?
Na Ubuntu i Kali ustaliłem identyczne publiczne parametry DH. Każda maszyna niezależnie wygenerowała własną parę kluczy. Przesłałem jedynie publiczne klucze. Używając własnego prywatnego i cudzego publicznego klucza, obie maszyny obliczyły ten sam sekret. Potwierdziłem wynik `cmp` i `xxd`.

## 2.1. RSA vs DH?
RSA może służyć do transportowania klucza sesyjnego, a DH do jego wspólnego uzgodnienia. Efemeryczny i uwierzytelniony DH może zapewnić forward secrecy. Nie ma uczciwego porównania bezpieczeństwa bez określenia parametrów i protokołu.

## 2.2. Najważniejszy atak?
Man-in-the-middle, czyli podmiana kluczy publicznych przez osobę trzecią. Sam DH nie uwierzytelnia stron.

## 2.3. Inne mechanizmy?
ECDH / X25519, protokoły PAKE i KEM.

## 2.4. Co jest tajne?
Prywatne klucze obu stron i wyliczony sekret. Przesyła się wyłącznie parametry i klucze publiczne.

## 2.5. Co udowadnia identyczny wynik?
Że obie maszyny, mimo odrębnych kluczy prywatnych, wyliczyły wspólną wartość. Nie dowodzi to jednak samo przez się uwierzytelnienia drugiej strony.


## Aktualna seria — 30 powtórzeń

- Dwa oryginalne teksty wejściowe: dokument A 180 B, dokument B 495 B (UTF-8).
- 720 wyników: 3 funkcje × 4 długości × 2 metody × 30 powtórzeń.
- Mediany SHA-256 dla k=16: jeden dokument **44 728,5** próby, dwa dokumenty **461,5** próby — stosunek około **96,9×**.
- Mediany SHA-256 dla k=20: jeden dokument **705 143,5** próby, dwa dokumenty **1 845** prób — stosunek około **382,2×**.
- Wartości połówkowe są normalne: mediana z 30 liczb całkowitych to średnia 15. i 16. wyniku.
- Pomimo 30 powtórzeń nie należy wnioskować, który algorytm jest najsłabszy z krótkich prefiksów.
- Część DH pochodzi z poprzedniego doświadczenia na VM i nie była ponawiana.
