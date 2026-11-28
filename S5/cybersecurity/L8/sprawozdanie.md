# Cyberbezpieczeństwo — Laboratorium nr 8
**Autor:** Wiktor Dembny, nr indeksu 284317

# 1. Konfiguracja środowiska

| Maszyna | Rola | Adres IP |
| :-- | :-- | :-- |
| Kali Linux | Atakujący | `192.168.1.134` |
| Ubuntu Server | Ofiara | `192.168.1.133` |
| Metasploitable2 | Serwer WWW z podatną aplikacją DVWA | `192.168.1.150` |
| Router/brama domyślna | — | `192.168.1.1` |

# 2. Przygotowanie ataku DNS spoofing

## 2.1. Edycja pliku `etter.dns`


```text
pwr.edu.pl      A   192.168.1.134
www.pwr.edu.pl  A   192.168.1.134
www.pwr.edu.pl  PTR 192.168.1.134
```

![Rysunek 1. Plik etter.dns z dopisanym wpisem przekierowującym domenę pwr.edu.pl](sc/1.png)

**Wniosek:** plugin `dns_spoof` działa na zasadzie statycznej listy podmian nazwa-adres, sprawdzanej przed przekazaniem prawdziwej odpowiedzi DNS do ofiary. Ponieważ DNS (bez rozszerzenia DNSSEC) nie posiada mechanizmu uwierzytelniania odpowiedzi, atakujący znajdujący się na drodze pakietów może podstawić dowolną odpowiedź.

## 2.2. Uruchomienie serwera WWW na Kali

Uruchomiono usługę Apache2, która miała posłużyć jako serwer wyświetlający sfałszowaną treść w miejsce prawdziwej witryny:

```bash
sudo service apache2 start
sudo service apache2 status
```

![Rysunek 2. Status usługi Apache2 (active/running) na Kali](sc/2.png)

**Wniosek:** do przeprowadzenia skutecznego DNS spoofingu nie wystarczy samo przekierowanie zapytania DNS — pod podstawionym adresem IP musi też działać usługa gotowa odpowiedzieć na żądanie HTTP, inaczej ofiara zobaczy błąd połączenia zamiast fałszywej treści.

# 3. Atak 1 — ARP poisoning i DNS spoofing (router ↔ Ubuntu)

## 3.1. Uruchomienie ataku

```bash
sudo ettercap -T -q -M arp:remote /192.168.1.1/ /192.168.1.133/ -P dns_spoof
```

Jako Target 1 wskazano router (`192.168.1.1`), jako Target 2 — maszynę ofiary Ubuntu (`192.168.1.133`), a dodatkowo od razu aktywowano plugin `dns_spoof`.

![Rysunek 3. Start ataku ARP poisoning (GROUP 1/2) oraz zmiana wpisu ARP dla bramy na maszynie Ubuntu](sc/3.png)

Po stronie Ubuntu polecenie `arp -a` wykonane przed i po rozpoczęciu ataku pokazało zmianę adresu MAC przypisanego do bramy domyślnej `192.168.1.1` — z prawdziwego adresu routera na adres karty sieciowej Kali.

## 3.2. Weryfikacja podmiany strony

Na maszynie ofiary (Ubuntu) otworzono w przeglądarce adres `pwr.edu.pl`. Zamiast prawdziwej witryny Politechniki Wrocławskiej wyświetlona została domyślna strona powitalna Apache2 serwowana z maszyny Kali.

![Rysunek 4. Przeglądarka na Ubuntu wyświetlająca sfałszowaną stronę pwr.edu.pl (Apache2 Debian Default Page) oraz log Ettercap z linią `dns_spoof: A [pwr.edu.pl] spoofed to [192.168.1.134]`](sc/4.png)

**Wniosek:** udało się jednocześnie wykonać dwa powiązane ataki: zatrucie ARP spowodowało, że cały ruch ofiary kierowany do bramy domyślnej przechodził przez maszynę atakującego, a plugin `dns_spoof` wykorzystał tę pozycję do podstawienia fałszywej odpowiedzi DNS. Efektem końcowym było przekierowanie użytkownika na kontrolowaną przez atakującego stronę, mimo że w pasku adresu przeglądarki widniała poprawna, zaufana nazwa domenowa.

