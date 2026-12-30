"""Outils de mesure : médiane de plusieurs exécutions, en millisecondes."""

import statistics
import timeit
from collections.abc import Callable
from functools import partial

REPETITIONS = 5


def sku_numero(i: int) -> str:
    """Fabrique un SKU valide unique : 0 -> AAA-0000, 10 000 -> AAB-0000."""
    lettres = i // 10000
    return f"AA{chr(ord('A') + lettres)}-{i % 10000:04d}"


def mediane_ms(fonction: Callable[..., object], *arguments: object, nombre: int = 1) -> float:
    """Médiane du temps par appel, en millisecondes."""
    temps = timeit.repeat(partial(fonction, *arguments), number=nombre, repeat=REPETITIONS)
    return statistics.median(temps) / nombre * 1000
