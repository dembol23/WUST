"""Raport LAB4: surowe RSA bez OAEP, wyłącznie na potrzeby dydaktyczne."""
from __future__ import annotations
from datetime import date
from lab4.core.rsa import textbook_rsa_example


def _f(x, n=3):
    if abs(x)<0.5*10**(-n):
        return f'{0:.{n}f}'
    return f'{x:.{n}f}'


def _table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |',
                      '| '+' | '.join([':--']+['--:']*(len(headers)-1))+' |']+
                     ['| '+' | '.join(map(str,r))+' |' for r in rows])


def _img(filename, caption):
    return f'![{caption}](figury/{filename})\n\n*{caption}*'


def build(config,keys,ent,bench,damage):
    demo=textbook_rsa_example()
    lines=[]
    def add(txt=''):
        lines.append(txt)
    add('# Cyberbezpieczeństwo — Laboratorium nr 4')
    add('**Asymetryczne algorytmy szyfrowania — RSA bez OAEP (wariant dydaktyczny)**')
    add(f'*Data wygenerowania: {date.today().isoformat()}*')
    add('## Metodyka')
    add('W doświadczeniach użyto **podręcznikowego RSA bez losowego dopełnienia**, dla modułów 512, 1024 i 2048 bitów. '
        'Porównano trzy typy tekstów jawnych, entropię Shannona, autokorelację, czas szyfrowania/deszyfrowania oraz reakcje na modyfikacje szyfrogramów. '
        'Szyfrem symetrycznym użytym do porównania czasów jest AES-256-GCM.')
    add('**Ważne ograniczenie:** RSA bez OAEP i bez innego bezpiecznego kodowania **nie zapewnia bezpiecznego szyfrowania**. '
        'To wyłącznie ilustracja matematycznych własności RSA, a nie rozwiązanie do ochrony prawdziwych plików.')
    add('### Dane i sposób dzielenia na bloki')
    add(_table(['Rodzaj TJ','Fragment'],[[name, f'`{row["plaintext_example"]}…`'] for name,row in ent.items()]))
    add(f'Każdy tekst użyty przy statystykach ma **{config.text_length} bajtów**. Ziarno generatora tekstów wynosi `{config.seed}`. '
        'Klucze RSA są generowane losowo przez system, więc wartości szyfrogramów i entropie mogą się zmieniać między uruchomieniami. '
        'Przy **tym samym kluczu i tym samym bloku TJ** szyfrogram jest jednak zawsze identyczny.')
    add('Szyfrowanie pojedynczego bloku ma postać `c = m^e mod n`, a deszyfrowanie `m = c^d mod n`. '
        'Aby jednoznacznie odzyskać długość danych (również początkowe bajty `00`), przed każdym fragmentem dodano **jeden bajt znacznika `01`**. '
        'Nie jest to bezpieczne dopełnienie: nie zapewnia losowości ani integralności. '
        'Fragment TJ może mieć maksymalnie **62, 126 lub 254 B**, a każdy blok TT ma odpowiednio **64, 128 lub 256 B**. '
        'Szyfrowanie jest deterministyczne i nie ukrywa powtórzeń pełnych bloków.')
    add('Klucze RSA-512 i RSA-1024 są zbyt krótkie do współczesnej ochrony. '
        'Klucze 1024/2048 generuje biblioteka `cryptography`, a 512-bitowe parametry generuje demonstracyjny kod. '
        '**Same operacje surowego RSA** są wykonywane w Pythonie za pomocą potęgowania modularnego i CRT, '
        'zatem porównanie czasów RSA i AES obejmuje także różnicę implementacji (Python kontra natywny backend AES).')
    add('**Miary:** `H = −Σ p(x) log₂ p(x)` [bit/bajt]; autokorelacja to korelacja Pearsona bajtów '
        f'oddalonych o 1–{config.max_lag} pozycji. Dla jednorodnego TJ współczynnik Pearsona jest niezdefiniowany. '
        'Liczba unikalnych bloków pokazuje liczbę różnych pełnych fragmentów TT.')
    cmd=(f'lab4 --seed {config.seed} --text-length {config.text_length} --max-lag {config.max_lag} '
         f'--benchmark-sample-kib {config.benchmark_sample_kib} --benchmark-repeats {config.benchmark_repeats}')
    if config.full_benchmark:
        cmd+=' --full-benchmark'
    cmd+=' --output raport'
    add('### Odtwarzalność')
    add('```bash\n'+cmd+'\n```')
    add('Generator tworzy `raport.md`, `wyniki.json`, folder `figury/` oraz samodzielny '
        '`sprawozdanie.html` z osadzonymi obrazami. Ten ostatni plik można przesłać bez folderu PNG.')
    add('## 1. Algorytm RSA')
    add('### 1.1. Demonstracja działania')
    add(f'Wybrano `p={demo["p"]}`, `q={demo["q"]}`, `n={demo["n"]}`, `φ(n)={demo["phi"]}`, '
        f'`e={demo["e"]}`, `d={demo["d"]}`. Wiadomość `M={demo["m"]}` przechodzi '
        f'w szyfrogram `C={demo["c"]}`, a odszyfrowanie zwraca `M={demo["recovered"]}`.')
    add('### 1.2. Wygenerowane klucze')
    add(_table(['Klucz','Moduł [B]','Maks. TJ/blok [B]','Wykładnik e','Fragment n (hex)'],[
        [f'RSA-{bits}',key.block_bytes,key.max_plaintext,key.public_exponent,f'`{format(key.modulus,"x")[:16]}…`']
        for bits,key in keys.items()]))
    add('W raporcie podano wyłącznie parametry publiczne. Klucz prywatny nie jest publikowany.')
    add('### 1.3. Entropia i autokorelacja TJ oraz TT')
    add('<table>\n<thead><tr><th>Rodzaj TJ</th><th>RSA</th><th>H(TJ)</th><th>H(TT)</th><th>TJ [B]</th><th>TT [B]</th><th>Unikalne bloki TT</th></tr></thead>\n<tbody>')
    for name,row in ent.items():
        for i,bits in enumerate((512,1024,2048)):
            result=row['keys'][str(bits)]
            add('<tr>'+(f'<td rowspan="3"><strong>{name}</strong></td>' if i==0 else '')+
                f'<td>RSA-{bits}</td><td align="right">{_f(row["plaintext_entropy"])}</td>'+
                f'<td align="right">{_f(result["ciphertext_entropy"])}</td>'+
                f'<td align="right">{row["plaintext_length"]}</td>'+
                f'<td align="right">{result["ciphertext_length"]}</td>'+
                f'<td align="right">{result["unique_blocks"]}/{result["total_blocks"]}</td></tr>')
    add('</tbody></table>')
    add('Pierwsze **32 bajty TT** (dla jednorodnego TJ):')
    add(_table(['Klucz','Hex'],[[f'RSA-{bits}',f'`{ent["jednorodny"]["keys"][str(bits)]["ciphertext_example"]}`']
                             for bits in (512,1024,2048)]))
    repeat=ent['jednorodny']['keys']['2048']['deterministic_repeat']
    add('**Sprawdzenie determinizmu:** ten sam fragment TJ zaszyfrowany dwukrotnie tym samym kluczem daje '
        '**identyczny szyfrogram**. Przykład RSA-2048:')
    add(f'- TJ: `{repeat["plaintext_hex"]}`')
    add(f'- TT próba 1: `{repeat["first_32_hex"]}`')
    add(f'- TT próba 2: `{repeat["second_32_hex"]}`')
    for i,(name,row) in enumerate(ent.items(),start=1):
        slug=name.translate(str.maketrans('ąćęłńóśźż','acelnoszz')).replace(' ','_')
        add(f'#### Tekst {name}')
        add(_img(f'histogramy_{i}_{slug}.png',f'Rys. {2*i-1}. Histogramy TJ i TT dla RSA — {name}'))
        add(_img(f'autokorelacja_{i}_{slug}.png',f'Rys. {2*i}. Autokorelacja TJ i TT — {name}'))
        if name=='jednorodny':
            add('**Obserwacja:** identyczne bloki TJ mają identyczne kryptogramy. '
                'Dlatego w TT widoczne są powtarzające się bloki, a empiryczna entropia bajtowa może być mniejsza, '
                'szczególnie przy krótkim module. Wysoka entropia pojedynczego powtarzanego bloku nie oznacza bezpieczeństwa.')
        elif name=='średnio zróżnicowany':
            add('**Obserwacja:** okresowość w TJ może przenosić się na powtarzalność całych bloków TT, '
                'jeśli granice bloków pokrywają się z okresem danych. Autokorelacja bajtowa i liczba unikalnych bloków '
                'pozwalają oceniać różne aspekty takiej struktury.')
        else:
            add('**Obserwacja:** zróżnicowany TJ zawiera mniej powtarzających się fragmentów; '
                'szyfrogram zwykle ma więcej unikalnych bloków. Sama entropia nie jest miarą odporności RSA na ataki.')
    add('### Odpowiedzi 1.7–1.9')
    sample=ent['jednorodny']
    add('**1.7. Czy długość klucza wpływa na entropię TT?** '
        'Dla jednorodnego TJ entropie RSA-512/1024/2048 wyniosły odpowiednio '+
        ', '.join(f'{sample["keys"][str(b)]["ciphertext_entropy"]:.3f}' for b in (512,1024,2048))+
        ' bit/B. Przy surowym RSA wynik zależy między innymi od liczby powtórzonych bloków, długości bloku '
        'i skończonej próbki. Nie oznacza to, że sama entropia pozwala ocenić bezpieczeństwo klucza.')
    max_abs=[]
    for name,item in ent.items():
        row=[name]
        for b in (512,1024,2048):
            vals=[abs(v) for v in item['keys'][str(b)]['ciphertext_acf'] if v is not None]
            row.append(f'{max(vals):.3f}' if vals else '—')
        max_abs.append(row)
    add('**1.8. Czy długość klucza wpływa na autokorelację TT?** '
        'Sprawdzono maksymalną wartość bezwzględną współczynnika korelacji na wybranym zakresie opóźnień:')
    add(_table(['TJ','RSA-512 max |r|','RSA-1024 max |r|','RSA-2048 max |r|'],max_abs))
    add('Przy surowym RSA warto oglądać szczególnie opóźnienia odpowiadające wielokrotnościom '
        '**64, 128 i 256 bajtów**, gdyż mogą pojawić się cykliczne powtórzenia bloków szyfrogramu. '
        'Współczynnik Pearsona nie jest równoważny z testem identyczności całych bloków.')
    values=[]
    for name,row in ent.items():
        values.append(f'{_f(row["plaintext_entropy"])} → {_f(row["keys"]["2048"]["ciphertext_entropy"])}')
    add('**1.9. Czy H(TT) zależy od H(TJ)?** Dla RSA-2048 porównanie H(TJ) → H(TT) daje: '+
        ', '.join(values)+' bit/B. Przy tekście jednorodnym powtarzanie identycznych bloków może '
        'obniżyć H(TT), ale **to zależność pośrednia**; wynik zależy od podziału TJ na bloki i danych '
        'w obrębie pojedynczego bloku. Samo RSA bez OAEP jest deterministyczne.')
    add('### 1.4 i 1.5. Czas szyfrowania RSA i AES-256-GCM')
    if bench['mode']=='full':
        add(f'**Rzeczywiste pomiary:** 1, 2 i 5 MiB, mediana z {bench["repeats"]} przebiegów.')
    else:
        add(f'**UWAGA: SZACUNKI, NIE POMIARY 1/2/5 MiB.** Zmierzono jedynie próbkę '
            f'{bench["sample_kib"]} KiB, a wyniki przeskalowano liniowo. '
            'Do oddania pomiarów dużych plików należy wykonać `lab4 --full-benchmark --output raport`.')
    add('**Uczciwe porównanie implementacji:** surowe RSA jest liczone w Pythonie (CRT), natomiast AES-GCM '
        'wykorzystuje zoptymalizowaną bibliotekę kryptograficzną. Uzyskane różnice odzwierciedlają również implementacje, '
        'nie są wyłącznie porównaniem abstrakcyjnych algorytmów.')
    add(_table(['Plik [MiB]','Algorytm','Szyfr. [s]','Deszyfr. [s]','Wynik'],[
        [r['size_mib'],r['algorithm'],_f(r['encrypt_s'],4),_f(r['decrypt_s'],4),
         'pomiar' if bench['mode']=='full' else 'szacunek'] for r in bench['table']]))
    add(_img('porownanie_czasow.png','Rys. 7. Czasy RSA i AES dla 1, 2 i 5 MiB (oś pionowa logarytmiczna)'))
    if bench['mode']=='full':
        by_alg={r['algorithm']:r for r in bench['table'] if r['size_mib']==5}
        if 'RSA-2048' in by_alg and 'AES-256-GCM' in by_alg and by_alg['AES-256-GCM']['decrypt_s']>0:
            ratio=by_alg['RSA-2048']['decrypt_s']/by_alg['AES-256-GCM']['decrypt_s']
            add(f'Dla 5 MiB deszyfrowanie RSA-2048 było w tym środowisku około **{ratio:.0f} razy** '
                'wolniejsze niż AES-GCM (łącznie z różnicą w sposobie implementacji).')
    add('**Wnioski 1.10 i 1.11:** czas rośnie wraz z liczbą bloków RSA. '
        'Do szyfrowania dużych plików nadają się szyfry symetryczne, np. AES, '
        'a kryptografia asymetryczna powinna służyć głównie do zabezpieczania kluczy sesyjnych.')
    add('### 1.6. Uszkadzanie szyfrogramu')
    add(f'Wykorzystano **po {next(iter(damage.values()))["blocks"]} bloków** na klucz, '
        'dzięki czemu granice bloków są łatwe do pokazania. Długości TJ wynoszą dla '
        'RSA-512/1024/2048 odpowiednio '+
        ', '.join(str(damage[str(b)]['plaintext_length']) for b in (512,1024,2048))+' B. '
        'W trzecim bloku zmieniono 1 bajt, usunięto 1 B, usunięto 32 B albo cały blok '
        'szyfrogramu (odpowiednio **64 / 128 / 256 B TT**).')
    add('**Uwaga do statusów:** „zgodny” lub „zniekształcony” określono poprzez **porównanie z oryginalnym TJ** '
        'w programie badawczym. Samo surowe RSA nie wykrywa podmiany jednego bajtu '
        'i nie weryfikuje integralności szyfrogramu. „Niepełny” oznacza za krótki końcowy blok TT.')
    add('<table>\n<thead><tr><th>Klucz</th><th>Modyfikacja TT</th><th>Zgodne bloki</th><th>Zniekształcone / niepełne</th><th>Wynik całości</th></tr></thead><tbody>')
    for bits,entry in damage.items():
        for ix,case in enumerate(entry['cases']):
            add('<tr>'+(f'<td rowspan="4"><strong>RSA-{bits}</strong></td>' if ix==0 else '')+
                f'<td>{case["modification"]}</td><td align="right">{case["valid_chunks"]}</td>'+
                f'<td align="right">{case["invalid_chunks"]}</td><td>{case["result"]}</td></tr>')
    add('</tbody></table>')
    add(_img('uszkodzenia_rsa.png','Rys. 8. Zgodne i uszkodzone bloki tekstu (ocena przez porównanie z oryginałem)'))
    add('**Przykład luki po usunięciu pełnego bloku:**')
    for bits in (512,1024,2048):
        p=damage[str(bits)]['removed_block_preview']
        add(f'- RSA-{bits}: `{p["left"]}[UTRACONO {p["lost_bytes"]} B]{p["right"]}`')
    add('Jeden usunięty blok TT odpowiada w tych próbkach utracie **62 / 126 / 254 B TJ**. '
        'Ponieważ każdy test ma dziewięć bloków, utrata wynosi 1/9 TJ (około 11,1%).')
    add('**Wnioski 1.12 i 1.13:** zmiana bajtu wewnątrz jednego bloku najczęściej zniekształca '
        'odtworzony fragment bez zgłoszenia błędu kryptograficznego. Usunięcie niepełnej liczby bloków '
        'przesuwa granice dalszych fragmentów. Usunięcie całego bloku zachowuje możliwość odzyskania '
        'pozostałych fragmentów w tym formacie, ale utracone dane nie wracają.')
    add('### 1.14 i 1.15. Zalety, wady i zastosowania')
    add('RSA korzysta z klucza publicznego i prywatnego, co upraszcza zabezpieczanie niewielkich sekretów. '
        'Jest znacznie wolniejszy i ma większy narzut danych od AES. '
        '**Do prawdziwych zastosowań NIE używa się surowego RSA bez OAEP.** '
        'RSA-OAEP jest przykładem bezpieczniejszego kodowania do szyfrowania krótkich sekretów, '
        'a RSA-PSS służy do podpisów cyfrowych. W nowoczesnym TLS uzgadnianie klucza odbywa się zwykle poprzez (EC)DHE.')
    add('AES-GCM szyfruje duże pliki oraz transmisje i zapewnia uwierzytelnienie, '
        'ale strony muszą wcześniej uzgodnić klucz i stosować unikalne nonce. '
        'W praktyce stosuje się **szyfrowanie hybrydowe**: klucz publiczny do zabezpieczenia klucza sesyjnego, '
        'szyfr symetryczny do ochrony zawartości. Szyfry symetryczne stosuje się także do dysków i kopii zapasowych.')
    add('Skalowalność: przy `n` stronach zwykle wystarcza po jednej parze kluczy publiczny/prywatny na stronę, '
        'natomiast osobne klucze wspólne dla każdej pary wymagają `n(n−1)/2` kluczy. To uproszczony model.')
    add('### Źródła')
    add('- Instrukcja LAB4: *Asymetryczne algorytmy szyfrowania* (01.10.2024).')
    add('- Własne wyniki z programu `lab4`; szczegóły w `wyniki.json`.')
    return '\n\n'.join(lines).strip()+'\n'
