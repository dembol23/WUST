# LAB7 — Zastosowania kryptografii
## Pełna instrukcja wykonania na Ubuntu Server i Kali Linux (VirtualBox)

**Podstawa:** instrukcja „Cyberbezpieczeństwo — Laboratorium nr 7. Zastosowania kryptografii”, 7 stron.  
**Cel:** wykonać zadania 1.1–1.8, przygotować odpowiedzi 1.9–1.16, stworzyć własne testowe CA w Easy-RSA, wystawić certyfikaty serwera i klienta oraz odpowiedzieć na pytania 3.1–3.4.  
**Ważne:** to instrukcja wykonania eksperymentów, **nie gotowe sprawozdanie z wynikami**. Wartości kluczy, odcisków palca i certyfikatów należy odczytać z własnych maszyn. Nie wymyślaj ich do raportu.

> **W skrócie:** Tak, całe LAB7 możesz zrobić na dwóch wirtualkach. Na **Ubuntu Server** generujesz klucze, podpisujesz pliki i budujesz CA; na **Kali** pełnisz rolę drugiego użytkownika: importujesz klucze, potwierdzasz fingerprinty, weryfikujesz podpisy i sprawdzasz szyfrowanie OpenPGP. Część Easy-RSA wykonasz głównie na Ubuntu. Instrukcja nie wymaga skonfigurowania i uruchomienia pełnego tunelu OpenVPN.

---

## 0. Jak dokumentować eksperyment

Do raportu **nie dodawaj** instalacji VirtualBox, ustawień RAM, konfiguracji NAT Network, aktualizacji pakietów ani przypadkowych terminalowych błędów.

Oznaczenia używane poniżej:

- **📸 SCREEN** — w tym momencie zrób zrzut terminala z wyraźnie widocznym poleceniem **i wynikiem**.
- **📝 ZAPISZ** — zanotuj dane tekstowo w raporcie, np. fingerprint, użyty algorytm, wynik weryfikacji.
- **🔐 PRYWATNE** — nie pokazuj zawartości kluczy prywatnych, haseł ani sekretów w raporcie. Pokazuj tylko istnienie plików i ich właściwości publiczne.

### Minimalny zestaw dowodów

| Screen | Zadanie | Co ma pokazywać |
|---|---|---|
| `S01_klucze.png` | 1.1 | Klucz OpenSSL RSA i klucze GPG: ECC oraz RSA |
| `S02_export_ascii.png` | 1.2 | Fragment publicznego klucza OpenPGP w ASCII (`BEGIN PGP PUBLIC KEY BLOCK`) |
| `S03_fingerprint.png` | 1.3–1.4 | Ten sam fingerprint po obu stronach i import klucza na Kali |
| `S04_podpisanie_klucza.png` | 1.4 | Certyfikacja importowanego klucza GPG lokalnym kluczem Kali |
| `S05_podpisy.png` | 1.5 | Plik dokumentu i podpisy OpenSSL, GPG-ECC, GPG-RSA |
| `S06_weryfikacja_ok.png` | 1.6 | Prawidłowa weryfikacja wszystkich podpisów na Kali |
| `S07_weryfikacja_zmiana.png` | 1.7 | Nieudana weryfikacja po zmianie pliku |
| `S08_gpg_szyfrowanie.png` | 1.8 | Poprawne zaszyfrowanie i odszyfrowanie OpenPGP |
| `S09_gpg_uszkodzony.png` | 1.8 | Błąd/wynik próby odszyfrowania zmienionego kryptogramu |
| `S10_ca.png` | 2 — CA | Powstanie testowego CA i plików `ca.crt`, `ca.key` (bez zawartości `ca.key`) |
| `S11_certyfikaty.png` | 3 — certyfikaty | Wystawione certyfikaty serwera i klienta, poprawny `openssl verify` |
| `S12_x509.png` | 3.1–3.4 | Właściwości certyfikatu X.509: wersja, algorytm podpisu, klucz publiczny, ważność |
| `S13_crl.png` | 2 — CA/CRL | Unieważnienie testowego certyfikatu i powstanie CRL |
| `S14_dh_ta.png` | 3 — pliki VPN | Wygenerowane `dh.pem` i `ta.key` (bez pokazywania `ta.key`) |

Jeśli kilka komend mieści się na jednym zrzucie, możesz je połączyć. Ważniejsza jest **czytelność wyniku** niż liczba screenów.

---

## A. Przygotowanie techniczne — bez screenów do raportu

### A1. Obie maszyny

Uruchom **Ubuntu Server** i **Kali Linux** w VirtualBox. Powinny być w tej samej sieci, tak jak w LAB6. Zalecana jest praca jako zwykły użytkownik (`wiktor`), nie `root`.

**Ubuntu:**

```bash
sudo apt update
sudo apt install -y openssl gnupg openssh-server easy-rsa openvpn xxd python3
sudo systemctl enable --now ssh
hostname -I
openssl version
gpg --version | head -n 2
```

**Kali:**

```bash
sudo apt update
sudo apt install -y openssl gnupg openssh-client xxd python3
hostname -I
openssl version
gpg --version | head -n 2
```

Na Kali sprawdź połączenie z Ubuntu (wpisz **rzeczywisty adres IP Ubuntu**):

```bash
ping -c 3 ADRES_IP_UBUNTU
ssh wiktor@ADRES_IP_UBUNTU
exit
```