# 4. Atak 2 — ARP poisoning (Ubuntu ↔ Metasploitable2) i przechwycenie logowania DVWA

## 4.1. Zmiana celów ataku

```bash
sudo ettercap -T -q -M arp:remote /192.168.1.133/ /192.168.1.150/
```

## 4.2. Próba logowania do DVWA i przechwycenie danych

Na Ubuntu w przeglądarce otwarto adres `http://192.168.1.150/dvwa` i podjęto próbę logowania z danymi `admin` / `haslo123` .

![Rysunek 5. Formularz logowania DVWA z wynikiem "Login failed" oraz log Ettercap z przechwyconymi danymi: USER: admin PASS: haslo123](sc/5.png)

Mimo komunikatu „Login failed” wyświetlonego w przeglądarce, w terminalu Ettercap na Kali pojawiła się linia:

```text
HTTP : 192.168.1.150:80 → USER: admin  PASS: haslo123  INFO: http://192.168.1.150/dvwa/
CONTENT: username=admin&password=haslo123&Login=Login
```

**Wniosek:** dane logowania zostały przechwycone w postaci jawnego tekstu, niezależnie od tego, czy były one poprawne z punktu widzenia aplikacji. Wynika to z faktu, że DVWA domyślnie korzysta z protokołu HTTP bez szyfrowania (brak TLS), a atakujący znajdujący się na drodze pakietów (dzięki ARP poisoning) może odczytać treść żądania POST w całości, w tym pola formularza.

# 5. Analiza ruchu w programie Wireshark

## 5.1. Przechwycenie żądania logowania HTTP

Na Kali uruchomiono Wireshark na interfejsie `eth0` podczas trwającego ataku ARP poisoning. Po wygenerowaniu ruchu (ponowne logowanie do DVWA na Ubuntu) odfiltrowano żądania HTTP i wykorzystano opcję *Follow → HTTP Stream*.

![Rysunek 6. Follow HTTP Stream — żądanie POST /dvwa/login.php zawierające dane username=admin&password=haslo123 w postaci jawnego tekstu](sc/7.png)

**Wniosek:** analiza strumienia TCP potwierdziła, że cała treść żądania HTTP, łącznie z danymi formularza logowania, jest przesyłana bez żadnego szyfrowania i w pełni czytelna dla każdego, kto ma dostęp do przechwyconego ruchu.

## 5.2. Próba połączenia SSH i porównanie z HTTP

Na Ubuntu podjęto próbę połączenia z Metasploitable2 przez SSH:

```bash
ssh msfadmin@192.168.1.150
```

Po nawiązaniu połączenia zarejestrowano ruch w Wiresharku, filtrując po protokole `ssh`:

![Rysunek 7. Ruch SSHv2 w Wiresharku — widoczna faza Key Exchange / Diffie-Hellman Group Exchange / New Keys, a następnie wyłącznie pakiety oznaczone jako Encrypted packet](sc/6.png)

**Wniosek:** w przeciwieństwie do ruchu HTTP, w ramach połączenia SSH widoczna jest jedynie faza negocjacji kluczy (wymiana Diffiego-Hellmana, komunikat „New Keys”), natomiast cała dalsza komunikacja — w tym wpisywane hasło i wykonywane polecenia — jest oznaczona jako `Encrypted packet` i pozostaje nieczytelna dla podsłuchującego, mimo identycznej pozycji ataku MitM jak w przypadku HTTP. Jest to bezpośrednia demonstracja praktycznej wartości szyfrowania end-to-end w obliczu aktywnego ataku na warstwę sieciową.

# 6. Zakończenie ataku i przywrócenie stanu sieci

