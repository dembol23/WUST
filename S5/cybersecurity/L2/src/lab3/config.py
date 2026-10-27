"""Konfiguracja wszystkich eksperymentów."""
from dataclasses import dataclass


@dataclass(frozen=True)
class LabConfig:
    seed: int = 42
    text_length: int = 1200
    periodic_length: int = 1600
    key_trials: int = 12
    reference_trials: int = 24

    def validate(self) -> None:
        if self.text_length < 1000:
            raise ValueError("text_length musi wynosić co najmniej 1000")
        if self.periodic_length < 1000:
            raise ValueError("periodic_length musi wynosić co najmniej 1000")
        if self.key_trials < 2 or self.reference_trials < 2:
            raise ValueError("Liczba prób musi wynosić co najmniej 2")
