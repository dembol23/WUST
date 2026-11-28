#!/usr/bin/env python3
"""Jedna komenda: ponowne pomiary hashy, wykresy i pełny raport z częścią DH.

python3 uruchom_calosc.py         # pełny Markdown
python3 uruchom_calosc.py --pdf   # również HTML i PDF (wymaga pandoc/weasyprint)
"""
import argparse, subprocess, sys
from pathlib import Path
BASE=Path(__file__).resolve().parent
if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pdf',action='store_true')
    args=ap.parse_args()
    subprocess.run([sys.executable,str(BASE/'lab6_hash.py'),'--output',str(BASE/'wyniki')],check=True)
    cmd=[sys.executable,str(BASE/'generuj_sprawozdanie.py')]
    if args.pdf: cmd.append('--pdf')
    subprocess.run(cmd,check=True)
