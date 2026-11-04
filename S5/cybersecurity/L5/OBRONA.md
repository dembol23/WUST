# LAB5 – krótka ściąga do obrony (wersja bez 2.3–2.5)

## Algorytmy symetryczne

**Brute force:** sprawdzanie możliwych kluczy. Dla `k` nieznanych bitów mamy `2^k` prób, a jedna gwiazdka w instrukcji oznacza 4 nieznane bity = 16 możliwości.

**64, 128, 192, 256 bitów:** każdy dodatkowy bit podwaja przestrzeń kluczy. AES używa 128/192/256, a DES ma 56 efektywnych bitów.

**Czy pozycja nieznanych bitów ma znaczenie?** Nie zmienia liczby możliwych kluczy. W rzeczywistym pomiarze czas może się nieznacznie różnić ze względu na implementację.

**Czy brute force zawsze znajdzie właściwy klucz?** Przy kompletnym przeszukaniu i poprawnej weryfikacji testowymi parami TJ/TT — tak. Więcej nieznanych bitów zwiększa czas, nie pogarsza samej jakości odtworzenia.

**Czy większy kryptogram utrudnia atak?** Nie zwiększa przestrzeni kluczy. Może zwiększyć koszt sprawdzania każdego kandydata, jeśli porównujemy cały plik, ale może też dać więcej danych do analizy.

**Czy kompresja zwiększa bezpieczeństwo?** Sama nie. Zmienia rozmiar i statystykę danych; dla niektórych protokołów może nawet prowadzić do wycieków długości.

**Ile kluczy sprawdzimy przez rok przy 1 mln/s?** 31 536 000 000 000, czyli około 2^44,84.

## RSA

**Faktoryzacja:** rozłożenie `N = p × q` na liczby pierwsze. Poznanie `p` i `q` umożliwia wyliczenie klucza prywatnego RSA.

**Zadanie 2.1:** numer indeksu + rok + miesiąc + dzień + godzina + minuta tworzą jedną liczbę, którą program faktoryzuje.

**Zadanie 2.2:** przy dużych liczbach pierwsze występują przeciętnie rzadziej; koszt wyszukiwania zależy też od testu pierwszości i wielkości liczb.

**Czy RSA-2048 gwarantuje bezpieczeństwo?** Nie gwarantuje. Przy poprawnej generacji oferuje orientacyjnie 112 bitów bezpieczeństwa w klasycznym modelu. RSA-3072 odpowiada około 128 bitom.

**2.7 (teoria):** ujawnienie wystarczającej części czynnika `p` może umożliwić faktoryzację nawet dużego modułu `N`.

**2.8 (teoria):** przewidywalna wiadomość szyfrowana surowym RSA, bez OAEP, może być podatna na ataki odzyskujące krótki nieznany fragment.

**2.9 (teoria):** zbyt mały prywatny wykładnik `d` w RSA może pozwolić na ataki typu Wienera lub kratowe.

## Gotowa wypowiedź

> W LAB5 sprawdzałem brute force na AES i Camellii przy różnej liczbie oraz pozycji nieznanych bitów. Potwierdziłem wykładniczy wzrost przestrzeni kluczy i porównałem czas sprawdzania kandydatów. W części RSA rozłożyłem na czynniki liczbę utworzoną z numeru indeksu i czasu, a także badałem znajdowanie liczb pierwszych w różnych zakresach. Zadań 2.3–2.5 wymagających dodatkowych plików nie wykonywaliśmy. Pozostałe odpowiedzi dotyczące zagrożeń RSA mają charakter teoretyczny.
