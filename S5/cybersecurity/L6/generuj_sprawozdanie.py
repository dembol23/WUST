#!/usr/bin/env python3
"""Tworzy spójne sprawozdanie LAB6 z bieżących pomiarów i zachowanych dowodów DH.

Wykorzystanie: python3 generuj_sprawozdanie.py [--pdf]
- raport.md powstaje z wyniki/wyniki_surowe.csv, bez zgadywania liczb.
- część DH pochodzi z poprzednich rzeczywistych eksperymentów (zrzuty i sekret).
- opcjonalne PDF/HTML przy zainstalowanych pandoc oraz weasyprint.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import platform
import statistics
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALGOS = ['md5','sha1','sha256']
BITS = [8,12,16,20]

def group_num(n):
    # Mediana 30 liczb całkowitych może być połówkowa: zachowaj .5 zamiast zaokrąglać.
    out = f'{n:,.1f}' if n % 1 else f'{n:,.0f}'
    return out.replace(',', ' ').replace('.', ',')

def md_table(header, data):
    return '| ' + ' | '.join(header) + ' |\n| ' + ' | '.join([':--'] + ['--:']*(len(header)-1)) + ' |\n' + '\n'.join('| ' + ' | '.join(str(x) for x in row) + ' |' for row in data)

def html_combined_table(rows):
    import html
    labels={'md5':'MD5','sha1':'SHA-1','sha256':'SHA-256'}
    parts=['<table class="results"><thead><tr><th rowspan="2">Algorytm</th><th rowspan="2">Wspólne bity k</th><th colspan="2">Mediana liczby prób</th><th rowspan="2">Stosunek prób</th><th colspan="2">Mediana czasu [s]</th></tr><tr><th>Jeden dokument</th><th>Dwa dokumenty</th><th>Jeden dokument</th><th>Dwa dokumenty</th></tr></thead><tbody>']
    for alg in ALGOS:
        for idx, k in enumerate(BITS):
            one=stats_for(rows,alg,k,'jeden')
            two=stats_for(rows,alg,k,'dwa')
            td=f'<td rowspan="{len(BITS)}"><strong>{labels[alg]}</strong></td>' if idx==0 else ''
            parts.append(f'<tr>{td}<td>{k}</td><td>{group_num(one["attempts"])}</td><td>{group_num(two["attempts"])}</td><td>{one["attempts"]/two["attempts"]:.1f}×</td><td>{one["time"]:.6f}</td><td>{two["time"]:.6f}</td></tr>')
    parts.append('</tbody></table>')
    return '\n'.join(parts)

def stats_for(rows, alg, bits, mode):
    subset=[r for r in rows if r['algorytm']==alg and int(r['bity'])==bits and r['metoda']==mode]
    success=[r for r in subset if r['znaleziono']=='TAK']
    if not success:
        return None
    return {'attempts':statistics.median(int(r['liczba_prob']) for r in success),
            'time': statistics.median(float(r['czas_s']) for r in success),
            'success':len(success),'total':len(subset)}

def hash_details(alg, mode):
    a=HERE/'wyniki'/'dowody'/f'{alg}_k16_{mode}_A.txt'
    b=HERE/'wyniki'/'dowody'/f'{alg}_k16_{mode}_B.txt'
    da=hashlib.new(alg,a.read_bytes()).hexdigest()
    db=hashlib.new(alg,b.read_bytes()).hexdigest()
    assert a.read_bytes() != b.read_bytes()
    assert da[:4]==db[:4] and da != db
    return da,db

def run_render():
    html=HERE/'sprawozdanie.html'
    pdf=HERE/'sprawozdanie.pdf'
    css=HERE/'report.css'
    subprocess.run(['pandoc',str(HERE/'sprawozdanie.md'),'-f','markdown','-t','html5','--standalone','--resource-path',str(HERE),'--css','report.css','--metadata','title=LAB6 sprawozdanie','-o',str(html)],check=True)
    subprocess.run(['weasyprint',str(html),str(pdf)],check=True)
    print('Utworzono:',html,pdf)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pdf',action='store_true',help='Dodatkowo utwórz HTML/PDF (pandoc + weasyprint)')
    args=ap.parse_args()
    a=(HERE/'dokumenty'/'A.txt').read_text(encoding='utf-8')
    b=(HERE/'dokumenty'/'B.txt').read_text(encoding='utf-8')
    with (HERE/'wyniki'/'wyniki_surowe.csv').open(encoding='utf-8',newline='') as f:
        rows=list(csv.DictReader(f))
    expected_pairs={(a,k,m) for a in ALGOS for k in BITS for m in ('jeden','dwa')}
    groups={(r['algorytm'], int(r['bity']), r['metoda']) for r in rows}
    if groups != expected_pairs:
        raise SystemExit(f'Niekompletne grupy konfiguracji: {expected_pairs ^ groups}')
    grouped_counts={sum(1 for r in rows if r['algorytm']==a and int(r['bity'])==k and r['metoda']==m) for a,k,m in expected_pairs}
    if len(grouped_counts)!=1:
        raise SystemExit('Nierówna liczba powtórzeń między konfiguracjami')
    repetitions=grouped_counts.pop()
    if repetitions != 30 or len(rows)!=len(expected_pairs)*30:
        raise SystemExit(f'Oczekiwano 30 powtórzeń × 24 warianty = 720 wyników, odczytano {len(rows)}')
    for a,k,m in expected_pairs:
        reps=sorted(int(r['powtorzenie']) for r in rows if (r['algorytm'],int(r['bity']),r['metoda'])==(a,k,m))
        if reps != list(range(1,repetitions+1)):
            raise SystemExit(f'Nieciągłe numery powtórzeń: {a} {k} {m}')
    if any(r['znaleziono']!='TAK' for r in rows):
        raise SystemExit('Wystąpiła nieudana próba: raport wymaga osobnego opisu brakujących trafień')
    attempts=[]; times=[]
    for alg in ALGOS:
        for k in BITS:
            x=stats_for(rows,alg,k,'jeden')
            y=stats_for(rows,alg,k,'dwa')
            if x is None or y is None:
                raise SystemExit(f'Brakuje udanego pomiaru {alg}/{k}')
            attempts.append((alg.upper().replace('SHA1','SHA-1').replace('SHA256','SHA-256'),k,group_num(x['attempts']),group_num(y['attempts']),f"{x['attempts']/y['attempts']:.1f}×"))
            times.append((alg.upper().replace('SHA1','SHA-1').replace('SHA256','SHA-256'),k,f"{x['time']:.6f}",f"{y['time']:.6f}"))
    selected1=next(r for r in rows if r['algorytm']=='sha256' and int(r['bity'])==16 and r['metoda']=='jeden' and int(r['powtorzenie'])==1)
    selected2=next(r for r in rows if r['algorytm']=='sha256' and int(r['bity'])==16 and r['metoda']=='dwa' and int(r['powtorzenie'])==1)
    digest1=hash_details('sha256','jeden'); digest2=hash_details('sha256','dwa')
    m_one=stats_for(rows,'sha256',16,'jeden'); m_two=stats_for(rows,'sha256',16,'dwa')
    dh_template=(HERE/'materialy_DH'/'czesc_DH.md').read_text(encoding='utf-8')
    sha_a=hashlib.sha256(a.encode('utf-8')).hexdigest()
    sha_b=hashlib.sha256(b.encode('utf-8')).hexdigest()
    text=f'''# LABORATORIUM NR 6 — SPRAWOZDANIE

## Jednokierunkowe funkcje skrótu i algorytmy wymiany klucza

**Przedmiot:** Cyberbezpieczeństwo  
**Autor:** Wiktor Dembny, nr indeksu 284317  
**Pomiary funkcji skrótu:** 11 listopada 2026 r. (seria 30 powtórzeń)  
**Wymiana klucza DH:** 9 listopada 2026 r. (zachowane wyniki z dwóch maszyn wirtualnych)  
**Środowisko pomiarów hashy:** Python {platform.python_version()}, {platform.system()} {platform.machine()}, `hashlib`.  
**Środowisko DH:** Ubuntu Server i Kali Linux, OpenSSL.

## Cel i zakres ćwiczenia

Celem zadania było porównanie kosztu wyszukiwania częściowych zgodności funkcji skrótu oraz praktyczne zademonstrowanie uzgodnienia sekretu Diffiego–Hellmana. Eksperymenty hashujące wykonano w Pythonie jako **funkcjonalny odpowiednik eksperymentów wskazanych w CrypTool**; interfejs CrypTool nie był używany. Część DH opiera się na **wcześniej wykonanym doświadczeniu** na Kali i Ubuntu — nie generowano nowych kluczy DH podczas zmiany tekstów A i B. W raporcie celowo pominięto instalację systemów i konfigurację VirtualBox.

---

# 1. Jednokierunkowe funkcje skrótu

## Metodyka i dokumenty wejściowe

Dokumenty zawierają dokładnie poniższe treści, zapisane w UTF-8, **bez końcowego znaku nowej linii**. Nazwy plików: `dokumenty/A.txt` i `dokumenty/B.txt`.

**Dokument A** ({len(a.encode('utf-8'))} bajtów UTF-8):

> {a}

**Dokument B** ({len(b.encode('utf-8'))} bajtów UTF-8):

> {b}

SHA-256 niezmodyfikowanego dokumentu A: `{sha_a}`.  
SHA-256 niezmodyfikowanego dokumentu B: `{sha_b}`.

Aby tworzyć różne wiadomości bez zmiany cytowanej wypowiedzi, program dopisywał do dokumentów **znacznik laboratoryjny z numerem wariantu**. Modyfikacje występowały wyłącznie w dopisywanym sufiksie. Pierwotna treść pozostawała nienaruszona.

Zbadano **MD5, SHA-1 i SHA-256** przy wymaganej zgodności pierwszych **8, 12, 16 lub 20 bitów** skrótu. W każdej konfiguracji wykonano po **{repetitions} niezależnych powtórzeń** dla dwóch metod:

1. **Jeden dokument:** modyfikowano tylko A, a B pozostawał stałym celem. Szukano prefiksu równego ustalonemu prefiksowi hasha B.
2. **Dwa dokumenty:** modyfikowano A i B i szukano dowolnego prefiksu wspólnego dla obu rodzin wariantów.

Liczba prób oznacza **liczbę rzeczywiście obliczonych skrótów**, nie liczbę porównań wszystkich możliwych par. Czas mierzono `time.perf_counter()` i obejmował także narzut Pythona oraz słowników przechowujących prefiksy. Podsumowania są **medianami z {repetitions} prób** (dla parzystej liczby prób: średnia 15. i 16. wartości); wszystkie {len(rows)} pomiarów zapisano w `wyniki/wyniki_surowe.csv`. Ze względu na pseudolosowy charakter wyników funkcji skrótu, liczba prób i czas konkretnych eksperymentów mogą się istotnie różnić pomiędzy seriami. Wskazane limity prób nie były dowodem gwarantowanego sukcesu, choć w zapisanych pomiarach znaleziono wszystkie dopasowania.

**Zastrzeżenie:** wykrywana jest zgodność skróconego, k-bitowego prefiksu, a nie pełna kolizja MD5, SHA-1 czy SHA-256. Dokumenty mogą być całkowicie różne; podobieństwo treści nie jest wymagane. Wszystkie pomiary są nowymi wynikami uzyskanymi dla wskazanych wyżej tekstów A i B.

## 1.1. Próba ataku na funkcję skrótu

Najpierw dla SHA-256 i k = **16 bitów** szukano wersji dokumentów, których cztery pierwsze znaki szesnastkowe hasha są jednakowe (4 znaki × 4 bity = 16 bitów).

**Jeden modyfikowany dokument — pojedyncza udana próba:** program znalazł dopasowanie po **{group_num(int(selected1['liczba_prob']))}** obliczeniach skrótu w **{float(selected1['czas_s']):.6f} s**. Wspólny prefiks: `{digest1[0][:4]}`.

- Hash A: `{digest1[0]}`.
- Hash B: `{digest1[1]}`.

**Dwa modyfikowane dokumenty — pojedyncza udana próba:** dopasowanie znaleziono po **{group_num(int(selected2['liczba_prob']))}** obliczeniach skrótu w **{float(selected2['czas_s']):.6f} s**. Wspólny prefiks: `{digest2[0][:4]}`.

- Hash A: `{digest2[0]}`.
- Hash B: `{digest2[1]}`.

W obu eksperymentach pełne hashe są różne. Konkretne wersje dokumentów zapisano w katalogu `wyniki/dowody/`.

**Wniosek:** program odnalazł częściowe zgodności skrótów dwóch różnych wiadomości. Jest to demonstracja wyszukiwania prefiksów, **nie złamanie pełnego SHA-256**.

## 1.2. Różne konfiguracje ataku

Zmieniano rodzaj funkcji skrótu, liczbę zgodnych bitów i sposób modyfikowania dokumentów. Zestawienie median liczby prób:

{html_combined_table(rows)}

*Stosunek prób jest ilorazem median liczby prób. Przy 30 powtórzeniach mediana liczby prób może kończyć się na 0,5 — jest wtedy średnią z 15. i 16. wyniku, a nie liczbą prób pojedynczego uruchomienia.*

**Interpretacja:** wynik stanowi medianę z 30 prób dla każdej konfiguracji, co ogranicza wpływ przypadkowych szybkich lub późnych trafień. Dla tej samej wartości k prawdopodobieństwo dopasowania prefiksu jest zbliżone dla wszystkich trzech funkcji; różne liczby prób wynikają z konkretnych trafień. Również 30 powtórzeń nie stanowi porównania odporności na pełne kolizje ani precyzyjnego benchmarku szybkości samej funkcji hashującej.

## 1.3. Wpływ długości wspólnego ciągu bitów

Przy dopasowaniu do jednego, stałego prefiksu każdy nowy kandydat ma prawdopodobieństwo sukcesu około `1 / 2^k`. Stąd oczekiwana liczba obliczeń skrótu jest rzędu **2^k**; dodanie czterech bitów zwiększa tę wartość około **16 razy**. Dla dwóch modyfikowanych dokumentów można porównywać wiele prefiksów po obu stronach, dlatego koszt ma rząd wielkości **2^(k/2)** (efekt urodzinowy). Dokładne wyniki nie rosną idealnie monotonicznie z powodu losowości trafienia, narzutu programu oraz zmienności czasów wykonania.

![Mediana liczby prób przy dopasowaniu dokumentu A do stałego B](wyniki/figury/01_jeden_dokument_proby.png)

*Rys. 1. Liczba obliczonych hashy przy modyfikowaniu jednego dokumentu; oś Y jest liniowa.*

![Mediana liczby prób przy modyfikowaniu A i B](wyniki/figury/02_dwa_dokumenty_proby.png)

*Rys. 2. Liczba obliczonych hashy przy modyfikowaniu obu dokumentów.*

## 1.4. Wpływ wyboru funkcji skrótu na czas

Przy tym samym k MD5, SHA-1 i SHA-256 mają po **2^k potencjalnych prefiksów k-bitowych**. Różnice czasu zależą od wydajności algorytmu i biblioteki, liczby prób do trafienia oraz narzutu obliczeń w Pythonie. W szczególności nie należy interpretować szybszego pojedynczego trafienia jako dowodu większej słabości kryptograficznej.

**Wniosek:** wybór funkcji może zmieniać czas realizacji eksperymentu, lecz ten test nie pozwala porównać odporności na **pełne** kolizje. Wyniki czasu i liczby prób znajdują się w jednej tabeli w punkcie 1.2; nie powielano ich na dodatkowym wykresie.

## 1.5. Przewaga modyfikowania dwóch dokumentów

Dla jednego dokumentu trzeba trafić w konkretny prefiks B. Przy dwóch dokumentach wystarczy dowolny wspólny prefiks z dwóch zbiorów, co daje wiele potencjalnych dopasowań i pozwala wykorzystać atak urodzinowy. Przykładowo dla SHA-256 i k = 16 mediana wyniosła **{group_num(m_one['attempts'])}** prób w wariancie jednego dokumentu oraz **{group_num(m_two['attempts'])}** prób dla dwóch dokumentów (w tej serii ok. **{m_one['attempts']/m_two['attempts']:.1f} raza** mniej). Wynik konkretnej próby nie musi pokrywać się z wartościami teoretycznymi, które opisują **średnie oczekiwania**, a nie gwarantowane liczby prób.

*Te same serie pomiarowe stanowią podstawę punktów 1.2–1.5; nie były to odrębne doświadczenia.*

## 1.6. Czy funkcjom skrótu można ufać?

Tak, jeśli stosuje się odpowiedni, współczesny algorytm i właściwy sposób weryfikacji. Znalezienie jednakowych 8–20 bitów początku skrótu nie oznacza znalezienia pełnej kolizji SHA-256. Sam hash nie uwierzytelnia autora danych — do tego służą m.in. podpis cyfrowy lub HMAC. Istotne jest także, aby wzorcowy hash pochodził z zaufanego źródła.

## 1.7. Znane problemy MD5 i funkcji SHA

**MD5** i **SHA-1** mają znane, praktyczne ataki na pełne kolizje i nie powinny być używane w nowych zastosowaniach wymagających odporności na kolizje. **SHA-256** z rodziny SHA-2 nie ma znanej praktycznej metody znalezienia pełnej kolizji. W niniejszych pomiarach nie wykorzystywano realnych kryptograficznych słabości MD5 ani SHA-1 — sprawdzano jedynie zgodność krótkich prefiksów, którą można uzyskać także w bezpiecznych funkcjach skrótu.

---

{dh_template}

## Wnioski końcowe

Na podstawie **{len(rows)} nowych pomiarów (30 powtórzeń każdej konfiguracji)** dla zastąpionych tekstów A i B stwierdzono, że koszt uzyskania dłuższego wspólnego prefiksu rośnie bardzo szybko, a umożliwienie modyfikowania dwóch dokumentów zmniejsza spodziewaną liczbę prób dzięki efektowi urodzinowemu. Pomiar pojedynczego trafienia jest zmienny i nie stanowi samodzielnego dowodu statystycznego. Żaden z eksperymentów nie oznacza pełnego złamania SHA-256.

W **wcześniejszym eksperymencie OpenSSL** Ubuntu Server i Kali Linux wyznaczyły jednakowy 256-bajtowy sekret DH (co potwierdzono `cmp`). Dowodzi to poprawności wymiany w warunkach laboratoryjnych, ale nieuwierzytelnione DH nie chroni samo z siebie przed podszyciem się pod uczestnika.

**Załączniki:** dokumenty A/B, {len(rows)} surowych pomiarów CSV, 3 wykresy, przykłady znalezionych dopasowań, zachowane zrzuty eksperymentu DH, skrypt pomiarowy i instrukcja.
'''
    (HERE/'sprawozdanie.md').write_text(text,encoding='utf-8')
    print('Utworzono:',HERE/'sprawozdanie.md')
    if args.pdf:
        run_render()

if __name__=='__main__':
    main()
