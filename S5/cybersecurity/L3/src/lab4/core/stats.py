"""Entropia i autokorelacja — bez dodatkowych testów χ²."""
import math
from collections import Counter
import numpy as np


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    n = len(data)
    value = -sum((c / n) * math.log2(c / n) for c in Counter(data).values())
    return 0.0 if abs(value) < 1e-12 else value


def frequencies(data: bytes) -> list[int]:
    return np.bincount(np.frombuffer(data, dtype=np.uint8), minlength=256).tolist()


def autocorrelation(data: bytes, max_lag: int = 48) -> list[float | None]:
    """Korelacja Pearsona x[0:n-k] i x[k:n]; None przy zerowej wariancji."""
    arr = np.frombuffer(data, dtype=np.uint8).astype(np.float64)
    if arr.size < 3:
        return []
    result = []
    for lag in range(1, min(max_lag, len(arr) - 2) + 1):
        a, b = arr[:-lag], arr[lag:]
        sa, sb = a.std(), b.std()
        if sa < 1e-12 or sb < 1e-12:
            result.append(None)
        else:
            result.append(float(np.mean(((a - a.mean()) / sa) * ((b - b.mean()) / sb))))
    return result
