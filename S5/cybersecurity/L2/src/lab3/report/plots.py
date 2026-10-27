"""Histogramy bajtów dla zestawień TJ/TT w sprawozdaniu Markdown."""
from __future__ import annotations

from math import ceil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from lab3.core.stats import entropy, frequencies


def byte_histograms(chunks: dict[str, bytes], target: Path, *, heading: str) -> None:
    """Jedna plansza porównawcza: wspólna oś X, niezależna skala liczności.

    Dla pięciu serii powstaje siatka 3×2; podpis każdej próby zawiera
    estymowaną entropię H i liczbę bajtów. Wszystkie 256 kategorii pozostają
    widoczne (nie ograniczamy się do bajtów, które wystąpiły w danych).
    """
    if not chunks:
        raise ValueError("Nie można narysować pustego zestawu histogramów")
    columns = 2 if len(chunks) > 1 else 1
    rows = ceil(len(chunks) / columns)
    fig, axes = plt.subplots(rows, columns, figsize=(12, 2.65 * rows + 0.8), squeeze=False)
    flat = axes.ravel()
    for ax, (label, data) in zip(flat, chunks.items()):
        ax.bar(range(256), frequencies(data), width=1.0)
        ax.set_title(f"{label} · H={entropy(data):.3f} bit/B · n={len(data)} B", fontsize=10)
        ax.set_xlim(-1, 256)
        ax.set_xticks([0, 64, 128, 192, 255])
        ax.set_xlabel("Wartość bajtu (0–255)")
        ax.set_ylabel("Liczność")
        ax.grid(axis="y", alpha=0.2)
    for ax in flat[len(chunks):]:
        ax.set_visible(False)
    fig.suptitle(heading, fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=140)
    plt.close(fig)


def block_repetition_map(groups: dict[str, list[str]], target: Path) -> None:
    """Mapa wartości pełnych bloków: jednakowe kolory = identyczne bloki TT.

    Kolory porównuje się w obrębie wiersza; nie służą do identyfikacji
    algorytmu ani bezpieczeństwa kryptograficznego.
    """
    from matplotlib.patches import Rectangle

    names = [mode for mode in ("ECB", "CBC", "OFB", "CFB") if mode in groups]
    if not names:
        raise ValueError("Brak bloków do wizualizacji")
    n = max(map(len, groups.values()))
    fig, ax = plt.subplots(figsize=(13.2, 3.8))
    color_map = plt.get_cmap("tab20")
    for row, mode in enumerate(names):
        blocks = groups[mode]
        identifiers = {block: index for index, block in enumerate(dict.fromkeys(blocks))}
        for col, block in enumerate(blocks):
            key = identifiers[block]
            face = color_map(key % 20)
            ax.add_patch(Rectangle((col, row), 0.94, 0.82, facecolor=face,
                                   edgecolor="#f8f8f8", linewidth=1.4))
            ax.text(col + 0.47, row + 0.41, f"B{key + 1}", va="center", ha="center",
                    fontsize=8, color="#101010")
        ax.text(n + 0.1, row + 0.42, f"{len(identifiers)}/{len(blocks)} różnych",
                va="center", ha="left", fontsize=9)
    ax.set_xlim(-0.04, n + 2.65)
    ax.set_ylim(len(names) + 0.03, -0.11)
    ax.set_xticks([i + .47 for i in range(n)], [str(i + 1) for i in range(n)])
    ax.set_yticks([i + .41 for i in range(len(names))], names, fontsize=10)
    ax.set_xlabel("Pozycja bloku w szyfrogramie (blok AES = 16 bajtów)")
    ax.set_title("2.4: powtarzalność pełnych bloków dla TJ abcdabcd…", pad=12)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis="both", length=0)
    fig.subplots_adjust(bottom=0.23)
    fig.text(0.14, 0.025,
             "B1, B2… oznaczają unikalne wartości bloków w obrębie wiersza (nie indeks pozycji).",
             fontsize=8.5)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, bbox_inches="tight")
    plt.close(fig)


def error_byte_map(masks: dict[str, list[int]], target: Path, *, block_bytes: int = 16) -> None:
    """Czerwone punkty oznaczają różnice bajt po bajcie względem oryginalnego TJ.

    Zamiast sugerować, że cały blok OFB uległ zepsuciu, zaznaczamy faktycznie
    zmienione bajty. Linie pionowe oznaczają granice bloków AES.
    """
    import numpy as np
    from matplotlib.colors import ListedColormap

    names = [mode for mode in ("ECB", "CBC", "OFB", "CFB") if mode in masks]
    if not names:
        raise ValueError("Brak masek uszkodzeń")
    length = len(masks[names[0]])
    if any(len(masks[name]) != length for name in names):
        raise ValueError("Maski muszą mieć jednakową długość")
    vals = np.array([masks[name] for name in names], dtype=int)
    fig, ax = plt.subplots(figsize=(14.5, 3.8))
    cmap = ListedColormap(["#D6E9DB", "#DC7575"])
    ax.imshow(vals, interpolation="nearest", aspect="auto", cmap=cmap, vmin=0, vmax=1,
              extent=[0, length, len(names), 0])
    for j in range(0, length + 1, block_bytes):
        ax.axvline(j, color="#4B5563", linewidth=0.8, alpha=0.6)
    ax.set_yticks([x + 0.5 for x in range(len(names))], names)
    ax.set_xticks([j + block_bytes / 2 for j in range(0, length, block_bytes)],
                  [str(j // block_bytes + 1) for j in range(0, length, block_bytes)])
    ax.set_xlabel("Numer bloku tekstu jawnego (16 bajtów/blok)")
    ax.set_title("2.8: dokładna lokalizacja błędnych bajtów TJ po zmianie 1 bitu TT", pad=14)
    fig.subplots_adjust(top=0.84, bottom=0.25)
    fig.text(0.125, 0.025,
             "Zielony = bajt bez zmian    |    Czerwony = bajt różni się od pierwotnego TJ",
             fontsize=9)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160, bbox_inches="tight")
    plt.close(fig)