Jeżeli loginy są inne, wszędzie zastąp `wiktor` właściwą nazwą.

### A2. Katalogi robocze

**Ubuntu:**

```bash
mkdir -p ~/lab7/{dokument,openssl,gpg,podpisy,odbior,pki}
```

**Kali:**

```bash
mkdir -p ~/lab7/odbiorca
cd ~/lab7/odbiorca
```

W dalszej części na Kali użyjemy dwóch zmiennych. **Wpisz własny adres IP Ubuntu:**

```bash
export U_USER=wiktor
export U_IP=ADRES_IP_UBUNTU
```

Zmienne działają w bieżącej sesji terminala. Jeśli ją zamkniesz, ustaw je ponownie.

---

# CZĘŚĆ I — podpisy cyfrowe: OpenSSL i OpenPGP

## 1.1. Wygeneruj klucze OpenSSL (RSA) i OpenPGP (ECC oraz RSA)

**Cel:** utworzyć pary kluczy asymetrycznych. Klucz **prywatny** służy do tworzenia podpisu, a **publiczny** do jego weryfikacji.

### A. OpenSSL — na Ubuntu

```bash
cd ~/lab7/openssl
openssl genrsa -out rsa_private.pem 2048
openssl rsa -in rsa_private.pem -pubout -out rsa_public.pem
chmod 600 rsa_private.pem
openssl pkey -in rsa_private.pem -noout -text | head -n 2
openssl pkey -pubin -in rsa_public.pem -noout -text | head -n 2
ls -lh rsa_private.pem rsa_public.pem
```

**Oczekiwany wynik:** pliki `rsa_private.pem` i `rsa_public.pem`, RSA 2048 bitów. Komendy `head` pokazują tylko nagłówek właściwości, nie pełny klucz prywatny.

### B. OpenPGP — klucz ECC na Ubuntu

```bash
export GPG_TTY=$(tty)
gpg --quick-generate-key "LAB7 Ubuntu ECC <lab7.ubuntu.ecc@example.test>" ed25519 sign 1y
```

Program może poprosić o ustanowienie hasła do klucza. Użyj hasła testowego, którego **nie wpisujesz do raportu**.

Dla szyfrowania OpenPGP potrzebujemy jeszcze podklucza `cv25519`:

```bash
ECC_FPR=$(gpg --with-colons --fingerprint lab7.ubuntu.ecc@example.test | awk -F: '$1=="fpr" {print $10; exit}')
gpg --quick-add-key "$ECC_FPR" cv25519 encr 1y
```

Podczas dodawania podklucza może być potrzebne hasło klucza ECC.

### C. OpenPGP — klucz RSA na Ubuntu

```bash
gpg --quick-generate-key "LAB7 Ubuntu RSA <lab7.ubuntu.rsa@example.test>" rsa3072 sign 1y
RSA_FPR=$(gpg --with-colons --fingerprint lab7.ubuntu.rsa@example.test | awk -F: '$1=="fpr" {print $10; exit}')
gpg --quick-add-key "$RSA_FPR" rsa3072 encr 1y
```

### D. Sprawdzenie kluczy — na Ubuntu

```bash
gpg --list-keys
gpg --list-secret-keys
gpg --fingerprint lab7.ubuntu.ecc@example.test
gpg --fingerprint lab7.ubuntu.rsa@example.test
```

Zobaczysz klucze `ed25519`/`cv25519` (ECC) i `rsa3072` (RSA). Symbole `[S]` / `[E]` oznaczają uprawnienia do podpisywania i szyfrowania.

**📸 SCREEN `S01_klucze.png`:** wynik `ls` i publiczne właściwości OpenSSL oraz `gpg --list-keys`. Możesz zrobić dwa ujęcia, jeśli nie mieszczą się razem.  
**📝 ZAPISZ:** długości RSA, nazwy algorytmów OpenPGP, identyfikatory/fingerprinty.  
**🔐 PRYWATNE:** nigdy nie wklejaj do sprawozdania treści `rsa_private.pem` ani `gpg --export-secret-keys`.

> Zastosowaliśmy osobne klucze GPG do podpisu ECC i RSA. RSA OpenSSL jest innym kluczem niż RSA wygenerowany w GPG — to poprawne.

---

## 1.2. Eksport publicznego klucza OpenPGP w ASCII

**Ubuntu:**

```bash
cd ~/lab7/gpg
gpg --armor --export lab7.ubuntu.ecc@example.test > ubuntu_ecc_public.asc
gpg --armor --export lab7.ubuntu.rsa@example.test > ubuntu_rsa_public.asc
head -n 4 ubuntu_ecc_public.asc
ls -lh *.asc
```

**Oczekiwany wynik:** plik rozpoczynający się od:

```text
-----BEGIN PGP PUBLIC KEY BLOCK-----
```

To zapis tekstowy (ASCII armor) klucza publicznego; nie jest to sekret.

**📸 SCREEN `S02_export_ascii.png`:** `head -n 4` + `ls -lh` z plikami publicznymi.  
**📝 ZAPISZ:** nazwy eksportowanych plików i różnicę między ASCII armor a formatem binarnym.

---

## 1.3. Przenieś klucze publiczne na drugie konto/komputer

**Kali** — pobierz trzy klucze publiczne z Ubuntu:

