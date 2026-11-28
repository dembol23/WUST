# LAB6 — instrukcja krok po kroku: Kali Linux + Ubuntu Server w VirtualBox

**Temat:** Jednokierunkowe funkcje skrótu i wymiana klucza Diffiego–Hellmana  
**Zakres tego poradnika:** przede wszystkim część **2. Wymiana klucza kryptograficznego**, z instrukcji laboratorium nr 6, punkty **2.1–2.5**. Na końcu przypomnienie, jak zachować wyniki z części 1 wykonanej w Pythonie.  
**Środowisko:** Mac z VirtualBox, dwie już zainstalowane maszyny: Kali i Ubuntu Server.  
**Cel:** obie VM samodzielnie obliczą taki sam sekret DH **bez przesyłania kluczy prywatnych**.

> **Zasada:** polecenia wykonuj na maszynie wskazanej w nagłówku. Nie kopiuj automatycznie przykładowych adresów ani nazw użytkowników — użyj swoich. Polecenia OpenSSL i wynik `cmp` musisz wykonać na swoich maszynach; poniżej nie ma wymyślonych wyników.

---

## 0. Co powinno znaleźć się w raporcie?

Po wykonaniu ćwiczenia powinieneś mieć:

- [ ] konfigurację dwóch VM w jednej sieci oraz ich adresy IP;
- [ ] informację o wersjach OpenSSL na Kali i Ubuntu;
- [ ] nazwę publicznej grupy DH (`ffdhe2048`, 2048 bitów);
- [ ] potwierdzenie wygenerowania **osobnych par kluczy** obu klientów;
- [ ] potwierdzenie wymiany **wyłącznie kluczy publicznych**;
- [ ] oba identyczne skróty SHA-256 uzgodnionych sekretów;
- [ ] wynik `cmp` potwierdzający **identyczne bajty**;
- [ ] zapis sekretu laboratoryjnego w postaci szesnastkowej (`xxd`) — instrukcja LAB6 tego wymaga;
- [ ] odpowiedzi do pytań 2.1–2.5, krótkie wnioski;
- [ ] 6–8 czytelnych screenshotów zamiast dziesiątek nieopisanych obrazków.

**Nie dodawaj do raportu zawartości `*_private.pem` ani haseł logowania do VM.** Zapisanie pełnego sekretu jest dopuszczalne **tylko dla jednorazowego ćwiczenia**; nie rób tego z prawdziwymi kluczami produkcyjnymi.

## 1. Konfiguracja sieci VirtualBox — na Macu

**Kiedy:** przed rozpoczęciem pracy w terminalach.

1. Wyłącz obie VM (pełne wyłączenie, nie stan zapisany).
2. W VirtualBox otwórz **Tools / Narzędzia → Network / Sieć → NAT Networks / Sieci NAT** (nazwa menu zależy od wersji).
3. Utwórz sieć o nazwie `LAB6_NET`. Włącz **DHCP**; jeśli program pyta o podsieć, możesz wybrać np. `192.168.50.0/24`, o ile nie koliduje z istniejącą siecią.
4. Dla **Kali**: *Settings → Network → Adapter 1 → Attached to: NAT Network → Name: LAB6_NET*.
5. Dla **Ubuntu Server**: ustaw **tę samą** sieć `LAB6_NET`.
6. Uruchom obie VM.

**Dlaczego:** zwykły, osobny `NAT` dla każdej VM pozwala zazwyczaj korzystać z internetu, ale nie daje bezpośredniej łączności między gośćmi. Wspólna **NAT Network** pozwala wymieniać dane między VM i korzystać z internetu.

**Dowód do raportu:** `S01_virtualbox_siec.png` — screen z ustawień wskazujący, że **obie VM** korzystają z `LAB6_NET` (możesz zrobić dwa osobne zdjęcia, jeśli wygodniej).  
**Notatka:** nazwa sieci: `________`; tryb: `NAT Network`.

## 2. Przygotowanie Ubuntu Server

**Gdzie: terminal Ubuntu Server.**

```bash
sudo apt update
sudo apt install -y openssl openssh-server xxd
sudo systemctl enable --now ssh

openssl version
whoami
hostname -I
ip -br -4 addr
```

