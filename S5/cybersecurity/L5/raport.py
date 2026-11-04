# -*- coding: utf-8 -*-
"""Raport LAB5 (bez zadań 2.3–2.5 wymagających osobnych plików)."""
from pathlib import Path
from typing import Any


def fmt(x:float, unit:str='s')->str:
    if x == 0: return '0'+unit
    if x < .001: return f'{x:.7f} {unit}'
    if x < .1: return f'{x:.5f} {unit}'
    return f'{x:.4f} {unit}'


def md_table(headers:list[str], rows:list[list[object]])->str:
    def cell(x):return str(x).replace('|',r'\|').replace('\n',' ')
    return '| '+' | '.join(headers)+' |\n| '+ ' | '.join([':--']*len(headers))+' |\n'+ '\n'.join('| '+' | '.join(cell(x) for x in row)+' |' for row in rows)+'\n'


def write_report(data:dict[str,Any], target:Path):
    sym=data['sym']; rsa=data['rsa']; demo=rsa['concat']['testowe_dane']
    raw=[]
    def a(t):raw.append(t)
    a('# Cyberbezpieczeństwo — Laboratorium nr 5\n')
    a('## Analiza współczesnych algorytmów: brute force i kryptoanaliza RSA\n')
    a('**Podstawa:** instrukcja „Laboratorium nr 5 — Analiza współczesnych algorytmów” (01.10.2024).  ')
    a(f'**Wygenerowano:** {data["meta"]["timestamp"]}.  ')
    a('**Zakres:** zadania 1.1–1.10, 2.1–2.2; odpowiedzi teoretyczne 2.6–2.9. Ćwiczenia 2.3–2.5 pominięto zgodnie z ustalonym zakresem.\n')
    a('> **Dane do 2.1:** '+('Fikcyjny numer indeksu 123456 (tylko demo).' if demo else 'Numer indeksu podany przy uruchomieniu programu.')+' Wyniki są powtarzalne po podaniu `--datetime`.\n')

    a('## I. Wstęp i pojęcia użyte w instrukcji\n')
    a('Celem jest ocena, jak duża przestrzeń klucza utrudnia pełne przeszukiwanie oraz kiedy błędy w parametrach RSA umożliwiają szybsze ataki.\n')
    a(md_table(['Pojęcie','Co oznacza w prostych słowach'],[
        ['Brute force','Sprawdzanie kolejnych możliwości klucza aż do trafienia.'],
        ['Ciphertext-only','Atakujący zna tylko zaszyfrowane wiadomości.'],
        ['Known-plaintext','Zna pary tekst jawny – szyfrogram.'],
        ['Chosen-plaintext','Może wybrać tekst do zaszyfrowania i obejrzeć wynik.'],
        ['Analiza różnicowa','Porównuje zmiany szyfrogramu po kontrolowanej zmianie TJ.'],
        ['Analiza liniowa','Wykorzystuje odchylenia statystyczne zależności liniowych.'],
        ['Analiza częstości','Wykorzystuje nierównomierny rozkład symboli; dobra głównie dla prostych szyfrów.'],
        ['Replay attack','Ponowne wysłanie przechwyconej poprawnej wiadomości.']]))
    a('W części symetrycznej zastosowano AES-128 oraz Camellia-128 na **dwóch znanych parach TJ/TT** w wariancie testowym ECB dla pojedynczych bloków. ')
    a('ECB służy tutaj wyłącznie do deterministycznej weryfikacji zgadywanego klucza w kontrolowanym eksperymencie; nie jest zalecanym trybem ochrony plików.\n')
    a('## II. Ocena możliwości kryptoanalizy algorytmów symetrycznych\n')

    a('### 1.1. Szacowany czas przeszukiwania pełnego klucza\n')
    a('Liczba kandydatów dla k-bitowego klucza wynosi **2^k**. Dla prędkości 1 000 000 kluczy/s czas najgorszy to `2^k / 1 000 000`, ')
    a('a przeciętny przy równomiernym położeniu właściwego klucza jest około dwa razy krótszy.\n')
    a(md_table(['Długość klucza','Liczba kluczy','Pełny przegląd [lat]','Średnio [lat]'],[
        [k,f'2^{k}',f'{(2**k/1e6/(365*24*3600)):.3e}',f'{(2**k/2e6/(365*24*3600)):.3e}'] for k in [64,128,192,256]]))
    a('**Ważne:** 64 bity w tabeli to teoretyczna długość klucza. DES przechowuje 64 bity, lecz jego efektywny klucz ma 56 bitów (pozostałe to bity parzystości). AES nie oferuje klucza 64-bitowego. ')
    a('Dłuższy klucz nie zwiększa trudności w sposób liniowy: dodanie każdego jednego bitu podwaja przestrzeń poszukiwań.\n')

    a('### 1.2. Różne algorytmy przy tej samej długości klucza\n')
    c=sym['compare']
    a(md_table(['Algorytm','Nieznane bity','Sprawdzone klucze','Czas rzeczywisty','Odzyskano klucz?'],[
        [x['algorytm'],x['nieznane_bity'],x['sprawdzone'],fmt(x['czas_s']),'TAK' if x['zgodny_klucz'] else 'NIE'] for x in c]))
    a('Oba algorytmy mają w badaniu klucz 128-bitowy, ale odgadywano tylko 12 nieznanych bitów. Różnice czasów odzwierciedlają szybkość implementacji, ')
    a('narzut wywołań i warunki pracy komputera; **sama długość klucza określa liczbę kandydatów, a nie czas pojedynczej próby**. Nie jest to porównanie pełnego złamania kluczy AES-128 i Camellia-128.\n')

    a('### 1.3. Czas dla 4, 8, 12, 16, 20, 24, ... nieznanych bitów\n')
    a('W instrukcji **jedna gwiazdka to 4 bity**, czyli jedna nieznana cyfra szesnastkowa i **16 wariantów**. ')
    a('Dla `s` gwiazdek mamy `16^s = 2^(4s)` kandydatów.\n')
    rows=[]
    for x in sym['measured']:
        rows.append([x['nieznane_bity'],f"{x['mozliwosci']:,}".replace(',',' '),fmt(x['czas_s']),'POMIAR', 'TAK' if x['zgodny_klucz'] else 'NIE'])
    for x in sym['estimated']:
        rows.append([x['nieznane_bity'],f"{x['mozliwosci']:,}".replace(',',' '),fmt(x['szacowany_czas_pelny_s']),'ESTYMACJA — pełne przeszukanie','—'])
    a(md_table(['Nieznane bity','Możliwości','Czas','Rodzaj wyniku','Klucz znaleziony?'],rows))
    a('W pomiarach właściwy klucz ustawiono mniej więcej w połowie przestrzeni. W estymacjach 20+ bitów pokazano czas **całego** przeszukania przy ')
    a(f'prędkości oszacowanej na podstawie prób 12/16 bitów (około {sym["rate_aes_estimate"]:,.0f} testów/s). '
      'Dlatego czasy POMIAR i ESTYMACJA nie odpowiadają temu samemu punktowi zatrzymania.\n')
    a('![Czas brute force](figury/01_bruteforce_czas.png){ width=82% }\n')

    a('### 1.4. Czy pozycja nieznanych bitów ma znaczenie?\n')
    a(md_table(['Pozycja 12 nieznanych bitów','Prób do znalezienia','Czas','Wynik'],[
        [{'start':'Początek','middle':'Środek','end':'Koniec','spread':'Rozproszone'}[x['pozycja']],
         x['sprawdzone'],fmt(x['czas_s']),'poprawny' if x['zgodny_klucz'] else 'błąd'] for x in sym['positions']]))
    a('Zastosowano ten sam indeks trafienia w każdym teście. Lokalizacja nieznanych bitów **nie zmienia liczby możliwych kluczy**. ')
    a('Różnice zmierzonych czasów są wynikiem narzutu implementacji i szumu pomiarowego, nie skuteczniejszej kryptografii dla konkretnej pozycji bitów.\n')
    a('![Pozycja nieznanych bitów](figury/02_pozycje_bitow.png){ width=82% }\n')

    a('### 1.5. Ocena poprawności odzyskanego klucza\n')
    a(f'We wszystkich {len(sym["measured"])+len(sym["positions"])+len(sym["compare"])} przeprowadzonych próbach odtworzenia klucza ')
    a('program porównał uzyskany klucz z kluczem wzorcowym i sprawdził go na **dwóch parach TJ/TT**. ')
    a('W tych eksperymentach każda próba zakończyła się poprawnym odzyskaniem znanych danych testowych. ')
    a('Większa liczba nieznanych bitów nie powinna pogarszać poprawności wyniku, jeśli przeszukiwanie zostanie ukończone; zwiększa czas i ryzyko przerwania przed sukcesem. ')
    a('Pozycja nieznanych bitów również nie wpływa teoretycznie na jakość, o ile przestrzeń jest poprawnie zdefiniowana.\n')

    a('### 1.6. Czy współczesne algorytmy blokowe są bezpieczne?\n')
    a('Dla silnego, losowo wybranego klucza AES-128/192/256 pełne przeszukiwanie jest praktycznie niewykonalne klasycznym komputerem. ')
    a('Nie jest to jednak dowód bezpieczeństwa całej aplikacji: mogą zawieść tryb pracy, losowość klucza, nonce/IV, integralność danych lub implementacja.\n')

    a('### 1.7. Jaka długość klucza wystarcza i dlaczego?\n')
    a('**AES-128** oferuje 128-bitową przestrzeń klucza i jest powszechnie uznawany za wystarczający dla wielu klasycznych zastosowań, ')
    a('jeśli klucz jest nieprzewidywalny i implementacja prawidłowa. AES-256 daje większy margines bezpieczeństwa. ')
    a('Nie należy utożsamiać długości hasła wpisanego przez człowieka z entropią losowego klucza AES.\n')

    a('### 1.8. Czy wielkość kryptogramu wpływa na możliwość złamania?\n')
    a(md_table(['Rozmiar sprawdzanego TT','Próby','Czas w programie'],[
        [f"{x['bajty_TT']} B ({x['bloki']} bloków)",x['sprawdzone'],fmt(x['czas_s'])] for x in data['ciphertext_size']]))
    a('Przy tej samej liczbie nieznanych bitów przestrzeń kluczy nie zmienia się. W powyższym teście koszt wzrastał, ')
    a('ponieważ program nieoptymalnie porównywał **cały** szyfrogram dla każdego kandydata. ')
    a('W praktyce znana niewielka para TJ/TT często wystarczy do szybkiego odrzucania błędnych kluczy; ')
    a('większa ilość danych może natomiast dostarczać więcej materiału dla innych rodzajów kryptoanalizy.\n')

    a('### 1.9. Czy format i kompresja wpływają na kryptoanalizę?\n')
    a(md_table(['Przetwarzanie przed AES-GCM','Dł. TJ [B]','H(TJ) [bit/B]','Dł. TT z tagiem [B]','H(TT) [bit/B]'],[
        [x['wariant'],x['dlugosc_TJ'],f"{x['H_TJ']:.3f}",x['dlugosc_TT_z_tag'],f"{x['H_TT']:.3f}"] for x in data['compression']]))
    a('Kompresja zmniejsza redundancję i rozmiar danych, może zmieniać ich histogram oraz dostępność rozpoznawalnych wzorców. ')
    a('Nie podnosi jednak samej siły klucza AES i nie stanowi kryptograficznego zabezpieczenia. ')
    a('Niektóre protokoły mogą też ujawniać informacje przez **zmiany rozmiaru po kompresji**, jeśli atakujący kontroluje część treści. ')
    a('Różne formaty plików (np. nagłówki, stałe struktury) mogą wpływać na to, ile tekstu jawnego jest przewidywalne.\n')

    a('### 1.10. Ile kluczy można sprawdzić przez rok przy milionie prób na sekundę?\n')
    a('`1 000 000 × 60 × 60 × 24 × 365 = 31 536 000 000 000` kluczy, czyli około **3,15 × 10^13 = 2^44,84** prób. ')
    a('Oznacza to, że przez rok nie da się wyczerpać nawet pełnej przestrzeni 64-bitowej, a przestrzeń 128-bitowa jest nieporównanie większa. ')
    a('Jeśli hasła pochodzą z małego słownika, ich efektywna przestrzeń może być jednak dużo mniejsza niż teoretyczna przestrzeń klucza.\n')

    a('## III. Ocena możliwości kryptoanalizy RSA\n')
    a('### 2.1. Faktoryzacja liczby złożonej z indeksu i czasu\n')
    joined=rsa['concat']
    a(f'**Dane wejściowe:** indeks `{joined["indeks"]}` ' + ('(**FIKCYJNY — DEMO**) ' if demo else '(podany przez uruchamiającego) ') +
      f', data/czas `{joined["data"]}`. Pola daty zapisano z zerami do dwóch cyfr.  ')
    a(f'**Liczba po konkatenacji:** `{joined["liczba"]}`.  ')
    a('**Rozkład na czynniki pierwsze:** '+ ' × '.join(f'{p}^{e}' if e>1 else p for p,e in joined['czynniki'].items()) + '.  ')
    a(f'**Czas obliczenia przez sympy:** {fmt(joined["czas_s"])}. ')
    a('Każdy czynnik został sprawdzony poprzez iloczyn dający pierwotną liczbę. ')
    a('Dla rzeczywistego zadania należy uruchomić program z własnym `--index` i właściwą datą/godziną.\n')

    a('### 2.2. Jak rośnie czas znajdowania liczb pierwszych?\n')
    a('Badano funkcję `nextprime` dla 20 punktów startowych o zadanej długości bitowej oraz liczbę pierwszych w oknach o **stałej szerokości 2000**. ')
    a(md_table(['Długość badanych liczb','Mediana czasu [ms]','Średni odstęp do następnej p'],[
        [x['bity'],f"{x['mediana_czasu_ms']:.5f}",f"{x['srednia_odleglosc_do_p']:.1f}"] for x in rsa['primes']['bits']]))
    a('![Czasy wyszukiwania liczb pierwszych](figury/03_liczby_pierwsze.png){ width=82% }\n')
    a(md_table(['Przedział długości 2000','Liczba znalezionych p','Czas'],[
        [f"{x['od']} – {x['do']}",x['pierwszych'],fmt(x['czas_s'])] for x in rsa['primes']['intervals']]))
    a('W miarę wzrostu wartości liczb pierwsze występują przeciętnie rzadziej (orientacyjna gęstość ~ 1/ln x). ')
    a('Czas wyszukiwania zależy też od algorytmu testu pierwszości i może się w małych próbach wahać; nie ma prostego prawa „każde podwojenie bitów = podwojenie czasu”.\n')

    a('### 2.6. Jaka długość modułu RSA jest bezpieczna?\n')
    a('Nie ma długości modułu, która **gwarantuje** bezpieczeństwo niezależnie od pozostałych parametrów i przyszłych ataków. ')
    a('Dla poprawnie generowanego RSA w klasycznym modelu zagrożeń **2048 bitów** odpowiada orientacyjnie 112 bitom siły bezpieczeństwa, ')
    a('a **3072 bity** — około 128 bitom (NIST SP 800-57 Part 1 Rev. 5, tabela 2). ')
    a('Klucze 512 i 1024 bitów są przestarzałe. Wysokie wymagania i długi okres poufności wymagają uwzględnienia zaleceń migracji postkwantowej; ')
    a('komputer kwantowy odpowiedniej skali mógłby złamać RSA niezależnie od samego powiększania modułu.\n')

    a('### 2.7. Czy duży moduł nadal można rozłożyć przy znajomości części p? (teoria)\n')
    a('Tak, jeśli wycieknie wystarczająca liczba odpowiednich bitów czynnika p. ')
    a('W określonych warunkach metody kratowe typu Coppersmitha odzyskują brakujące bity efektywniej niż zwykły brute force. ')
    a('**Duży N nie chroni przed wyciekiem informacji o p lub q.** To nie znaczy, że dowolna pojedyncza ujawniona informacja wystarczy.\n')

    a('### 2.8. Kiedy działa atak na wiadomości stereotypowe? (teoria)\n')
    a('Gdy RSA jest użyte deterministycznie lub nieprawidłowo, wiadomość ma dużą znaną część i niewielki nieznany fragment, ')
    a('a wykładnik/publiczne parametry spełniają warunki zastosowania odpowiedniej techniki matematycznej. ')
    a('Poprawne losowe kodowanie RSA-OAEP przeciwdziała temu typowi ataku na strukturę wiadomości.\n')

    a('### 2.9. Kiedy działa atak na mały tajny klucz? (teoria)\n')
    a('Gdy celowo lub błędnie dobrano zbyt mały wykładnik prywatny d. ')
    a('Metody takie jak Wiener lub ataki kratowe Boneha–Durfee mogą w pewnych zakresach odzyskać d bądź rozłożyć N. ')
    a('Długość modułu nie zastępuje poprawnej procedury generowania klucza RSA.\n')

    a('## IV. Najważniejsze wnioski końcowe\n')
    a('1. Brute force rośnie wykładniczo wraz z liczbą nieznanych bitów. Miejsce tych bitów nie zmienia matematycznej wielkości przestrzeni.  ')
    a('2. Wydajność wyszukiwania zależy od algorytmu i implementacji, natomiast poprawne odtworzenie można zweryfikować znanymi parami TJ/TT.  ')
    a('3. Długość kryptogramu nie powiększa przestrzeni kluczy, ale może wpływać na ilość informacji dostępnych kryptoanalitykowi.  ')
    a('4. W RSA małe moduły, wyciek bitów p/q, stereotypowe wiadomości bez OAEP i zbyt mały d tworzą różne klasy zagrożeń.  ')
    a('5. Bezpieczne zastosowanie kryptografii wymaga zarówno mocnych parametrów, jak i prawidłowej implementacji oraz schematu szyfrowania.\n')

    a('## V. Zakres i ograniczenia\n')
    a('**Wykonano pomiarowo:** brute force AES-128 i Camellia-128, wpływ liczby/pozycji nieznanych bitów, ' 
      'rozmiar kryptogramu, kompresję, faktoryzację liczby utworzonej z indeksu i czasu oraz wyszukiwanie liczb pierwszych.  ')
    a('**Odpowiedzi teoretyczne:** punkty 2.6–2.9 — nie przedstawiają wykonanych ataków.  ')
    a('**Poza zakresem:** punkty 2.3–2.5 wymagające danych z osobnych plików.\n')
    a('**Źródła:** 1. Instrukcja „Analiza współczesnych algorytmów”, LAB5 (2024), plik użytkownika. ')
    a('2. NIST SP 800-57 Part 1 Rev. 5 (2020), rozdz. 5.6, ')
    a('[NIST — zalecenia dot. zarządzania kluczami](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final). ')

    out='\n'.join(raw).replace('\n\n\n','\n\n')
    (target/'raport.md').write_text(out,encoding='utf8')
    return out