```bash
cd ~/lab7/odbiorca
scp "${U_USER}@${U_IP}:/home/${U_USER}/lab7/openssl/rsa_public.pem" .
scp "${U_USER}@${U_IP}:/home/${U_USER}/lab7/gpg/ubuntu_ecc_public.asc" .
scp "${U_USER}@${U_IP}:/home/${U_USER}/lab7/gpg/ubuntu_rsa_public.asc" .
ls -lh rsa_public.pem ubuntu_ecc_public.asc ubuntu_rsa_public.asc
```

Zaimportuj publiczne klucze GPG do własnego magazynu na Kali:

```bash
gpg --import ubuntu_ecc_public.asc
gpg --import ubuntu_rsa_public.asc
gpg --list-keys
```

**📸 SCREEN:** listę zaimportowanych kluczy można umieścić razem z `S03_fingerprint.png`.  
**📝 ZAPISZ:** przekazano **wyłącznie klucze publiczne**; prywatnych nie przesyłano.

---

## 1.4. Na Kali podpisz importowany klucz GPG i porównaj fingerprinty

**Po co to robimy?** Fingerprint to charakterystyczny skrót identyfikujący **klucz publiczny**. Zanim podpiszesz obcy klucz swoim kluczem, upewnij się, że jego fingerprint zgadza się z tym, który podał właściciel.

### A. Wyświetl fingerprinty

**Ubuntu:**

```bash
gpg --fingerprint lab7.ubuntu.ecc@example.test
gpg --fingerprint lab7.ubuntu.rsa@example.test
```

**Kali:**

```bash
gpg --fingerprint lab7.ubuntu.ecc@example.test
gpg --fingerprint lab7.ubuntu.rsa@example.test
```

Porównaj znak po znaku fingerprinty na obu maszynach. Muszą być identyczne dla danego klucza.

**📸 SCREEN `S03_fingerprint.png`:** fingerprinty na obu kontach (najlepiej dwa terminale obok siebie).  
**📝 ZAPISZ:** pełne odciski palca obu publicznych kluczy GPG.

### B. Utwórz lokalny klucz Kali — na Kali

```bash
export GPG_TTY=$(tty)
gpg --quick-generate-key "LAB7 Kali <lab7.kali@example.test>" ed25519 sign 1y
gpg --list-secret-keys
```

To klucz prywatny **Kali**, potrzebny do podpisania/certyfikowania klucza Ubuntu. Nie jest to klucz przekazywany Ubuntu.

### C. Podpisz klucze Ubuntu lokalnym kluczem Kali — na Kali

```bash
ECC_FPR=$(gpg --with-colons --fingerprint lab7.ubuntu.ecc@example.test | awk -F: '$1=="fpr" {print $10; exit}')
RSA_FPR=$(gpg --with-colons --fingerprint lab7.ubuntu.rsa@example.test | awk -F: '$1=="fpr" {print $10; exit}')
gpg --quick-sign-key "$ECC_FPR"
gpg --quick-sign-key "$RSA_FPR"
gpg --check-sigs lab7.ubuntu.ecc@example.test
gpg --check-sigs lab7.ubuntu.rsa@example.test
```

Zatwierdź pytania GPG, jeśli się pojawią. Certyfikacja oznacza, że **lokalny użytkownik Kali potwierdza związek tego klucza publicznego z tożsamością**; nie oznacza ujawnienia klucza prywatnego Ubuntu.

**📸 SCREEN `S04_podpisanie_klucza.png`:** `gpg --check-sigs` z podpisem wykonanym przez lokalny klucz Kali.  
**📝 ZAPISZ:** który klucz publiczny zaimportowano i który lokalny klucz go podpisał.

---

## 1.5. Utwórz i podpisz plik obiema metodami

**Ubuntu** — utwórz jeden plik testowy, który podpiszesz OpenSSL i dwiema odmianami OpenPGP:

```bash
printf 'LAB7: To jest oryginalny dokument testowy.\nKwota: 100 PLN.\n' > ~/lab7/dokument/wiadomosc.txt
cat ~/lab7/dokument/wiadomosc.txt
```

### A. Podpis OpenSSL RSA + SHA-256

```bash
openssl dgst -sha256 \
  -sign ~/lab7/openssl/rsa_private.pem \
  -out ~/lab7/podpisy/podpis_openssl.sig \
  ~/lab7/dokument/wiadomosc.txt
```

### B. Podpis OpenPGP — ECC

```bash
gpg --armor --detach-sign \
  --local-user lab7.ubuntu.ecc@example.test \
  --output ~/lab7/podpisy/podpis_gpg_ecc.asc \
  ~/lab7/dokument/wiadomosc.txt
```

### C. Podpis OpenPGP — RSA

```bash
gpg --armor --detach-sign \
  --local-user lab7.ubuntu.rsa@example.test \
  --output ~/lab7/podpisy/podpis_gpg_rsa.asc \
  ~/lab7/dokument/wiadomosc.txt
```

**Sprawdzenie — Ubuntu:**

```bash
ls -lh ~/lab7/dokument/wiadomosc.txt ~/lab7/podpisy/*
head -n 3 ~/lab7/podpisy/podpis_gpg_ecc.asc
```

Wybrano **podpisy odłączone** (*detached signatures*): oryginalny tekst pozostaje osobnym plikiem, a podpis zapisuje się w drugim pliku. Wymóg podpisania pliku jest spełniony; łatwiej później wykazać wpływ zmiany oryginału.