Zapisz wyniki:

```text
Nazwa użytkownika Ubuntu: __________________
Adres IPv4 Ubuntu:        __________________
Wersja OpenSSL Ubuntu:    __________________
```

Jeżeli `hostname -I` pokazuje kilka adresów, wybierz adres interfejsu z tej samej sieci, do której należy Kali. **Nie wybieraj `127.0.0.1`**, bo to adres lokalny danego systemu.

**Dowód:** `S02_ubuntu_ip_openssl.png` — zrzut zawierający `hostname -I`, `whoami` i `openssl version`. Nie musisz robić screena całej instalacji pakietów.

## 3. Przygotowanie Kali Linux

**Gdzie: terminal Kali.**

```bash
sudo apt update
sudo apt install -y openssl openssh-client xxd

openssl version
whoami
hostname -I
ip -br -4 addr
```

**Dowód:** `S03_kali_ip_openssl.png` — adres IPv4 Kali i wersja OpenSSL.  
**Notatka:** adres Kali: `________`; OpenSSL: `________`.

## 4. Sprawdzenie komunikacji — z Kali do Ubuntu

**Gdzie: terminal Kali.**

Zamiast `student` i przykładowego IP wpisz **wyniki poleceń z Ubuntu**:

```bash
UBUNTU_USER="student"
UBUNTU_IP="192.168.50.10"

ping -c 4 "$UBUNTU_IP"
ssh "${UBUNTU_USER}@${UBUNTU_IP}" 'hostname && whoami'
```

Przykład: jeśli Ubuntu pokazało użytkownika `jan` i adres `192.168.50.12`, ustaw `UBUNTU_USER="jan"` oraz `UBUNTU_IP="192.168.50.12"`.

Przy **pierwszym** połączeniu SSH może pojawić się prośba o potwierdzenie klucza serwera. Upewnij się, że łączysz się z własną VM (najlepiej porównaj fingerprint hosta z poleceniem `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` na Ubuntu), dopiero potem zaakceptuj. Wpisz hasło użytkownika **Ubuntu**, nie Kali.

**Poprawnie:** ping otrzymuje odpowiedzi, a SSH wypisuje nazwę Ubuntu i nazwę użytkownika. Sam ping może być czasem blokowany; jeżeli SSH działa, możesz kontynuować.

**Dowód:** `S04_polaczenie_kali_ubuntu.png` — widoczny udany ping lub `ssh ... hostname`.  
**Notatka:** ping: TAK/NIE; SSH: TAK/NIE.

> **Uwaga:** zmienne `UBUNTU_USER` i `UBUNTU_IP` istnieją tylko w **bieżącym terminalu Kali**. Gdy zamkniesz terminal i otworzysz nowy, ustaw je ponownie przed wykonywaniem `scp` albo `ssh`.

## 5. Wspólne publiczne parametry DH — Ubuntu

**Gdzie: terminal Ubuntu.**

```bash
mkdir -p ~/lab6_dh
cd ~/lab6_dh
umask 077

openssl genpkey -genparam -algorithm DH \
  -pkeyopt group:ffdhe2048 \
  -out dh_params.pem

openssl pkeyparam -in dh_params.pem -text -noout
cat dh_params.pem
ls -lh dh_params.pem
```

**Co to jest?** `dh_params.pem` zawiera publiczne parametry DH, m.in. dużą liczbę pierwszą `p` i generator `g`. **To nie jest wspólny sekret ani klucz prywatny.** Wybrana nazwana grupa `ffdhe2048` pozwala uniknąć bardzo długiego losowania nowej liczby pierwszej przy każdym laboratorium.

Oczekiwany opis to coś w rodzaju `DH Parameters: (2048 bit)` i `GROUP: ffdhe2048` (dokładny wygląd zależy od wersji OpenSSL).

**Dowód:** `S05_parametry_DH_ubuntu.png` — przede wszystkim wynik `openssl pkeyparam ... -text -noout`, nie cały bardzo długi PEM.  
**Notatka:** grupa = `ffdhe2048`, długość parametrów = `2048 bitów`.

## 6. Para kluczy Ubuntu — nadal Ubuntu

