"""Konfiguracja: bez ukrytych stałych w eksperymentach."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    seed: int = 42
    text_length: int = 1200
    max_lag: int = 300
    rsa_sizes: tuple[int, ...] = (512, 1024, 2048)
    benchmark_sizes_mib: tuple[int, ...] = (1, 2, 5)
    benchmark_sample_kib: int = 32
    full_benchmark: bool = False
    benchmark_repeats: int = 2
    damage_blocks: int = 9