**📸 SCREEN `S05_podpisy.png`:** `cat` oryginalnej wiadomości + lista trzech plików z podpisami.  
**📝 ZAPISZ:** SHA-256 + RSA 2048 (OpenSSL); Ed25519 i RSA 3072 (OpenPGP).

---

## 1.6. Wyślij dokument i podpisy na Kali, następnie zweryfikuj

**Kali** — w folderze `~/lab7/odbiorca`:

```bash
cd ~/lab7/odbiorca
scp "${U_USER}@${U_IP}:/home/${U_USER}/lab7/dokument/wiadomosc.txt" .
scp "${U_USER}@${U_IP}:/home/${U_USER}/lab7/podpisy/podpis_openssl.sig" .
scp "${U_USER}@${U_IP}:/home/${U_USER}/lab7/podpisy/podpis_gpg_ecc.asc" .
scp "${U_USER}@${U_IP}:/home/${U_USER}/lab7/podpisy/podpis_gpg_rsa.asc" .
```

**Weryfikacja OpenSSL:**

```bash
openssl dgst -sha256 -verify rsa_public.pem \
  -signature podpis_openssl.sig wiadomosc.txt
```

**Oczekiwane:** `Verified OK`.

**Weryfikacja OpenPGP:**

```bash
gpg --verify podpis_gpg_ecc.asc wiadomosc.txt
gpg --verify podpis_gpg_rsa.asc wiadomosc.txt
```

**Oczekiwane:** `Good signature` dla obu podpisów. Jeśli GPG podaje uwagę o stopniu zaufania, pamiętaj: poprawność kryptograficzna podpisu i poziom zaufania do tożsamości właściciela klucza to oddzielne kwestie.

**📸 SCREEN `S06_weryfikacja_ok.png`:** trzy udane weryfikacje.  
**📝 ZAPISZ:** weryfikacja RSA OpenSSL, GPG ECC i GPG RSA zakończyła się sukcesem.

---

## 1.7. Zmień dokument i sprawdź podpisy ponownie

**Kali:** zachowaj oryginał, następnie zmień dokument:

```bash
cd ~/lab7/odbiorca
cp wiadomosc.txt wiadomosc_oryginal.txt
printf 'DOPISANO ZMIENIONA LINIE.\n' >> wiadomosc.txt
cat wiadomosc.txt
```

Powtórz **te same trzy komendy** weryfikacji z zadania 1.6:

```bash
openssl dgst -sha256 -verify rsa_public.pem \
  -signature podpis_openssl.sig wiadomosc.txt
gpg --verify podpis_gpg_ecc.asc wiadomosc.txt
gpg --verify podpis_gpg_rsa.asc wiadomosc.txt
```

**Oczekiwane:** `Verification failure` (OpenSSL) i `BAD signature` (GPG). Podpis dotyczy dokładnie oryginalnych bajtów dokumentu.

**📸 SCREEN `S07_weryfikacja_zmiana.png`:** treść po modyfikacji i trzy negatywne wyniki weryfikacji.  
**📝 ZAPISZ:** nawet drobna zmiana pliku unieważnia wcześniejszy podpis.

**Przywróć oryginalny dokument przed 1.8:**

```bash
cp wiadomosc_oryginal.txt wiadomosc.txt
```

---

## 1.8. OpenPGP: szyfrowanie i próba odszyfrowania uszkodzonego kryptogramu

**Cel:** pokazać różnicę między podpisem a szyfrowaniem. Szyfrujemy **kluczem publicznym Ubuntu**, a odszyfrowujemy **prywatnym kluczem Ubuntu**.

### A. Szyfrowanie na Kali

```bash
cd ~/lab7/odbiorca
gpg --output wiadomosc_ecc.gpg \
  --encrypt --recipient lab7.ubuntu.ecc@example.test \
  wiadomosc.txt
ls -lh wiadomosc.txt wiadomosc_ecc.gpg
```

Jeśli GPG zgłasza problem z kluczem odbiorcy, sprawdź `gpg --list-keys lab7.ubuntu.ecc@example.test` — powinien być widoczny podklucz `[E]` (`cv25519`).

Prześlij szyfrogram do Ubuntu:

```bash
scp wiadomosc_ecc.gpg \
  "${U_USER}@${U_IP}:/home/${U_USER}/lab7/odbior/"
```

### B. Poprawne odszyfrowanie na Ubuntu

```bash
gpg --output ~/lab7/odbior/odszyfrowane.txt \
  --decrypt ~/lab7/odbior/wiadomosc_ecc.gpg
cat ~/lab7/odbior/odszyfrowane.txt
cmp ~/lab7/dokument/wiadomosc.txt ~/lab7/odbior/odszyfrowane.txt \
  && echo "PLIKI ZGODNE"
```

**📸 SCREEN `S08_gpg_szyfrowanie.png`:** udane odszyfrowanie i wynik `PLIKI ZGODNE`.

### C. Zmień jeden bajt zaszyfrowanego pliku — Kali

Nie edytuj binarnego pliku w zwykłym edytorze tekstu; zmień precyzyjnie **jeden bit w jednym bajcie**:

```bash
cd ~/lab7/odbiorca
python3 - <<'PY'
from pathlib import Path
raw = bytearray(Path('wiadomosc_ecc.gpg').read_bytes())
i = len(raw) // 2
raw[i] ^= 1
Path('wiadomosc_ecc_zmieniona.gpg').write_bytes(raw)
print('Zmieniono jeden bit w bajcie numer', i, 'z', len(raw))
PY
scp wiadomosc_ecc_zmieniona.gpg \
  "${U_USER}@${U_IP}:/home/${U_USER}/lab7/odbior/"
```