```bash
cd ~/lab6_dh

openssl genpkey -paramfile dh_params.pem -out ubuntu_private.pem
openssl pkey -in ubuntu_private.pem -pubout -out ubuntu_public.pem

# Sprawdź, że istnieją dwa osobne pliki:
ls -lh ubuntu_private.pem ubuntu_public.pem

# Możesz zobaczyć strukturę klucza PUBLICZNEGO:
openssl pkey -pubin -in ubuntu_public.pem -text -noout | head -n 12
```

**Zasada:** `ubuntu_private.pem` **zostaje na Ubuntu**. Drugiej maszynie udostępniamy wyłącznie `ubuntu_public.pem` i `dh_params.pem`.

Instrukcja PDF sugeruje obejrzenie klucza prywatnego poleceniem `openssl pkey -in ubuntu_private.pem -text -noout`. Jeśli potrzebujesz, możesz to zrobić **lokalnie**, ale **nie rób screena jego zawartości i nie umieszczaj go w raporcie**.

**Dowód:** `S06_ubuntu_klucze.png` — lista nazw plików i ewentualnie fragment publicznego klucza.  
**Notatka:** wygenerowano klucz prywatny Ubuntu: TAK; publiczny: TAK.

## 7. Kali pobiera parametry i generuje własną parę

**Gdzie: terminal Kali.**

Najpierw upewnij się, że masz ustawione `UBUNTU_USER` i `UBUNTU_IP` z kroku 4.

```bash
mkdir -p ~/lab6_dh
cd ~/lab6_dh
umask 077

# Pobierz TYLKO parametry PUBLICZNE.
# Zakładamy standardowy katalog domowy Ubuntu: /home/NAZWA_UZYTKOWNIKA.
scp "${UBUNTU_USER}@${UBUNTU_IP}:/home/${UBUNTU_USER}/lab6_dh/dh_params.pem" .

openssl pkeyparam -in dh_params.pem -text -noout

# Własna para kluczy Kali:
openssl genpkey -paramfile dh_params.pem -out kali_private.pem
openssl pkey -in kali_private.pem -pubout -out kali_public.pem

ls -lh dh_params.pem kali_private.pem kali_public.pem
```

Jeżeli w Ubuntu polecenie `echo $HOME` pokazuje nietypowy katalog inny niż `/home/uzytkownik`, popraw ścieżkę w `scp`.

**Dowód:** `S07_kali_klucze.png` — wspólna grupa + lista nazw kluczy.  
**Notatka:** `kali_private.pem` jest wyłącznie na Kali, nie kopiujemy go nigdzie.

## 8. Wymiana kluczy publicznych

**Gdzie: terminal Kali.**

```bash
cd ~/lab6_dh

# Publiczny klucz Ubuntu trafia na Kali:
scp "${UBUNTU_USER}@${UBUNTU_IP}:/home/${UBUNTU_USER}/lab6_dh/ubuntu_public.pem" .

# Publiczny klucz Kali trafia na Ubuntu:
scp kali_public.pem "${UBUNTU_USER}@${UBUNTU_IP}:/home/${UBUNTU_USER}/lab6_dh/"

ls -lh ubuntu_public.pem kali_public.pem
```

**Gdzie: terminal Ubuntu.**

```bash
cd ~/lab6_dh
ls -lh dh_params.pem ubuntu_private.pem ubuntu_public.pem kali_public.pem
```

**Co wymieniliśmy?** `dh_params.pem`, `ubuntu_public.pem` i `kali_public.pem`. **Czego nie wymieniliśmy?** `ubuntu_private.pem` i `kali_private.pem`.

**Dowód:** zamiast kolejnego screena możesz zrobić **jedno** zdjęcie dwóch terminali lub pozostawić wyniki `ls -lh` w raporcie.  
**Notatka:** przesłane pliki publiczne: `________`.

## 9. Niezależne wyznaczenie tajnego sekretu

**Gdzie: terminal Ubuntu.**

```bash
cd ~/lab6_dh
openssl pkeyutl -derive \
  -inkey ubuntu_private.pem \
  -peerkey kali_public.pem \
  -out ubuntu_secret.bin

wc -c ubuntu_secret.bin
sha256sum ubuntu_secret.bin
xxd -p -c 32 ubuntu_secret.bin
```

