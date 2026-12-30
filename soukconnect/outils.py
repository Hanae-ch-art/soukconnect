"""Fonctions utilitaires partagées par tout le projet."""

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
    return f"{arrondir(montant):.2f}".replace(".", ",") + " DH"
