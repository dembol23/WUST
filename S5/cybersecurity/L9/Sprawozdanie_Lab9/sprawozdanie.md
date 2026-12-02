# Cyberbezpieczeństwo — Laboratorium nr 9
**Autor:** Wiktor Dembny, nr indeksu 284317  
**Temat:** Ochrona komunikacji

# 1. Konfiguracja środowiska

| Maszyna | Rola | Adres IP fizyczny | Adres IP w sieci VPN |
| :-- | :-- | :-- | :-- |
| Kali Linux | Serwer OpenVPN | `172.16.96.3` | `10.88.88.1` |
| Ubuntu A | Klient VPN, odbiorca danych | `172.16.96.4` | `10.88.88.2` |
| Ubuntu B | Klient VPN, nadawca danych | `172.16.96.5` | `10.88.88.3` |

Maszyny uruchomiono w VirtualBox. Sieć fizyczna wykorzystywała podsieć `172.16.96.0/24`, natomiast sieć VPN — `10.88.88.0/24`. Adresy VPN w tabeli odpowiadają początkowej konfiguracji oraz końcowym pomiarom.

## 1.1. Uruchomienie serwera VPN na Kali

Serwer OpenVPN uruchomiono jako usługę systemową:

```bash
sudo systemctl start openvpn-server@server.service
sudo systemctl status openvpn-server@server.service
```

![Rysunek 1. Status serwera OpenVPN na Kali — active (running) oraz Initialization Sequence Completed](sc/1.png)

## 1.2. Konfiguracja klientów Ubuntu A i Ubuntu B

W plikach `~/Desktop/VPN/clientA/client.ovpn` oraz `~/Desktop/VPN/clientB/client.ovpn` ustawiono adres serwera Kali i port UDP 1194. Każdy klient korzystał z własnego certyfikatu, klucza prywatnego oraz klucza `tls-crypt-v2`, a także ze wspólnego certyfikatu CA.

Przykładowe parametry początkowej konfiguracji klienta A:

```text
client
dev tun
proto udp
remote 172.16.96.3 1194
ca ca.crt
cert clientA.crt
key clientA.key
tls-crypt-v2 clientA-tc2.key
remote-cert-tls server
verify-x509-name kali-vpn-server name
data-ciphers AES-256-GCM:AES-128-GCM:CHACHA20-POLY1305
auth SHA1
```

![Rysunek 2. Plik konfiguracyjny client.ovpn klienta Ubuntu A](sc/2.png)

Na obu klientach, w odpowiednich katalogach, uruchomiono:

```bash
sudo openvpn --config client.ovpn
```

![Rysunek 3. Nawiązanie połączenia VPN przez Ubuntu A i przydzielenie adresu 10.88.88.2](sc/3.png)

![Rysunek 4. Nawiązanie połączenia VPN przez Ubuntu B i przydzielenie adresu 10.88.88.3](sc/4.png)

Logi zawierały komunikat `Initialization Sequence Completed`. Kanał kontrolny korzystał z TLS 1.3 i zestawu `TLS_AES_256_GCM_SHA384`, natomiast kanał danych z szyfru `AES-256-GCM`.

## 1.3. Weryfikacja komunikacji

Na obu klientach sprawdzono adresację interfejsu `tun0` oraz komunikację w obu kierunkach za pomocą poleceń `ifconfig tun0` i `ping`.

![Rysunek 5. Adresacja interfejsów tun0 oraz odpowiedzi ICMP pomiędzy klientami VPN](sc/5.png)

**Wniosek:** połączenie VPN umożliwiło komunikację pomiędzy klientami z wykorzystaniem wirtualnych adresów IP. W początkowym teście wystąpiła znaczna utrata pakietów (95,24% i 93,58%), jednak w końcowej fazie testu odpowiedzi ICMP docierały w obu kierunkach. Dalsze przesyłanie wiadomości i plików potwierdziło działanie połączenia.

