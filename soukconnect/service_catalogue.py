"""Service catalogue : combine texte, catégorie et fourchette de prix."""

from decimal import Decimal

from soukconnect.arbre_prix import ArbrePrix
from soukconnect.catalogue import Catalogue
from soukconnect.categories import Categorie
from soukconnect.produit import Produit
from soukconnect.recherche import IndexTexte


class ServiceCatalogue:
    def __init__(self, catalogue: Catalogue, categories: Categorie) -> None:
        self.catalogue = catalogue
        self.categories = categories
        self._arbre = ArbrePrix()
        self._index = IndexTexte()
        for produit in catalogue:
            self._arbre.inserer(produit)
            self._index.indexer(produit)
        self._categorie_par_sku: dict[str, str] = {}
        self._indexer_categories(categories)

    def _indexer_categories(self, categorie: Categorie) -> None:
        for produit in categorie.produits:
            self._categorie_par_sku[produit.sku] = categorie.nom
        for enfant in categorie.enfants:
            self._indexer_categories(enfant)

    def categorie_de(self, produit: Produit) -> str | None:
        return self._categorie_par_sku.get(produit.sku)

    def rechercher(
        self,
        texte: str | None = None,
        categorie: str | None = None,
        prix_min: Decimal | None = None,
        prix_max: Decimal | None = None,
    ) -> list[Produit]:
        if prix_min is not None or prix_max is not None:
            resultats = self._arbre.rechercher_intervalle(
                prix_min or Decimal("0"), prix_max or Decimal("999999")
            )
        else:
            resultats = list(self.catalogue)
        if categorie:
            noeud = self.categories.trouver(categorie)
            skus = {p.sku for p in noeud.tous_les_produits()} if noeud else set()
            resultats = [p for p in resultats if p.sku in skus]
        if texte:
            skus = {p.sku for p in self._index.rechercher(texte)}
            resultats = [p for p in resultats if p.sku in skus]
        return sorted(resultats, key=lambda p: (p.prix, p.sku))
