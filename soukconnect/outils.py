"""Fonctions utilitaires partagées par tout le projet."""

import re
import unicodedata
from decimal import ROUND_HALF_UP, Decimal

CENTIME = Decimal("0.01")


def arrondir(montant: Decimal) -> Decimal:
    """Arrondit un montant au centime, demi supérieur."""
    return montant.quantize(CENTIME, rounding=ROUND_HALF_UP)


def formater_prix(montant: Decimal) -> str:
    """Formate un montant en dirhams, avec deux décimales et une virgule.

    >>> formater_prix(Decimal("149.9"))
    '149,90 DH'
    """
    entier, _, decimales = f"{arrondir(montant):,.2f}".partition(".")
    return entier.replace(",", " ") + "," + decimales + " DH"


def sans_accents(texte: str) -> str:
    """Retire les accents : « Théière » devient « Theiere »."""
    decompose = unicodedata.normalize("NFD", texte)
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def mots_normalises(texte: str) -> list[str]:
    """Mots en minuscules sans accents, pour la recherche (US-33)."""
    return re.findall(r"[a-z0-9]+", sans_accents(texte).lower())