# 2. Zadanie 1 — analiza komunikacji TLS

## 2.1. Przechwytywanie i analiza ruchu (1.1–1.3)

Na Ubuntu A uruchomiono Wireshark na fizycznym interfejsie `enp0s8`. Ruch TLS wygenerowano przy użyciu przeglądarki Firefox. W celu odfiltrowania komunikacji zastosowano filtr:

```text
tls
```

Przeanalizowano wiadomość `Server Hello`, w której serwer wskazuje uzgodnione parametry kryptograficzne.

![Rysunek 6. Wiadomość Server Hello — TLS 1.2 i zestaw TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256](sc/6.png)

| Parametr | Wartość |
| :-- | :-- |
| Wersja TLS | TLS 1.2 (`0x0303`) |
| Wiadomość handshake | Server Hello (2) |
| Zestaw kryptograficzny | `TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256` (`0xc02f`) |
| Uzgadnianie kluczy | ECDHE |
| Uwierzytelnianie serwera | RSA |
| Szyfrowanie i integralność danych | AES-128-GCM |
| Funkcja skrótu wykorzystywana przez PRF | SHA-256 |
| Port serwera | TCP 443 |

**Wniosek:** analiza wiadomości `Server Hello` pozwoliła ustalić wersję protokołu i wybrany zestaw kryptograficzny bez odszyfrowywania dalszej komunikacji. Przechwycony ruch HTTPS korzystał z TLS 1.2, niezależnie od wcześniej zaobserwowanego TLS 1.3 w kanale kontrolnym OpenVPN.

## 2.2. Odpowiedzi na pytania

### 1.4. Czy TLS i SSL to ten sam protokół?

Nie. TLS jest następcą SSL i realizuje podobne zadania, ale wykorzystuje nowsze mechanizmy kryptograficzne. SSL 2.0 i 3.0 są przestarzałe i nie powinny być używane. Określenie TLS/SSL bywa stosowane zbiorczo.

### 1.5. Co to jest TLS/SSL handshake?

Handshake to proces nawiązywania bezpiecznego połączenia, podczas którego klient i serwer uzgadniają wersję protokołu, parametry kryptograficzne i klucze sesyjne oraz uwierzytelniają serwer (opcjonalnie również klienta).

### 1.6. Co zapewnia protokół TLS/SSL? Podaj przykłady zastosowań.

TLS zapewnia poufność i integralność przesyłanych danych oraz uwierzytelnianie stron. Przykładami zastosowań są HTTPS, zabezpieczona komunikacja pocztowa (np. SMTP z TLS) oraz kanał kontrolny OpenVPN.

### 1.7. Które wersje protokołu są obecnie najpopularniejsze?

Współcześnie powszechnie stosowane są TLS 1.2 i TLS 1.3. Starsze wersje SSL i TLS 1.0/1.1 zostały wycofane z typowych bezpiecznych konfiguracji.

### 1.8. Która wersja zapewnia większe bezpieczeństwo i dlaczego?

TLS 1.3 — wyeliminowano w nim przestarzałe zestawy kryptograficzne, statyczną wymianę kluczy RSA oraz tryby CBC, pozostawiając szyfrowanie uwierzytelnione. TLS 1.2 może nadal zapewniać odpowiedni poziom bezpieczeństwa, jeśli jest właściwie skonfigurowany, czego przykładem jest przechwycony zestaw ECDHE z AES-GCM. Jego większą zaletą jest zgodność ze starszym oprogramowaniem.

### 1.9. Która wersja zapewnia wyższą wydajność?

TLS 1.3 zazwyczaj skraca pełny handshake z dwóch do jednej wymiany RTT, dzięki czemu szybciej rozpoczyna się przesyłanie danych aplikacji. Nie oznacza to automatycznie większej przepustowości każdego połączenia po zakończeniu handshake. Ograniczeniem TLS 1.3 może być brak zgodności ze starszymi klientami.