**Gdzie: terminal Kali.**

```bash
cd ~/lab6_dh
openssl pkeyutl -derive \
  -inkey kali_private.pem \
  -peerkey ubuntu_public.pem \
  -out kali_secret.bin

wc -c kali_secret.bin
sha256sum kali_secret.bin
xxd -p -c 32 kali_secret.bin
```

**Oczekujemy:** dwa pliki `.bin` o identycznej zawartości. Przy `ffdhe2048` mają zwykle **256 bajtów**. Ich **skrót SHA-256**, czyli pierwsze 64 znaki szesnastkowe z polecenia `sha256sum`, musi być taki sam. Nazwy plików na końcu wyników będą różne — to normalne.

`xxd -p -c 32` pokazuje bajty sekretu szesnastkowo w wierszach po 32 bajty. **Tylko sekret laboratoryjny** możesz wkleić do sprawozdania, gdy prowadzący tego wymaga.

**Dowód:** `S08_ubuntu_sekret.png` i `S09_kali_sekret.png` — w obu terminalach wynik `wc -c`, `sha256sum`, opcjonalnie fragment `xxd`.  
**Notatki:**

```text
Długość sekretu Ubuntu [B]: __________
Długość sekretu Kali [B]:   __________
SHA-256 sekretu Ubuntu:    __________
SHA-256 sekretu Kali:      __________
Skróty identyczne?        TAK / NIE
```

## 10. `cmp` — bezpośrednie sprawdzenie identycznych bajtów

Instrukcja LAB6 wymaga porównania przez `cmp`. Żeby nie kopiować sekretu Ubuntu do kolejnego pliku na Kali, możemy przekazać go **strumieniowo przez szyfrowany SSH** wyłącznie w odizolowanym eksperymencie laboratoryjnym.

**Gdzie: terminal Kali.**

```bash
cd ~/lab6_dh

ssh "${UBUNTU_USER}@${UBUNTU_IP}" \
  'cat ~/lab6_dh/ubuntu_secret.bin' \
  | cmp kali_secret.bin - \
  && echo 'SUKCES: identyczny sekret na Kali i Ubuntu'
```

**Oczekiwane:** napis `SUKCES: identyczny sekret na Kali i Ubuntu`. Sam `cmp` zwykle nie wypisuje nic, jeśli dane są identyczne.

**Wariant bez wysyłania nawet testowego sekretu przez SSH:** możesz porównać jego skróty SHA-256 (to również jest dowód zgodności z pomijalnie małym prawdopodobieństwem przypadkowej kolizji):

```bash
cd ~/lab6_dh
sha256sum kali_secret.bin | cut -d ' ' -f1 > kali_sha.txt
ssh "${UBUNTU_USER}@${UBUNTU_IP}" \
  'sha256sum ~/lab6_dh/ubuntu_secret.bin | cut -d " " -f1' \
  > ubuntu_sha.txt
cmp kali_sha.txt ubuntu_sha.txt && echo 'SUKCES: zgodne skróty sekretów'
```

**Ważna uwaga do obrony:** przesłanie sekretu do `cmp` przez **SSH jest dodatkowym sposobem weryfikacji**, **nie jest elementem protokołu Diffiego–Hellmana**. W samym DH sekretu nie wysyłamy przez sieć. W normalnym systemie nie udostępniaj sekretów do porównywania; stosuje się inne, uwierzytelnione mechanizmy potwierdzenia klucza.

**Dowód:** `S10_cmp_sukces.png` — screen pokazujący polecenie i `SUKCES`.

## 11. Zbierz dane do sprawozdania — skąd brać dowody?

