"""L'arbre binaire de recherche, ordonné par prix.

Gauche = moins cher, droite = plus cher : une fourchette de prix
s'obtient en élaguant des branches entières, en O(h + k).
Attention : des prix déjà triés donnent un arbre dégénéré (hauteur n),
d'où des méthodes itératives, sans récursion.
"""

from collections import deque
from decimal import Decimal

from soukconnect.produit import Produit


class _Noeud:
    __slots__ = ("droite", "gauche", "prix", "produits")

    def __init__(self, produit: Produit) -> None:
        self.prix = produit.prix
        self.produits = [produit]
        self.gauche: _Noeud | None = None
        self.droite: _Noeud | None = None


class ArbrePrix:
    """Insertion et recherche en O(h), h = hauteur de l'arbre."""

    def __init__(self) -> None:
        self._racine: _Noeud | None = None
        self._taille = 0

    def inserer(self, produit: Produit) -> None:
        self._taille += 1
        if self._racine is None:
            self._racine = _Noeud(produit)
            return
        noeud = self._racine
        while True:
            if produit.prix == noeud.prix:
                noeud.produits.append(produit)
                return
            if produit.prix < noeud.prix:
                if noeud.gauche is None:
                    noeud.gauche = _Noeud(produit)
                    return
                noeud = noeud.gauche
            else:
                if noeud.droite is None:
                    noeud.droite = _Noeud(produit)
                    return
                noeud = noeud.droite

    def rechercher_intervalle(self, prix_min: Decimal, prix_max: Decimal) -> list[Produit]:
        """Produits dans [prix_min, prix_max], triés croissants, O(h + k)."""
        resultat: list[Produit] = []
        pile: list[_Noeud] = []
        noeud = self._racine
        while pile or noeud is not None:
            while noeud is not None and noeud.prix >= prix_min:
                pile.append(noeud)
                noeud = noeud.gauche
            if noeud is not None:
                noeud = noeud.droite
                continue
            if not pile:
                break
            noeud = pile.pop()
            if noeud.prix > prix_max:
                break
            resultat.extend(noeud.produits)
            noeud = noeud.droite
        return resultat

    def minimum(self) -> Decimal | None:
        if self._racine is None:
            return None
        noeud = self._racine
        while noeud.gauche is not None:
            noeud = noeud.gauche
        return noeud.prix

    def maximum(self) -> Decimal | None:
        if self._racine is None:
            return None
        noeud = self._racine
        while noeud.droite is not None:
            noeud = noeud.droite
        return noeud.prix

    def hauteur(self) -> int:
        """Nombre de niveaux, 0 si vide, sans récursion."""
        if self._racine is None:
            return 0
        hauteur = 0
        file: deque[_Noeud] = deque([self._racine])
        while file:
            hauteur += 1
            for _ in range(len(file)):
                noeud = file.popleft()
                if noeud.gauche is not None:
                    file.append(noeud.gauche)
                if noeud.droite is not None:
                    file.append(noeud.droite)
        return hauteur

    def __len__(self) -> int:
        return self._taille


def filtrer_lineaire(
    produits: list[Produit], prix_min: Decimal, prix_max: Decimal
) -> list[Produit]:
    """Version naïve : tout parcourir, garder, trier par prix."""
    gardes = [p for p in produits if prix_min <= p.prix <= prix_max]
    return sorted(gardes, key=lambda p: p.prix)
