# Cyberbezpieczeństwo — Laboratorium nr 7
**Autor:** Wiktor Dembny, nr indeksu 284317  

# 1. Podpisy cyfrowe — OpenSSL i OpenPGP

## 1.1. Generowanie par kluczy OpenSSL RSA i OpenPGP ECC/RSA

Utworzone klucze OpenPGP były ważne od 14 listopada 2026 r. do 14 listopada 2027 r. Listy `gpg --list-keys` i `gpg --list-secret-keys` potwierdziły obecność kluczy publicznych i prywatnych.

![Rysunek 1. Klucze OpenPGP ECC i RSA, lista kluczy prywatnych oraz fingerprinty na Ubuntu](1.1.png)
![Rysunek 1. Klucze OpenPGP ECC i RSA, lista kluczy prywatnych oraz fingerprinty na Ubuntu](1.1-2.png)

## 1.2. Eksport kluczy publicznych GPG w formacie ASCII

Na Ubuntu wyeksportowano publiczne klucze obu tożsamości OpenPGP do plików:

- `ubuntu_ecc_public.asc`,
- `ubuntu_rsa_public.asc`.

Wykorzystano opcję `--armor`, dlatego klucze zostały zapisane w tekstowym formacie ASCII Armor. W pliku ECC widać nagłówek `-----BEGIN PGP PUBLIC KEY BLOCK-----`. Eksport obejmował **wyłącznie części publiczne**, bez kluczy prywatnych.

![Rysunek 2. Eksport publicznych kluczy GPG do plików ASC](1.2.png)

**Wniosek:** format ASCII Armor ułatwia przenoszenie publicznych kluczy przez kanały tekstowe. Sama możliwość odczytania zawartości `.asc` nie oznacza ujawnienia klucza prywatnego.

## 1.3. Przeniesienie kluczy publicznych na Kali Linux

Na drugi komputer przekazano publiczny klucz OpenSSL `rsa_public.pem` oraz oba pliki OpenPGP `.asc`. Klucze OpenPGP zaimportowano do lokalnego magazynu GPG na Kali za pomocą polecenia `gpg --import`.

Na zrzucie widoczne są komunikaty o pomyślnym imporcie obu kluczy oraz ich obecności na liście `gpg --list-keys`. Początkowy poziom zaufania `[unknown]` jest normalny dla nowo zaimportowanych kluczy, które nie zostały jeszcze poświadczone lokalnie.

![Rysunek 3. Publiczne klucze otrzymane i zaimportowane na Kali](1.3.png)

**Wniosek:** klucze publiczne można rozpowszechniać, natomiast klucze prywatne pozostają na komputerze ich właściciela.

## 1.4. Weryfikacja fingerprintów i certyfikacja kluczy OpenPGP

Odciski palców publicznych kluczy ECC i RSA porównano na Ubuntu i Kali. Na zrzutach są zgodne, co pozwala potwierdzić, że na obu maszynach posługiwano się tymi samymi kluczami.

| Klucz OpenPGP | Fingerprint |
| :-- | :-- |
| Ubuntu ECC / Ed25519 | `2305 D7D8 05E0 33E7 A350 BA1D 88F3 F783 8846 9E4` |
| Ubuntu RSA-3072 | `CDE9 754D C3F4 7ECD 3F14 BC3F 8F9C 5F94 9988 6D83` |

![Rysunek 4. Porównanie odcisków palców na Ubuntu i Kali](1.4-1.png)

Po sprawdzeniu fingerprintów na Kali podpisano zaimportowane klucze publiczne lokalnym kluczem GPG użytkownika Kali. Polecenie `gpg --check-sigs` wykazało podpis właściciela klucza (*self-signature*) oraz podpis utworzony przez użytkownika Kali. Weryfikacja wykazała odpowiednio `4 good signatures` dla zestawu ECC i `3 good signatures` dla zestawu RSA (liczby obejmują również podpisy związane z podkluczami).

