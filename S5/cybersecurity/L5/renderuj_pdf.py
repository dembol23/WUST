# -*- coding: utf-8 -*-
"""Tworzy samodzielny HTML i PDF z katalogu wynikow.
Wymaga narzedzia pandoc i biblioteki weasyprint.
Uruchom: python renderuj_pdf.py --output wyniki_demo
"""
import argparse
import shutil
import subprocess
from pathlib import Path
from weasyprint import HTML


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',default='wyniki_demo')
    args=p.parse_args()
    folder=Path(args.output).resolve()
    md=folder/'raport.md'
    css=Path(__file__).with_name('style.css').resolve()
    if not md.exists(): raise SystemExit(f'Brak {md}. Najpierw uruchom: python lab5.py --output {folder}')
    if not shutil.which('pandoc'): raise SystemExit('Brak programu pandoc — przygotowany raport.md nadal mozna edytowac.')
    html=folder/'sprawozdanie.html'
    cmd=['pandoc',str(md),'-f','markdown','-t','html5','-s','--embed-resources',
         '--metadata','title=LAB5 - Analiza wspolczesnych algorytmow',
         '--css',str(css),'-o',str(html)]
    subprocess.run(cmd,check=True,cwd=str(folder))
    out=folder/'raport.pdf'
    HTML(filename=str(html),base_url=str(folder)).write_pdf(str(out))
    print('HTML:',html,'PDF:',out)

if __name__=='__main__':main()