### 1.10. Która wersja protokołu została przechwycona?

TLS 1.2, co potwierdza wiadomość `Server Hello` i zestaw kryptograficzny `TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256` przedstawiony na rysunku 6. Sama wartość wersji rekordu `0x0303` nie byłaby wystarczająca do rozróżnienia TLS 1.2 i TLS 1.3, ponieważ nowszy protokół stosuje ją również dla zgodności wstecznej.

### 1.11. Z jakiego rodzaju wiadomości składa się uzgadnianie połączenia?

W pełnym handshake TLS 1.2 z ECDHE typowo występują: `Client Hello`, `Server Hello`, `Certificate`, `Server Key Exchange`, `Server Hello Done`, `Client Key Exchange`, `Change Cipher Spec` (osobny typ rekordu) oraz `Finished`. Przy uwierzytelnianiu klienta mogą pojawić się dodatkowe wiadomości. Na rysunku 6 bezpośrednio pokazano `Server Hello`; pozostałe elementy opisują typowy przebieg takiego połączenia. W TLS 1.3 struktura handshake jest zmieniona, a wiadomości po `Server Hello` są w większości szyfrowane.

### 1.12. Od czego zależy wersja używanego protokołu?

Od wersji obsługiwanych przez klienta i serwer, ich ustawień bezpieczeństwa oraz dostępnych bibliotek kryptograficznych. Strony uzgadniają wspólną wersję w trakcie handshake.

# 3. Zadanie 2 — komunikacja OpenVPN na interfejsie tun0

## 3.1. Przesłanie wiadomości za pomocą Netcat (2.1–2.2)

Na Ubuntu A rozpoczęto przechwytywanie ruchu na interfejsie wirtualnym `tun0`. Uruchomiono nasłuchiwanie na porcie TCP 7777:

```bash
nc -l -p 7777
```

Na Ubuntu B nawiązano połączenie z odbiorcą przez sieć VPN:

```bash
nc 10.88.88.2 7777
```

W terminalu nadawcy wpisano kilka wiadomości tekstowych, które zostały odebrane na Ubuntu A.

![Rysunek 7. Komunikacja Netcat pomiędzy Ubuntu A i Ubuntu B oraz przechwycony ruch TCP](sc/7.png)

## 3.2. Analiza komunikacji w Wiresharku (2.3–2.4)

Ruch odfiltrowano według portu TCP 7777, a następnie wykorzystano opcję *Follow → TCP Stream*, która umożliwia odtworzenie treści przesłanych wiadomości.

![Rysunek 8. Follow TCP Stream — odczyt wiadomości przesłanych przez Netcat](sc/8.png)

W wybranym pakiecie nr 8 (`PSH, ACK`) rozwinięto sekcję `Data`. Widoczne było 14 bajtów danych aplikacji, zawierających tekst `wiktor dembny` wraz ze znakiem nowej linii.

![Rysunek 9. Pakiet TCP przechwycony na tun0 — dane w postaci szesnastkowej i czytelnego tekstu](sc/9.png)

**Wniosek:** treść wiadomości przesyłanych za pomocą Netcat jest możliwa do odczytania na interfejsie `tun0`, ponieważ interfejs ten udostępnia pakiety przed zaszyfrowaniem po stronie nadawcy lub po odszyfrowaniu po stronie odbiorcy. Nie oznacza to, że dane są przesyłane przez fizyczną sieć w postaci jawnej.

# 4. Zadanie 3 — komunikacja OpenVPN na interfejsie fizycznym

## 4.1. Przechwycenie i analiza komunikacji (3.1–3.4)