| Plik / screen | Co ma pokazywać | Do którego punktu raportu? |
|---|---|---|
| `S01_virtualbox_siec.png` | Obie VM w tej samej sieci `LAB6_NET` | Metodyka, część 2 |
| `S02_ubuntu_ip_openssl.png` | Adres Ubuntu, użytkownik, wersja OpenSSL | Środowisko |
| `S03_kali_ip_openssl.png` | Adres Kali, wersja OpenSSL | Środowisko |
| `S04_polaczenie_kali_ubuntu.png` | Działający SSH / ping | Komunikacja klientów |
| `S05_parametry_DH_ubuntu.png` | `DH Parameters (2048 bit)`, grupa `ffdhe2048` | Generowanie wspólnych parametrów |
| `S06_ubuntu_klucze.png` | Nazwy plików kluczy Ubuntu bez wartości prywatnej | Generowanie kluczy |
| `S07_kali_klucze.png` | Nazwy plików kluczy Kali | Generowanie kluczy |
| `S08_ubuntu_sekret.png` | Rozmiar i SHA-256 sekretu Ubuntu | 2.5 |
| `S09_kali_sekret.png` | Rozmiar i SHA-256 sekretu Kali | 2.5 |
| `S10_cmp_sukces.png` | `cmp` i potwierdzenie zgodności | 2.5 |

**Minimum na zwięzły raport:** S01, S04, S05, S06/S07, S08/S09, S10 — około 7–8 zrzutów. Możesz połączyć dwa widoki na jednym screenie, o ile tekst pozostanie czytelny.

**Jak zrobić zrzut ekranu na Macu:** `Shift + Command + 4`, a następnie zaznacz fragment okna. Przed wykonaniem screena wpisz np. `clear`, żeby nie uwidaczniać przypadkowych wcześniejszych poleceń, oraz powtórz tylko polecenie dające dowód.

**Dodatkowe notatki:** zapisz lokalnie wersje OpenSSL, użyte adresy prywatnej sieci, kolejność wymienionych plików, długości sekretów, dwa skróty SHA-256 oraz informację, że wynik `cmp` był poprawny. Nie zapisuj loginowych haseł ani prywatnych kluczy.

## 12. Gotowy szablon sekcji do raportu Markdown

Skopiuj fragment poniżej do `raport.md` i **uzupełnij miejsca w nawiasach** swoimi rzeczywistymi wynikami.

```markdown
### 2. Wymiana klucza kryptograficznego Diffiego–Hellmana

Do eksperymentu wykorzystano dwie maszyny wirtualne w VirtualBox:
Kali Linux oraz Ubuntu Server. Maszyny podłączono do wspólnej sieci
NAT Network o nazwie `[NAZWA]`.

| Parametr | Kali | Ubuntu Server |
| :-- | :-- | :-- |
| Adres IPv4 | `[IP_KALI]` | `[IP_UBUNTU]` |
| OpenSSL | `[WERSJA]` | `[WERSJA]` |

Zastosowano klasyczny protokół Diffiego–Hellmana i publiczną grupę
`ffdhe2048` o długości 2048 bitów. Wspólne parametry zapisano w pliku
`dh_params.pem`.

Każda maszyna wygenerowała niezależnie własną parę kluczy.
Przez sieć wymieniono jedynie publiczne parametry i klucze publiczne:
`ubuntu_public.pem` oraz `kali_public.pem`. Kluczy prywatnych nie przesyłano.

Następnie obie maszyny samodzielnie wyznaczyły sekret poleceniem
`openssl pkeyutl -derive`.

| Pomiar | Ubuntu Server | Kali |
| :-- | :-- | :-- |
| Długość sekretu [B] | `[UZUPEŁNIJ]` | `[UZUPEŁNIJ]` |
| SHA-256 sekretu | `[UZUPEŁNIJ]` | `[UZUPEŁNIJ]` |

Porównanie sekretów poleceniem `cmp`: **[ZGODNE / NIEZGODNE]**.

Wartość testowego sekretu w postaci szesnastkowej (`xxd`):

    [WKLEJ_WYNIK_XXD]

**Wniosek:** [NP. Obaj uczestnicy obliczyli identyczny sekret pomimo
posiadania różnych kluczy prywatnych. W protokole DH przesyłano
jedynie wartości publiczne, a nie sam uzgodniony sekret.]
```

### Co z pytaniami 2.1–2.4?

