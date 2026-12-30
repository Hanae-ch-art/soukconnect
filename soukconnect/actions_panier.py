"""Annuler et rétablir les actions du panier : pattern Command.

Chaque action sait s'exécuter et se défaire ; Historique empile les
actions exécutées (annulation) et annulées (rétablissement).
"""

from typing import Protocol

from soukconnect.panier import Panier
from soukconnect.pile import Pile
from soukconnect.produit import Produit


class Action(Protocol):
    description: str

    def executer(self) -> None: ...

    def annuler(self) -> None: ...


class AjouterArticle:
    def __init__(self, panier: Panier, produit: Produit, quantite: int = 1) -> None:
        self._panier = panier
        self._produit = produit
        self._quantite = quantite
        self.description = f"Ajout de {quantite} × {produit.nom}"

    def executer(self) -> None:
        self._panier.ajouter(self._produit, self._quantite)

    def annuler(self) -> None:
        self._panier.retirer(self._produit, self._quantite)


class RetirerArticle:
    def __init__(self, panier: Panier, produit: Produit) -> None:
        self._panier = panier
        self._produit = produit
        self._quantite_retiree = 0
        self.description = f"Retrait de {produit.nom}"

    def executer(self) -> None:
        self._quantite_retiree = self._panier.quantite_de(self._produit)
        self._panier.retirer(self._produit)

    def annuler(self) -> None:
        self._panier.ajouter(self._produit, self._quantite_retiree)


class ChangerQuantite:
    def __init__(self, panier: Panier, produit: Produit, nouvelle_quantite: int) -> None:
        self._panier = panier
        self._produit = produit
        self._nouvelle_quantite = nouvelle_quantite
        self._ancienne = 0
        self.description = f"Quantité de {produit.nom} passée à {nouvelle_quantite}"

    def executer(self) -> None:
        self._ancienne = self._panier.quantite_de(self._produit)
        self._panier.changer_quantite(self._produit, self._nouvelle_quantite)

    def annuler(self) -> None:
        self._panier.changer_quantite(self._produit, self._ancienne)


class Historique:
    """Deux piles : les actions annulables et les rétablissables."""

    def __init__(self) -> None:
        self._annulables: Pile[Action] = Pile()
        self._retablissables: Pile[Action] = Pile()

    def executer(self, action: Action) -> None:
        action.executer()
        self._annulables.empiler(action)
        self._retablissables.vider()

    def annuler(self) -> str | None:
        if self._annulables.est_vide():
            return None
        action = self._annulables.depiler()
        action.annuler()
        self._retablissables.empiler(action)
        return action.description

    def retablir(self) -> str | None:
        if self._retablissables.est_vide():
            return None
        action = self._retablissables.depiler()
        action.executer()
        self._annulables.empiler(action)
        return action.description

    def peut_annuler(self) -> bool:
        return not self._annulables.est_vide()

    def peut_retablir(self) -> bool:
        return not self._retablissables.est_vide()