Powtórzono przesyłanie wiadomości za pomocą Netcat, tym razem przechwytując ruch na fizycznym interfejsie `enp0s8` Ubuntu A. Pakiety zostały rozpoznane przez Wireshark jako OpenVPN (`P_DATA_V2`), przesyłane pomiędzy adresem serwera `172.16.96.3` i fizycznym adresem klienta `172.16.96.4` z wykorzystaniem UDP i portu serwera 1194.

![Rysunek 10. Przesyłanie wiadomości pomiędzy klientami i zaszyfrowane pakiety OpenVPN na interfejsie enp0s8](sc/10.png)

**Wniosek:** mimo że wiadomości były czytelne w terminalach Netcat, ich treść nie była możliwa do bezpośredniego odczytania z pakietów przechwyconych na fizycznym interfejsie. Jest to efekt szyfrowania danych w tunelu OpenVPN.

## 4.2. Odpowiedzi na pytania do zadań 2 i 3

### 3.5. Czy można odczytać wiadomość wysłaną przez Netcat?

Tak na interfejsie `tun0`, natomiast na fizycznym interfejsie `enp0s8` nie można jej bezpośrednio odczytać bez odszyfrowania danych OpenVPN.

### 3.6. Jaka jest charakterystyka przechwyconego ruchu na interfejsie sieci VPN i interfejsie hosta?

| Właściwość | Interfejs VPN (`tun0`) | Interfejs fizyczny (`enp0s8`) |
| :-- | :-- | :-- |
| Adresacja | `10.88.88.0/24` | `172.16.96.0/24` |
| Protokół obserwowany | TCP | UDP / OpenVPN |
| Port | 7777 | 1194 po stronie serwera VPN |
| Treść wiadomości | Jawna | Zaszyfrowana |

### 3.7. Jakie istotne informacje można zobaczyć analizując ruch w obu przypadkach?

Na interfejsie VPN można odczytać wewnętrzne adresy IP klientów, porty aplikacji, flagi TCP i treść wiadomości. Na interfejsie fizycznym widoczne są zewnętrzne adresy IP, porty UDP, długości pakietów, kierunek i częstotliwość ich przesyłania oraz zaszyfrowana zawartość. Szyfrowanie chroni treść komunikacji, ale nie ukrywa wszystkich metadanych ruchu.

# 5. Zadanie 4 — porównanie wydajności algorytmów szyfrowania

## 5.1. Przygotowanie pliku i środowiska (4.1–4.2)

Ze względu na brak obrazu ISO wskazanego w instrukcji na Ubuntu B wygenerowano plik testowy zawierający losowe dane o rozmiarze 900 MiB (943 718 400 bajtów). Ten sam plik wykorzystano we wszystkich pomiarach.

```bash
mkdir -p ~/Desktop/FILES
dd if=/dev/urandom of=~/Desktop/FILES/ubuntu.iso bs=1M count=900 status=progress
sha256sum ~/Desktop/FILES/ubuntu.iso
```

Podczas przygotowań wystąpił problem z uruchomieniem kilku procesów OpenVPN na klientach, co spowodowało utworzenie interfejsów `tun0` i `tun1` oraz konflikt adresacji. Po zatrzymaniu dodatkowych procesów i ponownym połączeniu klientów uzyskano poprawne przesyłanie pliku.

![Rysunek 11. Podwójne interfejsy VPN i konflikt adresów przed usunięciem problemu](sc/12.png)

Przykładowy ręczny transfer wykonano poleceniami:

Ubuntu A:

```bash
nc -l -p 7777 > test1.iso
```

Ubuntu B:

```bash
time nc -v -N 10.88.88.2 7777 < ubuntu.iso
```

![Rysunek 12. Próbny transfer pliku 900 MiB — 48,491 s oraz ruch OpenVPN przechwycony w Wiresharku](sc/11.png)

Wynik ręcznego transferu był pomiarem wstępnym i nie został wykorzystany w końcowej tabeli porównawczej.

## 5.2. Konfiguracje testowe i automatyzacja pomiarów (4.3)

