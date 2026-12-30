"""Fabrique de moyens de paiement (Factory), extensible sans toucher l'API."""

from collections.abc import Callable
from typing import Any

from soukconnect.paiement import (
    MoyenPaiement,
    PaiementCarte,
    PaiementLivraison,
    PaiementMobile,
    PaiementVirement,
    PasserelleBancaire,
)

Fabricant = Callable[[dict[str, Any]], MoyenPaiement]


class MoyenPaiementFactory:
    def __init__(self, passerelle: PasserelleBancaire) -> None:
        self._fabricants: dict[str, Fabricant] = {
            "carte": lambda d: PaiementCarte(d.get("numero_carte") or "", passerelle),
            "virement": lambda d: PaiementVirement(),
            "livraison": lambda d: PaiementLivraison(),
            "mobile": lambda d: PaiementMobile(d.get("telephone") or ""),
        }

    def enregistrer(self, code: str, fabricant: Fabricant) -> None:
        self._fabricants[code] = fabricant

    def creer(self, code: str, details: dict[str, Any] | None = None) -> MoyenPaiement:
        try:
            fabricant = self._fabricants[code]
        except KeyError:
            raise ValueError(f"Moyen de paiement inconnu : {code}") from None
        return fabricant(details or {})

    def codes(self) -> list[str]:
        return sorted(self._fabricants)