**Ubuntu** — spróbuj odszyfrować:

```bash
gpg --output ~/lab7/odbior/odszyfrowane_zmienione.txt \
  --decrypt ~/lab7/odbior/wiadomosc_ecc_zmieniona.gpg
```

**Oczekiwane:** przy standardowej ochronie integralności OpenPGP uszkodzenie kryptogramu powinno zostać wykryte i odszyfrowanie zgłosi błąd. Komunikat zależy od pakietu, wersji GPG i miejsca modyfikacji. Jeśli jakiekolwiek dane wyjściowe powstaną mimo błędu, **nie traktuj ich jako prawidłowej, uwierzytelnionej wiadomości**.

**📸 SCREEN `S09_gpg_uszkodzony.png`:** komenda deszyfrowania zmienionego pliku i otrzymany komunikat.  
**📝 ZAPISZ:** czy było możliwe odszyfrowanie i czy mechanizm integralności zgłosił uszkodzenie danych.

---

## 1.9–1.16. Pytania teoretyczne — gotowy zakres odpowiedzi

W tych punktach nie musisz tworzyć nowych screenów. W raporcie odpowiedz własnymi słowami na podstawie wykonanych eksperymentów:

| Punkt | O czym napisać? |
|---|---|
| **1.9** | Można wygenerować klucz prywatny jako pierwszą część procesu, a następnie wyprowadzić z niego publiczny; do praktycznego szyfrowania/podpisu wykorzystuje się odpowiednią parę. Z samego publicznego nie odzyskuje się prywatnego. |
| **1.10** | OpenPGP to format kluczy i pakietów danych z identyfikatorami, podkluczami i certyfikacjami; PEM jest tekstową reprezentacją danych kryptograficznych (np. DER zakodowany Base64) i nie jest samym protokołem OpenPGP. |
| **1.11** | Kluczy prywatnych nie wymienia się z innymi uczestnikami; przekazuje się klucze publiczne. Wyjątkiem mogą być ściśle kontrolowane kopie zapasowe/migracje właściciela, ale nie zwykła wymiana między osobami. |
| **1.12** | Po zmianie jednego bajtu/treści dokumentu weryfikacja starego podpisu nie przechodzi, bo podpis wiąże się z pierwotną zawartością. |
| **1.13** | Fingerprint to skrót/identyfikator klucza publicznego, używany m.in. do porównania tożsamości klucza na dwóch komputerach. |
| **1.14** | Zmiana bajtu kryptogramu OpenPGP powinna być wykryta przez mechanizm ochrony integralności; wynik opisz zgodnie z realnym komunikatem GPG. |
| **1.15** | W raporcie porównaj **algorytm podpisu**, rozmiar podpisu ECC vs RSA i weryfikację; ECC (np. Ed25519) i RSA używają różnych mechanizmów matematycznych. Nie twierdź, że większy plik podpisu zawsze oznacza wyższe bezpieczeństwo. |
| **1.16** | Normalnie podpis tworzy się kluczem **prywatnym**, a sprawdza kluczem **publicznym**. Nie można utożsamiać zwykłego użycia publicznego klucza do szyfrowania z poprawnym podpisem. |

---

# CZĘŚĆ II — własne PKI / CA i certyfikaty X.509 (Easy-RSA)

Instrukcja prowadzącej zakłada katalog `~/EasyRSA-3.0.10/` na **specjalnie przygotowanej maszynie laboratoryjnej Ubuntu_server**. Ponieważ masz **własne, świeżo zainstalowane Ubuntu**, ten folder może **nie istnieć**. Poniżej używamy pakietu `easy-rsa` z repozytorium Ubuntu i folderu `~/lab7/pki/easy-rsa` — ten sam cel laboratoryjny, bez zależności od obrazu prowadzącej.

> Uwaga bezpieczeństwa: w laboratorium używamy `nopass` do uproszczenia ćwiczenia. **Nigdy nie stosuj niezabezpieczonego hasłem klucza CA w prawdziwej infrastrukturze produkcyjnej.**

## 2. Utwórz urząd certyfikacji CA na Ubuntu

### Krok 2.1. Przygotuj Easy-RSA

**Ubuntu:**

```bash
mkdir -p ~/lab7/pki
cp -a /usr/share/easy-rsa ~/lab7/pki/easy-rsa
cd ~/lab7/pki/easy-rsa
ls -l easyrsa vars.example
cp vars.example vars
nano vars
```

Jeśli `vars.example` nie istnieje w bieżącym katalogu, sprawdź lokalizację `find /usr/share/easy-rsa -name vars.example`; rozkład folderów może się nieco różnić między wersjami.

W pliku `vars` odszukaj i ustaw wartości (usuń ewentualne `#` na początku odpowiednich linii):

```text
set_var EASYRSA_REQ_COUNTRY    "PL"
set_var EASYRSA_REQ_PROVINCE   "Dolnoslaskie"
set_var EASYRSA_REQ_CITY       "Wroclaw"
set_var EASYRSA_REQ_ORG        "LAB7"
set_var EASYRSA_REQ_EMAIL      "lab7-ca@example.test"
set_var EASYRSA_REQ_OU         "Cyberbezpieczenstwo"
```