![Rysunek 5. Poprawne podpisy certyfikujące obce klucze na Kali](1.4-2.png)

**Wniosek:** fingerprint identyfikuje konkretny klucz publiczny, a podpisanie cudzego klucza GPG jest formą lokalnego poświadczenia związku klucza z deklarowaną tożsamością.

## 1.5. Utworzenie dokumentu i trzech podpisów cyfrowych

Na Ubuntu przygotowano plik `tekst.txt` o treści:

```text
Wiktor Dembny
Tekst do zaszyfrowania
```

Do tego samego dokumentu utworzono trzy **odłączone podpisy** (*detached signatures*), czyli przechowywane w oddzielnych plikach:

| Plik | Sposób podpisania | Rozmiar |
| :-- | :-- | --: |
| `podpis_openssl.sig` | RSA-2048 / SHA-256 (OpenSSL) | 256 B |
| `podpis_gpg_ecc.asc` | Ed25519 (OpenPGP) | 269 B |
| `podpis_gpg_rsa.asc` | RSA-3072 (OpenPGP) | 699 B |

Podpisy GPG zapisano w ASCII Armor; widoczny jest nagłówek `-----BEGIN PGP SIGNATURE-----`. Rozmiary plików `.asc` obejmują również opakowanie OpenPGP i kodowanie tekstowe, a nie wyłącznie surowy podpis matematyczny.

![Rysunek 6. Dokument tekstowy i wygenerowane podpisy](1.5.png)

**Wniosek:** jeden dokument można podpisać różnymi algorytmami, a podpis przechowywać osobno od danych. Podpis nie ukrywa treści pliku — służy do weryfikacji jego integralności i pochodzenia od właściciela właściwego klucza.

## 1.6. Weryfikacja podpisów na Kali Linux

Dokument i pliki podpisów przesłano na Kali. Podpis OpenSSL zweryfikowano kluczem `rsa_public.pem`, a podpisy GPG za pomocą zaimportowanych wcześniej kluczy publicznych Ubuntu.

![Rysunek 7. Pomyślna weryfikacja trzech podpisów na Kali](1.6.png)

**Wniosek:** wszystkie trzy podpisy były zgodne z otrzymanym dokumentem i odpowiadającymi im kluczami publicznymi. Weryfikacja nie ujawniła modyfikacji pliku po jego podpisaniu.

## 1.7. Weryfikacja po zmianie treści dokumentu

Na Kali dopisano do dokumentu linię `Zmodyfikowana linia`, pozostawiając dotychczasowe podpisy bez zmian. Po ponownej weryfikacji otrzymano:

![Rysunek 8. Zmieniony dokument i trzy nieudane weryfikacje podpisów](1.7_weryfikacja_blad.png)

**Wniosek:** podpis jest związany z dokładną zawartością dokumentu. Zmiana danych po złożeniu podpisu powoduje niezgodność, którą weryfikator wykrywa. Nie trzeba znać klucza prywatnego, aby sprawdzić taki podpis.

## 1.8. Szyfrowanie OpenPGP i zmiana jednego znaku szyfrogramu

**Szyfrowanie.** Na Kali zaszyfrowano dokument `tekst.txt` dla tożsamości `lab7.ubuntu.ecc@example.test` i zapisano szyfrogram w formacie ASCII Armor jako `wiadomosc_ecc.asc`. Następnie plik przekazano na Ubuntu, gdzie dokonano odszyfrowania prywatnym kluczem odbiorcy.

![Rysunek 9. Polecenie szyfrowania pliku na Kali](1.8-1.png)

![Rysunek 10. Odszyfrowanie oryginalnego szyfrogramu i odzyskana wiadomość](1.8-2.png)

