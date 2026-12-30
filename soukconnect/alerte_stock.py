"""US-32 : alerte de stock bas après une commande payée (Observer)."""

from dataclasses import dataclass

from soukconnect.commande import Commande
from soukconnect.produit import ProduitEnStock


@dataclass(frozen=True)
class Alerte:
    cooperative: str
    sku: str
    stock_restant: int


class AlerteStock:
    """Abonnée à l'événement « commande_payee »."""

    def __init__(self, seuil: int = 5) -> None:
        self.seuil = seuil
        self.alertes: list[Alerte] = []

    def sur_commande_payee(self, commande: Commande) -> None:
        for ligne in commande.lignes:
            produit = ligne.produit
            if isinstance(produit, ProduitEnStock) and produit.stock < self.seuil:
                nom = produit.cooperative.nom if produit.cooperative else ""
                self.alertes.append(Alerte(nom, produit.sku, produit.stock))
