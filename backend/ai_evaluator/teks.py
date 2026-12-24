"""Pengolahan teks sederhana."""
import re


def himpunan_kata(teks: str) -> set[str]:
    """set membuang kata berulang sehingga mudah dibandingkan."""
    return set(re.findall(r"\w+", teks.lower()))


def kemiripan(a: str, b: str) -> float:
    """Indeks Jaccard, 0.0 sampai 1.0."""
    x, y = himpunan_kata(a), himpunan_kata(b)
    return len(x & y) / len(x | y) if x | y else 0.0