Po zakończeniu wszystkich obserwacji zatrzymano proces Ettercap (`Ctrl+C`), co spowodowało automatyczne wysłanie prawidłowych komunikatów ARP do wcześniej zatrutych hostów (`RE-ARPing the victims...`). Następnie na maszynie ofiary ponownie sprawdzono tablicę ARP.

![Rysunek 8. Zatrzymanie ataku w Ettercap (RE-ARPing the victims, Unified sniffing was stopped) oraz zweryfikowana poprawna tablica ARP na Ubuntu po zakończeniu ćwiczenia](sc/8.png)

**Wniosek:** mechanizm ARP poisoning w Ettercap w trybie zdalnego sniffingu (`arp:remote`) przy prawidłowym zakończeniu procesu samoczynnie przywraca poprawne wpisy ARP u obu zaatakowanych stron, co jest istotne z punktu widzenia higieny prowadzenia takich ćwiczeń — pozwala uniknąć pozostawienia sieci w stanie zatrutym po zakończeniu testu.

# 7. Odpowiedzi na pytania

## I. Jaka jest różnica między aktywnymi i pasywnymi atakami MitM?

Atak pasywny polega wyłącznie na podsłuchiwaniu ruchu sieciowego bez jakiejkolwiek ingerencji w jego treść czy trasę — ofiara nie ma żadnego technicznego śladu wskazującego na obecność atakującego. Atak aktywny wymaga natomiast ingerencji w komunikację: w przeprowadzonym ćwiczeniu aktywnym elementem było zarówno zatrucie tablicy ARP (zmiana trasy ruchu), jak i podstawienie fałszywej odpowiedzi DNS (modyfikacja treści odpowiedzi) — oba działania pozostawiają możliwe do wykrycia ślady, takie jak nieoczekiwana zmiana wpisu w tablicy ARP zaobserwowana na Ubuntu.

## II. Jak zabezpieczyć swoją sieć przed atakami zatruwania ARP?

Do typowych mechanizmów obrony należą: statyczne wpisy ARP dla kluczowych urządzeń (eliminujące akceptację nieoczekiwanych aktualizacji), funkcje Dynamic ARP Inspection (DAI) dostępne na zarządzalnych przełącznikach sieciowych, segmentacja sieci ograniczająca zasięg potencjalnego ataku, uwierzytelnianie portów (np. 802.1X), a także narzędzia monitorujące zmiany w tablicach ARP (np. `arpwatch`), które mogłyby wykryć moment podmiany zaobserwowany w zadaniu 3.1.

## III. Dlaczego ważne jest, aby używać rozszerzeń DNSSEC w celu zapobiegania atakom polegającym na fałszowaniu DNS?

DNSSEC dodaje do odpowiedzi DNS podpis kryptograficzny powiązany z łańcuchem zaufania od serwerów głównych w dół, dzięki czemu klient jest w stanie zweryfikować, że otrzymana odpowiedź rzeczywiście pochodzi od uprawnionego serwera autorytatywnego dla danej domeny i nie została zmodyfikowana po drodze. W przeprowadzonym ataku fałszywy wpis `pwr.edu.pl A 192.168.1.134` nie posiadał żadnego ważnego podpisu — przy aktywnym DNSSEC po stronie klienta i domeny taka odpowiedź zostałaby odrzucona jako niezweryfikowana, co uniemożliwiłoby skuteczne przekierowanie ofiary.

## IV. Co to jest tryb monitorowania i jak można go używać do podsłuchiwania komunikacji sieciowej?

Tryb monitorowania (*monitor mode*) to tryb pracy karty sieciowej Wi-Fi, w którym odbiera ona wszystkie ramki obecne w eterze w swoim zasięgu, niezależnie od tego, czy są adresowane do danego urządzenia, oraz bez konieczności skojarzenia z punktem dostępowym. Jest to odpowiednik trybu *promiscuous* dla sieci bezprzewodowych i stosowany jest z narzędziami typu `airmon-ng` oraz analizatorami takimi jak Wireshark do pasywnego przechwytywania ramek 802.11, w tym np. procesu uwierzytelniania klientów z punktem dostępowym.
