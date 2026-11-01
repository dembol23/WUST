"""Trzy próbki o odmiennym rozkładzie bajtów."""
import random

WORDS = (
    "ipsum dolor sit amet consectetur adipiscing elit sed eiusmod tempor incididunt "
    "labore dolore magna aliqua enim veniam exercitation ullamco laboris nisi aliquip "
    "consequat duis aute irure reprehenderit voluptate velit cillum fugiat pariatur "
    "excepteur sint occaecat cupidatat proident sunt culpa officia deserunt"
).split()


def plaintexts(length: int, seed: int) -> dict[str, bytes]:
    if length <= 0:
        raise ValueError("Długość musi być dodatnia")
    rng = random.Random(seed)
    varied = bytearray()
    while len(varied) < length:
        varied.extend((rng.choice(WORDS) + rng.choice([" ", " ", " ", ", ", ". "])).encode("ascii"))
    phrase = b"abcd test"  # t występuje tu dwa razy w każdym powtórzeniu
    return {
        "jednorodny": b"A" * length,
        "średnio zróżnicowany": (phrase * ((length // len(phrase)) + 1))[:length],
        "zróżnicowany": bytes(varied[:length]),
    }


def file_data(size: int) -> bytes:
    """Niesekretne dane do porównania czasów (ten sam TJ dla RSA i AES)."""
    phrase = (b"Lorem ipsum dolor sit amet, consectetur adipiscing elit. "
              b"Kryptografia asymetryczna i symetryczna - test. ")
    return (phrase * (size // len(phrase) + 1))[:size]