**Ważna obserwacja techniczna:** choć wybrano odbiorcę z nazwą „ECC”, komunikat GPG podczas odszyfrowywania wskazuje **podklucz RSA-3072**. Wynika to z posiadania przez tę tożsamość również podklucza RSA przeznaczonego do szyfrowania. Nie należy więc opisywać tego konkretnego szyfrogramu jako jednoznacznie zaszyfrowanego krzywą Curve25519.

**Modyfikacja.** Wykonano kopię szyfrogramu, a następnie zmieniono **jeden znak** jego tekstowej reprezentacji ASCII Armor. Polecenie `cmp -l` wykazało dokładnie jedną różnicę w bajcie numer 296 (wartości bajtów podawane ósemkowo: `66` i `126`).

Po ponownej próbie odszyfrowania GPG zwrócił:

```text
gpg: CRC error; 3D8263 - BDBA5D
```

![Rysunek 11. Potwierdzenie zmiany jednego znaku i komunikat CRC po próbie odszyfrowania](1.8-3.png)

**Interpretacja:** zmiana znaku została wykryta przez sumę kontrolną CRC opakowania ASCII Armor. To **nie jest** jeszcze bezpośredni dowód zadziałania kryptograficznego mechanizmu integralności treści OpenPGP.

**Wniosek:** format ASCII Armor umożliwił zauważenie zmiany jednego znaku dzięki CRC. Test potwierdza wykrycie zmiany w reprezentacji szyfrogramu, ale nie należy utożsamiać błędu CRC z dowodem pełnego kryptograficznego uwierzytelnienia wiadomości.

## 1.9–1.16. Odpowiedzi na pytania

### 1.9. Czy można wygenerować tylko jeden klucz z pary asymetrycznej?

Zwykle najpierw generuje się **klucz prywatny**, a następnie wyprowadza z niego publiczny. W tym sensie można utworzyć prywatny jako pierwszy. Jednak do typowej komunikacji asymetrycznej potrzebne są role obu kluczy: podpisuje się prywatnym i weryfikuje publicznym, a przy szyfrowaniu dla odbiorcy używa się jego klucza publicznego. Znajomość tylko klucza publicznego nie powinna umożliwiać odzyskania prywatnego.

### 1.10. Jaką formę ma klucz GPG? Czym różni się PEM od OpenPGP?

OpenPGP przechowuje klucze w strukturze pakietów, które mogą obejmować klucz główny, podklucze, identyfikatory użytkownika oraz podpisy certyfikujące. Eksport publicznego klucza do tekstu `.asc` ma nagłówek `BEGIN PGP PUBLIC KEY BLOCK`. PEM to tekstowa otoczka kodująca zwykle dane ASN.1/DER lub inne dane kryptograficzne, np. `BEGIN PUBLIC KEY` albo `BEGIN CERTIFICATE`. **Podobny wygląd tekstowy nie oznacza zgodności formatów.**

### 1.11. Czy wymiana kluczy prywatnych jest uzasadniona?

Nie w zwykłej wymianie między uczestnikami. Klucz prywatny powinien pozostawać pod kontrolą właściciela; przekazuje się klucz publiczny.

### 1.12. Jaki był wynik zadania 1.7 i dlaczego?

Po dopisaniu jednej linii weryfikacja wszystkich wcześniejszych podpisów zakończyła się niepowodzeniem (`Verification failure`, `BAD signature`), ponieważ podpisy odnoszą się do oryginalnej zawartości dokumentu.

### 1.13. Co to jest odcisk palca (*fingerprint*)?

Jest to wyliczony na podstawie danych klucza publicznego identyfikator, używany do porównywania i rozpoznawania kluczy. W zadaniu 1.4 fingerprinty odczytano na Ubuntu i Kali; ich zgodność potwierdziła, że oba systemy posługiwały się tymi samymi kluczami publicznymi. Dla wiarygodnego potwierdzenia tożsamości właściciela warto porównywać fingerprint niezależnym, zaufanym kanałem.

### 1.14. Czy zmiana jednego znaku szyfrogramu umożliwiła poprawne odszyfrowanie?

