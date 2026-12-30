"""US-33 : recherche par mots-clés, index inversé mot -> SKU."""

from soukconnect.outils import mots_normalises
from soukconnect.produit import Produit

MOTS_VIDES = {"de", "la", "le", "les", "du", "des", "au", "aux", "en", "et", "a"}


class IndexTexte:
    """Index inversé sur le nom des produits."""

    def __init__(self) -> None:
        self._produits: dict[str, Produit] = {}
        self._index: dict[str, set[str]] = {}

    def indexer(self, produit: Produit) -> None:
        self._produits[produit.sku] = produit
        for mot in mots_normalises(produit.nom):
            self._index.setdefault(mot, set()).add(produit.sku)

    def rechercher(self, requete: str) -> list[Produit]:
        mots = [m for m in mots_normalises(requete) if m not in MOTS_VIDES]
        if not mots:
            return []
        skus: set[str] | None = None
        for mot in mots:
            trouves = self._index.get(mot, set())
            skus = set(trouves) if skus is None else skus & trouves
        resultats = [self._produits[sku] for sku in (skus or set())]
        return sorted(resultats, key=lambda p: p.nom)
