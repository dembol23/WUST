#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LAB5: zadania 1.1–1.10, 2.1–2.2; odpowiedzi teoretyczne 2.6–2.9.
Uruchom: python lab5.py --output wyniki_demo [--index TWOJ_NUMER] [--datetime 2026-11-01T21:35]
"""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import math
import statistics
import time
import zlib
from pathlib import Path
from zoneinfo import ZoneInfo

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from sympy import factorint, nextprime, isprime

# Od cryptography 49 klasa Camellia jest w module decrepit.
try:
    from cryptography.hazmat.decrepit.ciphers.algorithms import Camellia
except ImportError:  # starsze cryptography
    from cryptography.hazmat.primitives.ciphers.algorithms import Camellia

RNG_SEED = b'LAB5-DEMONSTRACJA-NIE-KLUCZ-PRODUKCYJNY'
PT1 = bytes.fromhex('00112233445566778899aabbccddeeff')
PT2 = bytes.fromhex('ffeeddccbbaa99887766554433221100')
SECONDS_YEAR = 365 * 24 * 3600


def aes_or_camellia(key: bytes, block: bytes, algorithm='AES') -> bytes:
    impl = algorithms.AES(key) if algorithm == 'AES' else Camellia(key)
    cipher = Cipher(impl, modes.ECB())
    enc = cipher.encryptor()
    return enc.update(block) + enc.finalize()


def apply_unknown_pattern(base: int, positions: list[int], rank: int, key_bits: int = 128) -> int:
    """Pozycje od najstarszego bitu, rank ma bit 0 przypisany pierwszej pozycji."""
    value = base
    for j, pos in enumerate(positions):
        mask = 1 << (key_bits - 1 - pos)
        if rank & (1 << j):
            value |= mask
        else:
            value &= ~mask
    return value


def masked_recovery(key_bits=128, unknown_bits=12, variant='end', algorithm='AES', rank=None,
                    max_trials=None):
    k = unknown_bits
    if variant == 'start':
        positions = list(range(k))
    elif variant == 'middle':
        begin = (key_bits-k)//2
        positions = list(range(begin,begin+k))
    elif variant == 'spread':
        positions = sorted(set(round(i*(key_bits-1)/(k-1)) for i in range(k))) if k>1 else [key_bits//2]
    elif variant == 'end':
        positions = list(range(key_bits-k,key_bits))
    else:
        raise ValueError('Nieznana pozycja')
    if len(set(positions)) != k: raise ValueError('Powtórzone pozycje bitowe')
    key_bytes = hashlib.shake_256(RNG_SEED + f'{key_bits},{k},{variant},{algorithm}'.encode()).digest(key_bits//8)
    initial = int.from_bytes(key_bytes, 'big')
    mask = sum(1 << (key_bits-1-p) for p in positions)
    base = initial & ~mask
    target_rank = rank if rank is not None else (1 << (k-1)) + (13 if k>=5 else 0)
    if target_rank >= (1 << k): target_rank = (1 << k)//2
    actual_key_int = apply_unknown_pattern(base,positions,target_rank,key_bits)
    actual_key=actual_key_int.to_bytes(key_bits//8,'big')
    c1=aes_or_camellia(actual_key, PT1, algorithm)
    c2=aes_or_camellia(actual_key, PT2, algorithm)
    lim=min(1<<k, max_trials if max_trials is not None else 1<<k)
    checked=0; recovered=None
    tic=time.perf_counter()
    for guess in range(lim):
        guess_key=apply_unknown_pattern(base,positions,guess,key_bits).to_bytes(key_bits//8,'big')
        checked+=1
        if aes_or_camellia(guess_key,PT1,algorithm)==c1 and aes_or_camellia(guess_key,PT2,algorithm)==c2:
            recovered=guess
            break
    elapsed=time.perf_counter()-tic
    return {'algorytm':f'{algorithm}-{key_bits}','nieznane_bity':k,'pozycja':variant,
            'mozliwosci':1<<k,'sprawdzone':checked,'czas_s':elapsed,
            'testy_na_s':checked/max(elapsed,1e-9),'odnaleziono':recovered is not None,
            'zgodny_klucz':recovered==target_rank if recovered is not None else False,
            'pozycja_poprawnego_kandydata':target_rank+1}


def keyspace_table(rate=1_000_000):
    rows=[]
    for bits in [4,8,12,16,20,24,32,56,64,128,192,256]:
        possible=1<<bits
        rows.append({'bity':bits,'mozliwosci':str(possible),
                     'czas_pelny_lata':possible/rate/SECONDS_YEAR,
                     'czas_sredni_lata':possible/(2*rate*SECONDS_YEAR)})
    return rows


def keyspace_demo():
    measured=[]
    for bits in [4,8,12,16]:
        measured.append(masked_recovery(128,bits,'end','AES'))
    compare=[masked_recovery(128,12,'end',a) for a in ['AES','Camellia']]
    positions=[masked_recovery(128,12,p,'AES',rank=2048+177) for p in ['start','middle','end','spread']]
    rate = statistics.median([r['testy_na_s'] for r in measured if r['nieznane_bity']>=12])
    estimate=[]
    for bits in [20,24,28,32]:
        estimate.append({'nieznane_bity':bits,'mozliwosci':1<<bits,
                         'szacowany_czas_pelny_s':(1<<bits)/rate,
                         'uwaga':'ESTYMACJA z pomiaru 12/16 bitow; nie wykonano pelnego przeszukiwania'})
    return {'measured':measured,'compare':compare,'positions':positions,
            'rate_aes_estimate':rate,'estimated':estimate,
            'year_at_1m':1_000_000*SECONDS_YEAR,
            'space':keyspace_table(1_000_000)}


def experiment_ciphertext_size():
    results=[]
    k=10
    pos=list(range(128-k,128))
    base=int.from_bytes(hashlib.sha256(RNG_SEED+b'size').digest()[:16],'big') & ~((1<<k)-1)
    true_rank=600
    actual=apply_unknown_pattern(base,pos,true_rank,128).to_bytes(16,'big')
    for blocks in [1,16,64]:
        plaintext=(PT1*blocks)
        target=Cipher(algorithms.AES(actual),modes.ECB()).encryptor().update(plaintext)
        tic=time.perf_counter()
        count=0; found=False
        for rank in range(1<<k):
            key=apply_unknown_pattern(base,pos,rank,128).to_bytes(16,'big')
            out=Cipher(algorithms.AES(key),modes.ECB()).encryptor().update(plaintext)
            count+=1
            if out==target: found=True;break
        seconds=time.perf_counter()-tic
        results.append({'bloki':blocks,'bajty_TT':16*blocks,'sprawdzone':count,
                        'czas_s':seconds,'poprawny':found,'weryfikacja':'CALY szyfrogram / kandydat'})
    return results


def generate_demo_number(index: str|None, stamp: dt.datetime|None=None):
    now=stamp or dt.datetime.now(ZoneInfo('Europe/Warsaw'))
    demo=index is None
    s_index=index or '123456'
    if not s_index.isdigit():raise ValueError('Numer indeksu musi skladac sie tylko z cyfr')
    # Konkatenacja: indeks | YYYY | MM | DD | HH | mm (z zerami w polach daty)
    glued=f'{s_index}{now:%Y%m%d%H%M}'
    number=int(glued)
    tic=time.perf_counter(); factors=factorint(number); t=time.perf_counter()-tic
    assert math.prod(int(p)**int(exp) for p,exp in factors.items())==number
    return {'testowe_dane':demo,'indeks':s_index,'data':now.strftime('%Y-%m-%d %H:%M'),
            'liczba':str(number),'czynniki':{str(p):int(exp) for p,exp in factors.items()},'czas_s':t}


def prime_interval_experiment():
    # Dwie niezalezne osie eksperymentu: rozmiar liczby (bit) i wartosc poczatku przedzialu.
    sizes=[]
    for bits in [16,24,32,48,64,96,128]:
        elapsed=[]; gaps=[]; valid=True
        for i in range(20):
            lower=(1<<(bits-1)) + 10007 + i*2029
            tic=time.perf_counter(); p=int(nextprime(lower)); took=time.perf_counter()-tic
            elapsed.append(took); gaps.append(p-lower)
            valid=valid and isprime(p)
        sizes.append({'bity':bits,'mediana_czasu_ms':1000*statistics.median(elapsed),
                      'srednia_odleglosc_do_p':statistics.mean(gaps),'proby':20,'sprawdzone_pierwsze':bool(valid)})
    intervals=[]
    width=2000
    for power in [5,7,9,11]:
        start=10**power+123
        tic=time.perf_counter()
        x=int(nextprime(start)); count=0
        while x<start+width:
            count+=1; x=int(nextprime(x))
        dur=time.perf_counter()-tic
        intervals.append({'od':start,'do':start+width,'szerokosc':width,'pierwszych':count,'czas_s':dur})
    return {'bits':sizes,'intervals':intervals}



def byte_entropy(raw: bytes) -> float:
    freq=[0]*256
    for b in raw: freq[b]+=1
    n=len(raw)
    return -sum((x/n)*math.log2(x/n) for x in freq if x) if n else 0.0


def demo_format_and_compression():
    """1.9: ten sam tekst przed i po kompresji. Nie jest to atak na szyfr."""
    plaintext=(b'UMOWA LABORATORYJNA - PRZYKLADOWE DANE; '*400)
    zipped=zlib.compress(plaintext,9)
    # Dane AES-GCM jedynie na potrzeby badania statystyki, bez zapisywania klucza.
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    key=hashlib.sha256(RNG_SEED+b'format').digest()
    aes=AESGCM(key)
    results=[]
    for label,raw,nonce in [('bez kompresji',plaintext,b'LAB5NONCE001'),('po zlib',zipped,b'LAB5NONCE002')]:
        tt=aes.encrypt(nonce,raw,b'LAB5-przyklad')
        results.append({'wariant':label,'dlugosc_TJ':len(raw),'H_TJ':byte_entropy(raw),
                        'dlugosc_TT_z_tag':len(tt),'H_TT':byte_entropy(tt),
                        'szyfrogram':'AES-GCM, osobny nonce, 16-bajtowy tag'})
    return results

def plot_data(results,folder:Path):
    folder.mkdir(exist_ok=True,parents=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':130})
    figs=[]
    measured=results['sym']['measured']
    fig,ax=plt.subplots(figsize=(7.2,4.3))
    ax.plot([x['nieznane_bity'] for x in measured],[x['czas_s'] for x in measured],marker='o')
    ax.set_yscale('log'); ax.set_xlabel('Nieznane bity klucza'); ax.set_ylabel('Czas odnalezienia klucza [s] (log)')
    ax.set_title('1.3 — Pomiar ataku brute force na AES-128')
    ax.grid(alpha=.2); fig.tight_layout();fn=folder/'01_bruteforce_czas.png';fig.savefig(fn);plt.close(fig);figs.append(fn.name)
    fig,ax=plt.subplots(figsize=(7.2,4.3))
    pos=results['sym']['positions']
    ax.bar([{'start':'początek','middle':'środek','end':'koniec','spread':'rozproszone'}[x['pozycja']] for x in pos], [x['czas_s'] for x in pos])
    ax.set_ylabel('Zmierzony czas [s]');ax.set_title('1.4 — Ta sama liczba prób; różne pozycje bitów')
    ax.grid(axis='y',alpha=.2);fig.tight_layout();fn=folder/'02_pozycje_bitow.png';fig.savefig(fn);plt.close(fig);figs.append(fn.name)
    fig,ax=plt.subplots(figsize=(7.2,4.3))
    rows=results['rsa']['primes']['bits']
    ax.plot([x['bity'] for x in rows],[x['mediana_czasu_ms'] for x in rows],marker='o')
    ax.set_xlabel('Długość liczby [bity]');ax.set_ylabel('Mediana czasu znalezienia następnej p [ms]')
    ax.set_title('2.2 — Poszukiwanie liczby pierwszej (20 prób / długość)')
    ax.grid(alpha=.2);fig.tight_layout();fn=folder/'03_liczby_pierwsze.png';fig.savefig(fn);plt.close(fig);figs.append(fn.name)
    return figs


def main():
    parser=argparse.ArgumentParser(description='LAB5 — raport z prawdziwymi pomiarami i oznaczonymi danymi pokazowymi')
    parser.add_argument('--output',default='wyniki_demo',help='Katalog wyników')
    parser.add_argument('--index',help='Twój numer indeksu (wyłącznie cyfry); bez tego użyje DEMO 123456')
    parser.add_argument('--datetime',dest='date',help='Data i czas YYYY-MM-DDTHH:MM; domyślnie lokalny czas Polski')
    args=parser.parse_args()
    folder=Path(args.output); folder.mkdir(exist_ok=True,parents=True)
    date=dt.datetime.fromisoformat(args.date).replace(tzinfo=ZoneInfo('Europe/Warsaw')) if args.date else None
    t0=time.perf_counter()
    results={
        'meta':{'laboratorium':5,'timestamp':dt.datetime.now(ZoneInfo('Europe/Warsaw')).isoformat(timespec='seconds'),
                'proweniencja':'Pomiary lokalne; pominięto zadania 2.3–2.5 wymagające osobnych plików',
                'pomiary_oparte_na_kluczach_demo':True},
        'sym':keyspace_demo(),
        'ciphertext_size':experiment_ciphertext_size(),
        'compression':demo_format_and_compression(),
        'rsa':{
            'concat':generate_demo_number(args.index,date),
            'primes':prime_interval_experiment(),
        }
    }
    results['meta']['czas_programu_s']=time.perf_counter()-t0
    results['meta']['figury']=plot_data(results,folder/'figury')
    (folder/'wyniki.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf8')
    from raport import write_report
    write_report(results,folder)
    print(f'OK: {folder / "wyniki.json"}; figury: {len(results["meta"]["figury"])}; czas {results["meta"]["czas_programu_s"]:.2f}s')
    print('1.3:',[(x['nieznane_bity'],round(x['czas_s'],3),x['zgodny_klucz']) for x in results['sym']['measured']])
    print('2.1:',results['rsa']['concat']['liczba'],results['rsa']['concat']['czynniki'],'DEMO' if results['rsa']['concat']['testowe_dane'] else 'TWOJE DANE')


if __name__=='__main__':
    main()