W celu zapewnienia powtarzalnej procedury pomiary końcowe zautomatyzowano skryptem w Pythonie uruchamianym na Kali. Skrypt przez SSH zmieniał konfigurację serwera i obu klientów, restartował połączenia, potwierdzał negocjację szyfru, uruchamiał przechwytywanie i przesyłał plik za pomocą Netcat.

W OpenVPN 2.7 zastosowano `data-ciphers` zamiast samego `cipher`. We wszystkich konfiguracjach wyłączono DCO (`disable-dco`), aby porównać szyfry w jednakowych warunkach. Dla przestarzałych algorytmów DES zastosowano również `providers legacy default`.

| Test | `data-ciphers` | `auth` |
| :-- | :-- | :-- |
| 1 | AES-256-GCM | SHA512 |
| 2 | AES-128-CBC | SHA1 |
| 3 | DES-EDE-CBC | MD5 |
| 4 | DES-CBC | MD5 |

Ruch rejestrowano na `enp0s8` przy użyciu `dumpcap`, narzędzia przechwytującego wykorzystywanego przez Wireshark. Stosowano filtr przechwytywania `udp port 1194` i ograniczenie długości zapisywanego fragmentu ramki do 128 bajtów. Przykładowe polecenie:

```bash
dumpcap -i enp0s8 -f 'udp port 1194' -s 128 -w - > test.pcapng
```

Czas mierzono za pomocą `time` po stronie nadawcy, a poprawność odebranego pliku weryfikowano na podstawie rozmiaru i sumy SHA-256. W trakcie automatyzacji rozwiązano również problem z uprawnieniami do zapisu pliku przechwytywania, wykorzystując przekierowanie standardowego wyjścia `dumpcap` do pliku przez powłokę.

## 5.3. Wyniki pomiarów

| Szyfrowanie | Auth | Czas [s] | Średnia prędkość [MiB/s] | Przechwycone pakiety |
| :-- | :-- | --: | --: | --: |
| AES-256-GCM | SHA512 | 54,688 | 16,457 | 992 605 |
| AES-128-CBC | SHA1 | 69,172 | 13,011 | 1 022 101 |
| DES-EDE-CBC | MD5 | 123,071 | 7,313 | 1 041 457 |
| DES-CBC | MD5 | 82,628 | 10,892 | 1 033 615 |

Wszystkie cztery transfery zakończyły się statusem `OK`, a rozmiar odebranego pliku wynosił w każdym przypadku 943 718 400 bajtów. Suma SHA-256 pliku źródłowego i każdej odebranej kopii była identyczna:

```text
8f17e56a366f358f8442b40c47f2f9ea8606db2c2b4ced5d4e189b89ed94c081
```

Logi klientów potwierdziły rzeczywiście wynegocjowane parametry kanału danych:

```text
Data Channel: cipher 'AES-256-GCM'
Data Channel: cipher 'AES-128-CBC', auth 'SHA1'
Data Channel: cipher 'DES-EDE-CBC', auth 'MD5'
Data Channel: cipher 'DES-CBC', auth 'MD5'
```

W logach przechwytywania dla każdego pomiaru odnotowano 0 pakietów odrzuconych przez mechanizm przechwytywania. Nie jest to jednoznaczne z brakiem strat lub retransmisji w samej sieci.

**Dokumentacja wyników:** [results.csv](wyniki/results.csv), [plik źródłowy — rozmiar i suma kontrolna](wyniki/source.txt). Dodatkowo w katalogu `wyniki/` znajdują się oryginalne logi `transfer.txt`, `sha256.txt`, `vpn-A.txt`, `vpn-B.txt`, `server.txt` i `capture.txt` dla wszystkich czterech konfiguracji. Pliki PCAPNG z końcowych pomiarów nie zostały dołączone do przekazanego archiwum; rysunek 12 dokumentuje wcześniejszy test ręczny, a końcowe pomiary potwierdzają dołączone logi i CSV.

