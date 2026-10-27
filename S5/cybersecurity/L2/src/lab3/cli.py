"""Uruchomienie: python -m lab3 lub zainstalowana komenda `lab3`."""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from importlib.resources import files
from pathlib import Path

from lab3.config import LabConfig
from lab3.experiments.entropy_lab import run_entropy_lab
from lab3.experiments.errors_lab import run_errors_lab
from lab3.experiments.identify_lab import run_identification
from lab3.experiments.modes_lab import run_modes_lab
from lab3.experiments.parallel_lab import run_parallel_lab
from lab3.report.markdown import create_report


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Laboratorium 3: badania szyfrów + raport Markdown")
    parser.add_argument("--output", type=Path, default=Path("raport"), help="Katalog wynikowy")
    parser.add_argument("--seed", type=int, default=42, help="Ziarno deterministyczne (wyłącznie laboratoryjne)")
    parser.add_argument("--text-length", type=int, default=1200)
    parser.add_argument("--periodic-length", type=int, default=1600)
    parser.add_argument("--key-trials", type=int, default=12)
    parser.add_argument("--reference-trials", type=int, default=24)
    parser.add_argument("--samples", type=Path, default=None,
                        help="Opcjonalny plik z kryptogramami a, b i c")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    config = LabConfig(seed=args.seed, text_length=args.text_length,
                       periodic_length=args.periodic_length,
                       key_trials=args.key_trials, reference_trials=args.reference_trials)
    config.validate()
    sample_path = args.samples or Path(str(files("lab3").joinpath("assets", "kryptogramy.txt")))
    print("[1/5] Entropia i klucze...")
    ent = run_entropy_lab(config)
    print("[2/5] Tryby pracy...")
    mod = run_modes_lab(config)
    print("[3/5] Błędy szyfrogramu...")
    err = run_errors_lab(config)
    print("[4/5] Analiza kryptogramów i równoległości...")
    ids = run_identification(sample_path)
    par = run_parallel_lab(config)
    print("[5/5] Generowanie tabel i wykresów...")
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    report = create_report(output, config, ent, mod, err, ids, par)
    # Dane numeryczne i metadane; duże bufory bajtowe pozostają wyłącznie w RAM.
    metadata = {
        "config": asdict(config),
        "entropy": {k: v for k, v in ent.items() if k not in ("histogram_groups", "inputs", "key_profile_histograms")},
        "modes": {k: v for k, v in mod.items() if k not in ("histogram_groups", "block_visual_data")},
        "errors": err,
        "identify": ids,
        "parallel": par,
    }
    (output / "wyniki.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Raport: {report.resolve()}")
    print(f"Wyniki: {(output / 'wyniki.json').resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