- **2.1. RSA vs DH:** to nie są metody identyczne. Klasyczne użycie RSA może polegać na przesłaniu zaszyfrowanego sekretu, a DH na jego wspólnym uzgodnieniu. Uwierzytelniony efemeryczny DH może zapewniać **forward secrecy**, której nie daje zwykły transport klucza za pomocą RSA. Sam DH bez uwierzytelnienia jest podatny na **man-in-the-middle**. Nie da się rzetelnie powiedzieć, że jeden jest zawsze bezpieczniejszy.
- **2.2. Ryzyko DH:** podszycie się pod uczestnika (atak MITM) przy braku uwierzytelnienia, słabe grupy/parametry, niewłaściwe generowanie tajnych wykładników lub błędna walidacja otrzymanych wartości publicznych.
- **2.3. Inne metody:** ECDH, X25519 (warianty wymiany opierające się na krzywych eliptycznych), a także mechanizmy KEM, w tym rozwiązania postkwantowe. Jeśli prowadzący pyta o metody **poza rodziną DH**, podaj np. KEM/uzgadnianie hybrydowe.
- **2.4. Czego się nie przesyła?** prywatnego wykładnika żadnej ze stron oraz uzgodnionego sekretu (w prawdziwej wymianie DH). Przesyłamy publiczne parametry i publiczne elementy kluczy.

## 13. Problemy, które mogą wystąpić

**Kali i Ubuntu się nie widzą / SSH timeout:** sprawdź, czy obie VM mają w VirtualBox dokładnie `NAT Network → LAB6_NET`, są uruchomione i mają prawidłowe IP. Nie myl `NAT` z `NAT Network`.

**`ssh: connect ... Connection refused`:** na Ubuntu uruchom `sudo systemctl enable --now ssh` i sprawdź `sudo systemctl status ssh`. Jeśli firewall UFW jest aktywny (`sudo ufw status`), trzeba zezwolić na SSH w prywatnej sieci labowej.

**`Permission denied` podczas SSH/SCP:** sprawdź nazwę konta Ubuntu (`whoami`), hasło tego konta i adres IP. Nie chodzi o login do Kali.

**`scp: No such file or directory`:** sprawdź `ls -l ~/lab6_dh/` na Ubuntu, nazwę pliku oraz ścieżkę domową (`echo "$HOME"`).

**`Could not read peer key` / błąd `derive`:** sprawdź, czy przesłałeś właściwy plik `*_public.pem`, czy używasz wspólnych parametrów `dh_params.pem` i czy pliki PEM nie zostały uszkodzone.

**`cmp` nic nie wypisał:** identyczne dane są domyślnie oznaczane **brakiem komunikatu**. Połącz `cmp` z `&& echo 'SUKCES'`, jak w kroku 10.

**Brak `xxd`:** `sudo apt install -y xxd` (zastępczo `od -An -tx1 -v sekret.bin`).

**Po ponownym uruchomieniu terminala Kali nie działa `scp`:** ustaw ponownie `UBUNTU_USER` i `UBUNTU_IP` (krok 4).

---

## 14. Pozostała część LAB6 — Python na Macu (jeśli jeszcze jej nie wykonałeś)

To **oddzielny** etap z zadaniami **1.1–1.7**. W poprzednim pakiecie znajduje się `lab6_hash.py`; uruchamia się go **na Macu**, a nie na Kali/Ubuntu:

```bash
cd /SCIEZKA/DO/LAB6_PELNY_PAKIET
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python lab6_hash.py --output raport
```

Zachowaj `raport/raport.md`, `raport/wyniki_surowe.csv`, `raport/figury/` i `raport/dowody/`.

**Do raportu z tej części:** screen z wykresu liczby prób/czasu w zależności od wymaganej liczby zgodnych bitów; tabela porównująca MD5, SHA-1 i SHA-256; dowody dopasowania fragmentów skrótów przy modyfikowaniu jednego oraz dwóch dokumentów. Wskaż jasno, że chodzi o **zgodność pierwszych k bitów**, nie pełną kolizję SHA-256.

---

## Źródła i dokumentacja

- Instrukcja „Laboratorium nr 6 — Jednokierunkowe funkcje skrótu. Algorytmy wymiany klucza”, strony 3–5 (plik otrzymany od prowadzącego).
- Dokumentacja VirtualBox 7.2: <https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/networkingdetails.html>
- OpenSSL `genpkey`: <https://docs.openssl.org/3.5/man1/openssl-genpkey/>
- OpenSSL `pkeyutl`: <https://docs.openssl.org/3.5/man1/openssl-pkeyutl/>