Wartości są **testowe**. Możesz podać swój e-mail uczelniany, jeśli wymaga tego prowadząca. Wygodniej też używać znaków ASCII w danych DN.

### Krok 2.2. Zainicjalizuj PKI i wygeneruj CA

```bash
./easyrsa init-pki
./easyrsa build-ca nopass
```

Przy pytaniu o nazwę CA (`Common Name`) wpisz np. `LAB7-CA`.

Sprawdź pliki:

```bash
ls -lh pki/ca.crt pki/private/ca.key
openssl x509 -in pki/ca.crt -noout -subject -issuer -dates
```

**Oczekiwane:** `ca.crt` — certyfikat publiczny CA; `ca.key` — **tajny** klucz podpisujący urzędu.

**📸 SCREEN `S10_ca.png`:** utworzenie CA, lista plików i `subject`/`issuer` bez zawartości `ca.key`.  
**📝 ZAPISZ:** nazwa CA, jego typ (testowy samopodpisany root CA), nazwy plików i data ważności.

---

## 3. Wygeneruj i podpisz certyfikaty serwera oraz klienta

### Krok 3.1. Certyfikat serwera — Ubuntu

```bash
cd ~/lab7/pki/easy-rsa
./easyrsa gen-req server nopass
./easyrsa sign-req server server
```

Podczas podpisywania potwierdź operację zgodnie z komunikatem programu (często wpis `yes`).

Powinny powstać:

```text
pki/private/server.key
pki/reqs/server.req
pki/issued/server.crt
```

### Krok 3.2. Certyfikat klienta — Ubuntu

```bash
./easyrsa gen-req client1 nopass
./easyrsa sign-req client client1
```

Spodziewane pliki:

```text
pki/private/client1.key
pki/reqs/client1.req
pki/issued/client1.crt
```

**Uwaga:** instrukcja laboratorium upraszcza tworzenie certyfikatów i wykonuje je na maszynie CA. W rzeczywistej infrastrukturze klient powinien zwykle generować klucz prywatny i CSR na własnym urządzeniu, a do CA wysyłać **tylko CSR**. Nie przesyłaj w raporcie klucza prywatnego klienta.

### Krok 3.3. Potwierdź, że certyfikaty zostały wydane poprawnie

```bash
openssl verify -CAfile pki/ca.crt pki/issued/server.crt
openssl verify -CAfile pki/ca.crt pki/issued/client1.crt
ls -lh pki/issued/server.crt pki/issued/client1.crt
```

**Oczekiwane:** `server.crt: OK`, `client1.crt: OK` (wyświetlana ścieżka może być pełna).

**📸 SCREEN `S11_certyfikaty.png`:** obie komendy `openssl verify` z `OK` oraz lista certyfikatów.  
**📝 ZAPISZ:** który certyfikat jest dla serwera, który dla klienta i kto je podpisał (`LAB7-CA`).

---

## 3.1–3.4. Odczytaj parametry certyfikatu X.509

**Ubuntu:**

```bash
cd ~/lab7/pki/easy-rsa
openssl x509 -in pki/issued/server.crt -noout -text
```

Jeśli wynik jest za długi:

```bash
openssl x509 -in pki/issued/server.crt -noout -text | \
  grep -E 'Version:|Signature Algorithm:|Public Key Algorithm:|Public-Key:|Issuer:|Subject:|Not Before:|Not After :|X509v3|DNS:'
```

W sprawozdaniu odczytaj **ze swojego certyfikatu**, nie zakładaj wyników z góry:

| Zadanie | Co odczytać i zapisać? |
|---|---|
| **3.1** | `Signature Algorithm` — algorytm, którym CA podpisało certyfikat, np. `sha256WithRSAEncryption` |
| **3.2** | `Public Key Algorithm` i `Public-Key` — rodzaj klucza podmiotu i jego długość |
| **3.3** | `Version` — najczęściej `3 (0x2)` dla certyfikatu X.509 v3 |
| **3.4** | `Subject`, `Issuer`, numer seryjny, okres ważności, `Key Usage`, `Extended Key Usage`, `Basic Constraints`, ewentualny SAN |

**📸 SCREEN `S12_x509.png`:** odpowiednie linie z certyfikatu serwera i — opcjonalnie — klienta.  
**📝 ZAPISZ:** dokładne wartości wszystkich czterech odpowiedzi. Warto porównać `Extended Key Usage`: serwer vs klient.

---

## Dodatkowy etap z instrukcji: wygeneruj DH i `ta.key`

**Ubuntu:**

```bash
cd ~/lab7/pki/easy-rsa
./easyrsa gen-dh
ls -lh pki/dh.pem
openssl dhparam -in pki/dh.pem -text -noout | head -n 4
```

Generowanie parametrów DH może być wyraźnie dłuższe niż poprzednie operacje.

Wygeneruj klucz `tls-auth` (nowsza składnia OpenVPN):

```bash
openvpn --genkey tls-auth ta.key
ls -lh ta.key
```

W starszej instrukcji podano `openvpn --genkey --secret ta.key`. W aktualnych wersjach OpenVPN poprawną, zalecaną składnią jest `openvpn --genkey tls-auth ta.key`.

`ta.key` jest **wspólnym tajnym kluczem symetrycznym** do ochrony kanału sterującego TLS, a nie podpisem cyfrowym certyfikatu. Przekazywanie go partnerowi w systemie produkcyjnym wymaga kanału bezpiecznego.