Po zmianie jednego znaku GPG zgłosił **`CRC error`**, czyli wykrył niezgodność sumy kontrolnej ASCII Armor.

### 1.15. Czym różnią się podpisy OpenPGP ECC i RSA?

Ed25519 i RSA opierają się na innych mechanizmach matematycznych i wykorzystują klucze o innej strukturze. W eksperymencie podpis ECC zapisany w ASCII Armor zajmował **269 B**, a podpis RSA-3072 **699 B**. Różnica obejmuje także format OpenPGP i kodowanie tekstowe. Oba podpisy zostały poprawnie zweryfikowane w zadaniu 1.6. Mniejszy rozmiar podpisu nie jest samodzielną miarą bezpieczeństwa.

### 1.16. Czy można podpisać wiadomość kluczem publicznym?

Nie w sensie poprawnego podpisu cyfrowego zapewniającego uwierzytelnienie nadawcy. **Podpis tworzy się kluczem prywatnym, a weryfikuje publicznym.** Operacja dostępna każdemu posiadaczowi klucza publicznego nie dowodziłaby tożsamości właściciela klucza prywatnego.

# 2. Infrastruktura PKI — utworzenie urzędu certyfikacji

## 2.1–2.2. Konfiguracja Easy-RSA i utworzenie CA

Na Ubuntu skonfigurowano narzędzie Easy-RSA do laboratorium PKI. W pliku `vars` ustawiono dane identyfikujące środowisko testowe, m.in. kraj `PL`, miasto `Wroclaw`, organizację `Politechnika Wroclawska` i jednostkę `PWR`.

Po inicjalizacji PKI wykonano `./easyrsa build-ca nopass`, nadając urzędowi nazwę **`LAB7 Root CA`**. Utworzono:

| Plik | Przeznaczenie |
| :-- | :-- |
| `pki/ca.crt` | Publiczny, samopodpisany certyfikat CA |
| `pki/private/ca.key` | Prywatny klucz CA służący do podpisywania certyfikatów |

Polecenie `openssl x509` potwierdziło `subject=CN = LAB7 Root CA`.

![Rysunek 12. Poprawne utworzenie urzędu certyfikacji LAB7 Root CA](2.2.png)

**Wniosek:** CA tworzy punkt zaufania dla certyfikatów wydawanych serwerowi i klientowi. Opcja `nopass` ułatwia ćwiczenie, lecz niezabezpieczony hasłem klucz CA nie jest właściwym rozwiązaniem produkcyjnym. Publiczny certyfikat CA można przekazywać, natomiast `ca.key` musi pozostać poufny.

# 3. Certyfikaty serwera i klienta oraz X.509

## 3.1–3.3. Wydanie i sprawdzenie certyfikatów

Za pomocą Easy-RSA przygotowano certyfikaty dla serwera `server` i klienta `client1`, podpisane przez `LAB7 Root CA`. Na Ubuntu wykonano weryfikację obu certyfikatów wobec certyfikatu CA.

| Certyfikat | Wynik `openssl verify -CAfile pki/ca.crt ...` |
| :-- | :-- |
| `pki/issued/server.crt` | `OK` |
| `pki/issued/client1.crt` | `OK` |

![Rysunek 13. Poprawna weryfikacja certyfikatów serwera i klienta](3.3.png)

## 3.1. Jaki algorytm podpisu zastosowano w certyfikacie?

Z certyfikatu `server.crt` odczytano:

```text
Signature Algorithm: sha256WithRSAEncryption
```

Oznacza to, że certyfikat został podpisany przez CA z użyciem RSA i SHA-256.

## 3.2. Jaki algorytm klucza publicznego zastosowano?

Z odczytu certyfikatu serwera:

```text
Public Key Algorithm: rsaEncryption
Public-Key: (2048 bit)
Exponent: 65537 (0x10001)
```

