"""US-36 : frais de livraison par ville (Strategy)."""

from decimal import Decimal
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from soukconnect.commande import Commande

SEUIL_LIVRAISON_GRATUITE = Decimal("500")
FRAIS_LIVRAISON = Decimal("35")
FRAIS_VILLES_PROCHES = Decimal("25")
VILLES_PROCHES = {"casablanca", "rabat"}


class PolitiqueLivraison(Protocol):
    def frais(self, commande: "Commande") -> Decimal: ...


class LivraisonStandard:
    """Règle historique : gratuit au-delà de 500 DH, numérique gratuit."""

    def frais(self, commande: "Commande") -> Decimal:
        if commande.poids_kg() == 0:
            return Decimal("0")
        if commande.sous_total() > SEUIL_LIVRAISON_GRATUITE:
            return Decimal("0")
        return FRAIS_LIVRAISON


class LivraisonParVille(LivraisonStandard):
    """25 DH pour Casablanca et Rabat, règle standard sinon."""

    def frais(self, commande: "Commande") -> Decimal:
        frais = super().frais(commande)
        if frais == FRAIS_LIVRAISON and commande.client.ville.strip().lower() in VILLES_PROCHES:
            return FRAIS_VILLES_PROCHES
        return frais