**📸 SCREEN `S14_dh_ta.png`:** istnienie `pki/dh.pem` i `ta.key`, ewentualnie rozmiar parametrów DH.  
**📝 ZAPISZ:** długość DH, przeznaczenie `ta.key`.  
**🔐 PRYWATNE:** nie wyświetlaj treści `ta.key` w raporcie.

> Nie trzeba instalować i uruchamiać serwera OpenVPN ani zestawiać rzeczywistego tunelu: w przesłanej instrukcji opisano **generowanie CA, certyfikatów i plików**.

---

## Dodatkowy etap z instrukcji: unieważnij certyfikat testowy i utwórz CRL

Wykonaj **po** wcześniejszym sprawdzeniu, że `client1.crt` przechodzi weryfikację. Zachowaj **publiczną kopię certyfikatu przed unieważnieniem**, ponieważ niektóre wersje Easy-RSA przenoszą wystawione certyfikaty do innego katalogu.

**Ubuntu:**

```bash
cd ~/lab7/pki/easy-rsa
cp pki/issued/client1.crt ~/lab7/pki/client1_przed_uniewaznieniem.crt
./easyrsa revoke client1
./easyrsa gen-crl
ls -lh pki/crl.pem
openssl crl -in pki/crl.pem -noout -text | head -n 30
```

W zależności od zainstalowanej wersji Easy-RSA polecenie `revoke` może być oznaczone jako przestarzałe. Gdy nie zadziała, użyj:

```bash
./easyrsa revoke-issued client1
./easyrsa gen-crl
```

Teraz sprawdź certyfikat po unieważnieniu:

```bash
openssl verify -crl_check \
  -CAfile pki/ca.crt \
  -CRLfile pki/crl.pem \
  ~/lab7/pki/client1_przed_uniewaznieniem.crt
```

**Oczekiwane:** negatywny wynik weryfikacji z powodem typu `certificate revoked`. Jest to **planowany sukces eksperymentu**, a nie błąd do naprawy.

**📸 SCREEN `S13_crl.png`:** powstanie listy CRL i wynik `certificate revoked`.  
**📝 ZAPISZ:** CRL pozwala odbiorcom dowiedzieć się, że wcześniej wystawiony certyfikat nie powinien być dłużej uznawany za ważny.

---

# Co dokładnie umieścić w końcowym sprawozdaniu?

Nie opisuj konfiguracji VirtualBox; opisz **wykonane operacje kryptograficzne**.

## Proponowana struktura `sprawozdanie.md`

```markdown
# Cyberbezpieczeństwo — Laboratorium nr 7
## Zastosowania kryptografii

### Cel laboratorium
Badanie podpisów cyfrowych OpenSSL/OpenPGP oraz utworzenie
infrastruktury PKI z własnym CA i certyfikatami X.509.

## 1. Podpisy cyfrowe i OpenPGP

### 1.1. Generowanie kluczy OpenSSL RSA i OpenPGP ECC/RSA
[Opis, algorytmy, rozmiary, SCREEN S01]

### 1.2. Eksport klucza publicznego GPG w ASCII
[Opis pliku ASC, SCREEN S02]

### 1.3. Przekazanie kluczy publicznych na Kali
[Jakie pliki przesłano, SCREEN S03]

### 1.4. Import, certyfikacja klucza i porównanie fingerprintów
[Fingerprinty, podpis klucza, SCREEN S03/S04]

### 1.5. Podpisanie dokumentu OpenSSL i OpenPGP
[Nazwy trzech podpisów, SCREEN S05]

### 1.6. Weryfikacja oryginalnego dokumentu
[Verified OK, Good signature, SCREEN S06]

### 1.7. Weryfikacja zmodyfikowanego dokumentu
[Verification failure, BAD signature, SCREEN S07]

### 1.8. Szyfrowanie i odszyfrowywanie OpenPGP
[Wynik poprawnego odszyfrowania i po uszkodzeniu, SCREEN S08/S09]

### 1.9–1.16. Odpowiedzi na pytania
[Osiem krótkich odpowiedzi z uzasadnieniem]

## 2. Własne centrum certyfikacji CA — Easy-RSA
[Konfiguracja wartości DN, wydanie CA, SCREEN S10]

## 3. Certyfikaty serwera i klienta
[CSR, podpisanie przez CA, weryfikacja certyfikatów, SCREEN S11]

### 3.1. Algorytm podpisu certyfikatu
[Wynik z openssl x509]

### 3.2. Algorytm klucza publicznego
[Wynik z openssl x509]

### 3.3. Wersja X.509
[Wynik z openssl x509]

### 3.4. Pozostałe właściwości certyfikatu
[Subject, Issuer, ważność, zastosowania, SCREEN S12]

### CRL, DH i ta.key
[SCREEN S13/S14; wyjaśnienie znaczenia plików]

## Wnioski końcowe
[Podpisy sprawdzają integralność/autentyczność;
certyfikaty wiążą klucz publiczny z tożsamością;
klucz prywatny nie jest rozpowszechniany.]
```

## Końcowa lista kontrolna

