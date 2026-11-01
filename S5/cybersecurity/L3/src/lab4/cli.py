"""Wszystkie eksperymenty LAB4: RSA BEZ OAEP."""
from __future__ import annotations
import argparse
from dataclasses import asdict
import json
from pathlib import Path
from lab4.config import Config
from lab4.core.rsa import generate_key, textbook_rsa_example
from lab4.experiments import entropy_lab,benchmark_lab,damage_lab
from lab4.report import markdown as report_md,html as report_html,plots


def parse_args(argv=None):
    parser=argparse.ArgumentParser(description='LAB4: dydaktyczne RSA bez OAEP')
    parser.add_argument('--output',type=Path,default=Path('raport'))
    parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--text-length',type=int,default=1200)
    parser.add_argument('--max-lag',type=int,default=300,
                        help='Autokorelacja 1..N, domyślnie 300 aby objąć moduły 64/128/256 B')
    parser.add_argument('--benchmark-sample-kib',type=int,default=32)
    parser.add_argument('--benchmark-repeats',type=int,default=2)
    parser.add_argument('--full-benchmark',action='store_true',help='Pomiary rzeczywistych plików 1/2/5 MiB')
    return parser.parse_args(argv)


def generate(output:Path,cfg:Config)->dict:
    output.mkdir(parents=True,exist_ok=True)
    (output/'figury').mkdir(exist_ok=True)
    # Zapobiegamy mieszaniu obrazów z poprzednim raportem OAEP.
    for old in (output/'figury').glob('*.png'):
        old.unlink()
    for old_name in ('wyniki_oaep.json','wyniki_uszkodzenia.json'):
        old=output/old_name
        if old.exists():old.unlink()
    keys={bits:generate_key(bits) for bits in cfg.rsa_sizes}
    ent=entropy_lab.run(keys,cfg.text_length,cfg.seed,cfg.max_lag)
    bench=benchmark_lab.run(keys,cfg.benchmark_sizes_mib,cfg.benchmark_sample_kib,
                            cfg.full_benchmark,cfg.benchmark_repeats)
    damage=damage_lab.run(keys,cfg.damage_blocks)
    plots.render_all(ent,bench,damage,output/'figury')
    report=report_md.build(cfg,keys,ent,bench,damage)
    (output/'raport.md').write_text(report,encoding='utf-8')
    (output/'sprawozdanie.html').write_text(report_html.standalone(report,output),encoding='utf-8')
    public={str(bits):{'bits':bits,'modulus_bytes':key.block_bytes,
            'max_plaintext':key.max_plaintext,'public_exponent':key.public_exponent,
            'public_modulus_hex':format(key.modulus,'x'), 'insecure_demo_only':True}
            for bits,key in keys.items()}
    results={'config':asdict(cfg),'rsa_demonstration':textbook_rsa_example(),
             'keys_public':public,'entropy_and_autocorrelation':ent,
             'benchmarks':bench,'damage':damage,'rsa_padding':'BRAK OAEP (podręcznikowe RSA)'}
    (output/'wyniki.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    return results


def main(argv=None):
    opt=parse_args(argv)
    cfg=Config(seed=opt.seed,text_length=opt.text_length,max_lag=opt.max_lag,
               benchmark_sample_kib=opt.benchmark_sample_kib,
               benchmark_repeats=opt.benchmark_repeats,full_benchmark=opt.full_benchmark)
    print('LAB4: podręcznikowe RSA bez OAEP (tylko dydaktycznie)…',flush=True)
    generate(opt.output,cfg)
    print('Zapisano do:',opt.output.resolve())
    print('raport.md | sprawozdanie.html | wyniki.json | figury/*.png')
    if not cfg.full_benchmark:
        print('UWAGA: czasy 1/2/5 MiB to SZACUNKI. Pełny pomiar: lab4 --full-benchmark --output raport')


if __name__=='__main__':
    main()