Certyfikat zawiera więc klucz publiczny RSA o długości 2048 bitów, z wykładnikiem publicznym 65537. Algorytm klucza podmiotu i algorytm podpisu CA to dwie odrębne właściwości certyfikatu.

## 3.3. Jaka jest wersja standardu X.509?

W certyfikacie serwera widnieje:

```text
Version: 3 (0x2)
```

Wykorzystano **X.509 v3**, który umożliwia zapis rozszerzeń, m.in. przeznaczenia klucza i nazw alternatywnych.

## 3.4. Jakie inne dane można odczytać z certyfikatu?

| Pole | Wartość zaobserwowana dla serwera |
| :-- | :-- |
| Subject | `CN = server` |
| Issuer | `CN = LAB7 Root CA` |
| Ważny od | 15.11.2026 20:57:57 GMT |
| Ważny do | 17.02.2029 20:57:57 GMT |
| Basic Constraints | `CA:FALSE` |
| Extended Key Usage | `TLS Web Server Authentication` |
| Key Usage | `Digital Signature, Key Encipherment` |
| Subject Alternative Name | `DNS:server` |

Certyfikat zawiera też numer seryjny, identyfikatory kluczy (*Subject Key Identifier*, *Authority Key Identifier*) i wartość podpisu CA. `CA:FALSE` oznacza, że certyfikat serwera nie jest certyfikatem urzędu CA.

![Rysunek 14. Wersja, algorytmy i podstawowe dane certyfikatu X.509 serwera](x509-1.png)

![Rysunek 15. Rozszerzenia X.509 i podpis certyfikatu](x509-2.png)

## 3.5. Parametry DH i klucz `tls-auth` dla OpenVPN

Na Ubuntu wygenerowano parametry Diffiego-Hellmana w pliku `pki/dh.pem` i klucz `ta.key` za pomocą polecenia `openvpn --genkey tls-auth ta.key`.

| Plik | Zaobserwowany wynik | Zastosowanie |
| :-- | :-- | :-- |
| `pki/dh.pem` | Parametry DH, 2048 bitów | Materiał do uzgadniania sekretu w konfiguracjach wykorzystujących klasyczne DH |
| `ta.key` | Plik utworzony, 636 B | Wspólny tajny klucz do ochrony kanału sterującego OpenVPN (`tls-auth`) |

![Rysunek 16. Wygenerowanie parametrów DH i pliku ta.key](dh_ta.png)

**Wniosek:** przygotowano materiały kryptograficzne wymagane w odpowiednim wariancie konfiguracji OpenVPN. Nie zestawiano rzeczywistego tunelu VPN, ponieważ nie było to wymagane w przedstawionej instrukcji laboratorium.


## 3.6. Unieważnienie certyfikatu klienta i lista CRL

W ramach eksperymentu sprawdzono mechanizm unieważniania certyfikatów w infrastrukturze PKI. W tym celu wykorzystano wcześniej wystawiony certyfikat klienta `client1`.ktor


Za pomocą narzędzia Easy-RSA wykonano polecenie:

```bash
./easyrsa revoke client1
```

Po zatwierdzeniu operacji certyfikat klienta został oznaczony jako unieważniony. Program poinformował również o przeniesieniu powiązanych plików do katalogu `revoked`.

![Rysunek 17. Unieważnienie certyfikatu klienta client1](revoke.png)

Następnie wygenerowano listę unieważnionych certyfikatów CRL (Certificate Revocation List):

```bash
./easyrsa gen-crl
```

Lista została zapisana w pliku `pki/crl.pem`. Jej zawartość wyświetlono poleceniem:

```bash
openssl crl -in pki/crl.pem -noout -text
```

W sekcji `Revoked Certificates` widoczny jest numer seryjny unieważnionego certyfikatu oraz data jego unieważnienia. Potwierdza to, że wygenerowana lista CRL zawiera informację o wycofanym certyfikacie.

![Rysunek 18. Wygenerowana lista CRL zawierająca unieważniony certyfikat](crl.png)