- [ ] OpenSSL RSA 2048: klucz prywatny i publiczny utworzone.
- [ ] GPG ECC (Ed25519 + CV25519) i RSA 3072 utworzone.
- [ ] Eksport ASCII publicznych kluczy GPG wykonany.
- [ ] Publiczne klucze przekazane z Ubuntu na Kali; prywatne pozostały lokalnie.
- [ ] Fingerprinty zgodne na obu maszynach.
- [ ] Kali podpisało lokalnie importowane publiczne klucze Ubuntu.
- [ ] Plik tekstowy podpisany OpenSSL i OpenPGP (ECC + RSA).
- [ ] Oryginalny plik przeszedł weryfikację na Kali.
- [ ] Zmieniony plik nie przeszedł weryfikacji.
- [ ] Poprawne szyfrowanie i odszyfrowanie OpenPGP.
- [ ] Podjęta próba odszyfrowania zmodyfikowanego szyfrogramu i zapisany rzeczywisty wynik.
- [ ] Udzielono odpowiedzi 1.9–1.16.
- [ ] Utworzono CA za pomocą Easy-RSA.
- [ ] Wystawiono certyfikat serwera i klienta.
- [ ] Odczytano właściwości X.509 i odpowiedziano na 3.1–3.4.
- [ ] Wygenerowano `dh.pem` i `ta.key`.
- [ ] Wygenerowano CRL i pokazano działanie unieważnienia testowego certyfikatu.
- [ ] Zebrano screeny **z wyników zadań**, a nie z konfiguracji systemu.

---

## Typowe problemy i szybkie rozwiązania

**`scp: Permission denied`** — sprawdź login i hasło zwykłego użytkownika Ubuntu, adres IP oraz czy SSH działa: `sudo systemctl status ssh`.

**`gpg: No public key` / `Unusable public key`** — sprawdź, czy na Kali zaimportowano właściwy `.asc` i czy klucz ma podklucz szyfrujący `[E]`.

**`gpg: signing failed: Inappropriate ioctl for device`** — ustaw w danym terminalu `export GPG_TTY=$(tty)` i ponów operację. Czasem pomocny będzie restart agenta: `gpgconf --kill gpg-agent`.

**`gpg: BAD signature` przy oryginalnym dokumencie** — upewnij się, że plik nie został zmieniony po podpisaniu; sprawdź `sha256sum` i ponownie skopiuj oryginał z Ubuntu.

**`openssl dgst` pokazuje `Verification failure` przy oryginale** — sprawdź, czy używasz prawidłowego klucza publicznego i właściwego pliku podpisu dla tej wiadomości.

**Brak `~/EasyRSA-3.0.10`** — to ścieżka z obrazu laboratoryjnego prowadzącej, użyj w tej instrukcji `~/lab7/pki/easy-rsa`.

**Brak `vars.example`** — sprawdź `find /usr/share/easy-rsa -name vars.example` lub strukturę pakietu `easy-rsa`.

**`openvpn --genkey --secret` nie działa** — użyj nowego polecenia `openvpn --genkey tls-auth ta.key`.

**Certyfikat klienta odrzucony po wygenerowaniu CRL** — jeżeli został celowo odwołany, to prawidłowy wynik eksperymentu.

---

## Ważne rozróżnienia na obronę

- **Podpis ≠ szyfrowanie:** podpis może wykazać zmianę treści i wskazywać właściciela klucza; szyfrowanie ma ukrywać treść przed nieuprawnionymi.
- **Podpis dokumentu ≠ podpisanie klucza w GPG:** podpis dokumentu sprawdza integralność wiadomości; certyfikacja klucza GPG potwierdza powiązanie publicznego klucza z tożsamością.
- **Fingerprint ≠ hasło:** to publiczny identyfikator klucza, który porównujemy różnymi kanałami.
- **PEM ≠ OpenPGP ASCII armor:** oba wyglądają jak tekst, ale kodują inne struktury i służą innym ekosystemom.
- **Certyfikat X.509 ≠ sam klucz publiczny:** certyfikat zawiera m.in. klucz publiczny, tożsamość, daty ważności i podpis CA.
- **CA ≠ CSR:** CA podpisuje żądanie (CSR) i wystawia certyfikat.
- **CRL:** lista certyfikatów, które zostały unieważnione.
- **Klucze prywatne:** pozostają poufne; w sprawozdaniu można pokazywać ich istnienie, ale nie ich zawartość.

**Źródło obowiązkowych zadań:** przesłana instrukcja „7_Cyber_PL_Lab_Zastosowania_kryptografii.pdf”, strony 3–7. Część praktycznych poleceń zmodyfikowano dla aktualnego GnuPG/OpenVPN i własnych instalacji Ubuntu/Kali zamiast gotowej VM prowadzącej.

## Sprawdzone źródła składni poleceń

- GnuPG — [zarządzanie kluczami OpenPGP](https://www.gnupg.org/documentation/manuals/gnupg/OpenPGP-Key-Management.html), w tym `--quick-generate-key`, `--quick-add-key` i podpisywanie kluczy.
- Easy-RSA — [oficjalna dokumentacja](https://easy-rsa.readthedocs.io/en/latest/), w tym `gen-req`, `sign-req`, `gen-crl`.
- OpenVPN — [podręcznik 2.6](https://openvpn.net/community-docs/community-articles/openvpn-2-6-manual/), opcja `--genkey tls-auth ta.key`.

Polecenia GPG do generowania kluczy ECC/RSA, podpisywania kluczy, weryfikacji podpisów oraz szyfrowania i odszyfrowywania zostały dodatkowo przetestowane w izolowanym środowisku. **Nie** uruchamiano niczego na Twoich VM; wartości i screeny muszą pochodzić z Twoich własnych eksperymentów.
