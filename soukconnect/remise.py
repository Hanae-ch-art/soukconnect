"""Les politiques de remise, pattern Strategy sans héritage.

PolitiqueRemise est un protocole : toute classe avec une méthode
appliquer(montant) convient (typage structurel).
"""

from decimal import Decimal
from typing import Protocol

from soukconnect.outils import arrondir


class PolitiqueRemise(Protocol):
    """Le contrat d'une politique de remise."""

    def appliquer(self, montant: Decimal) -> Decimal: ...


class SansRemise:
    def appliquer(self, montant: Decimal) -> Decimal:
        return montant


class RemiseRamadan:
    TAUX = Decimal("0.15")

    def appliquer(self, montant: Decimal) -> Decimal:
        return arrondir(montant * (1 - self.TAUX))


class RemisePro:
    TAUX = Decimal("0.10")

    def appliquer(self, montant: Decimal) -> Decimal:
        return arrondir(montant * (1 - self.TAUX))