**Wniosek:** największą przepustowość uzyskano dla AES-256-GCM, a najmniejszą dla DES-EDE-CBC. Wszystkie konfiguracje umożliwiły poprawne przesłanie pliku. Wyniki dotyczą pojedynczych pomiarów wykonanych w konkretnym środowisku wirtualnym, nie stanowią więc uniwersalnego benchmarku algorytmów.

## 5.4. Odpowiedzi na pytania

### 4.4. Czy istnieje różnica w czasach przesyłania danych? Co może na nich wpłynąć?

Tak. AES-256-GCM przesłał plik w 54,688 s, natomiast DES-EDE-CBC potrzebował 123,071 s, czyli około 2,25 razy więcej czasu. Wpływ na wynik mogły mieć złożoność obliczeniowa szyfrów, dostępność sprzętowego wspomagania AES, dodatkowe operacje HMAC w trybie CBC, obciążenie procesora, sieci i dysku oraz narzut wirtualizacji i przechwytywania pakietów. Dla obu szyfrów DES logi OpenVPN wskazywały dodatkowo ograniczenie `reneg-bytes` do 64 MB, zmniejszające ilość danych przesyłanych przed renegocjacją kluczy w celu ograniczenia ryzyka SWEET32. Może to również zwiększać narzut transferu.

### 4.5. Co możemy powiedzieć o zastosowanych algorytmach szyfrowania i uwierzytelniania?

AES-256-GCM jest nowoczesnym szyfrem uwierzytelnionym (AEAD), zapewniającym jednocześnie poufność i integralność danych. Ustawienie `auth SHA512` nie oznacza dodatkowego HMAC dla kanału danych w trybie GCM. AES-128-CBC wykorzystuje silny szyfr blokowy, ale wymaga osobnego mechanizmu integralności — w badanej konfiguracji HMAC-SHA1.

DES-EDE-CBC wykorzystuje wariant wielokrotnego DES z dwoma niezależnymi kluczami, a DES-CBC ma efektywną długość klucza zaledwie 56 bitów. Oba szyfry wykorzystują bloki 64-bitowe i są przestarzałe. W logach pojawiły się ostrzeżenia o ryzyku ataków SWEET32. MD5 i SHA1 nie są zalecane w nowych rozwiązaniach ze względu na słabości kryptograficzne funkcji skrótu; podatność funkcji na kolizje nie oznacza jednak automatycznego złamania HMAC opartego na tej funkcji.

### 4.6. Który zestaw ustawień jest najgorszy, a który najlepszy pod względem bezpieczeństwa?

Najlepszym zestawem jest AES-256-GCM / SHA512, przede wszystkim dzięki nowoczesnemu szyfrowaniu uwierzytelnionemu AES-GCM. W badanym środowisku konfiguracja ta zapewniła również najwyższą przepustowość. Najgorszym zestawem jest DES-CBC / MD5, ze względu na krótki efektywny klucz DES, mały rozmiar bloku i przestarzałe mechanizmy kryptograficzne. Szyfrów DES użyto wyłącznie w ramach izolowanego eksperymentu laboratoryjnego.

# 6. Wnioski końcowe

Przeprowadzone ćwiczenie pozwoliło praktycznie porównać ochronę komunikacji realizowaną przez TLS i OpenVPN. Na przykładzie HTTPS zaobserwowano negocjację parametrów kryptograficznych TLS, a poprzez przechwytywanie pakietów Netcat na dwóch różnych interfejsach wykazano, że treść wiadomości pozostaje czytelna wewnątrz tunelu, natomiast na fizycznym interfejsie jest zaszyfrowana. Badanie wydajności pokazało ponadto, że stosowanie przestarzałych algorytmów nie musi oznaczać większej szybkości — najbezpieczniejsza z badanych konfiguracji uzyskała jednocześnie najlepszy wynik czasowy.
