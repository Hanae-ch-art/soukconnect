"""Le produit vendu par une coopérative.

Invariants protégés par l'encapsulation :
- le stock ne devient jamais négatif ;
- le prix est toujours un Decimal strictement positif.
"""

import re
from decimal import Decimal

from soukconnect.cooperative import Cooperative
from soukconnect.exceptions import QuantiteInvalide, StockInsuffisant
from soukconnect.outils import arrondir

MOTIF_SKU = re.compile(r"^[A-Z]{3}-[0-9]{2,4}$")


def verifier_quantite(quantite: int) -> None:
    """Lève QuantiteInvalide si la quantité n'est pas un entier > 0."""
    if isinstance(quantite, bool) or not isinstance(quantite, int) or quantite <= 0:
        raise QuantiteInvalide(
            f"Quantité invalide : {quantite!r} (entier strictement positif attendu)"
        )


class Produit:
    """Un produit du catalogue, identifié par son SKU."""

    def __init__(
        self,
        sku: str,
        nom: str,
        prix: Decimal,
        stock: int = 0,
        cooperative: Cooperative | None = None,
    ) -> None:
        if not MOTIF_SKU.match(sku):
            raise ValueError(f"SKU invalide : {sku!r} (attendu : ABC-123)")
        if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
            raise ValueError(f"Stock initial invalide : {stock!r}")
        self._sku = sku
        self.nom = nom
        self.prix = prix
        self._stock = stock
        self._cooperative = cooperative

    @property
    def sku(self) -> str:
        return self._sku

    @property
    def nom(self) -> str:
        return self._nom

    @nom.setter
    def nom(self, nom: str) -> None:
        if not nom.strip():
            raise ValueError("Le nom du produit est obligatoire")
        self._nom = nom.strip()

    @property
    def prix(self) -> Decimal:
        return self._prix

    @prix.setter
    def prix(self, prix: Decimal) -> None:
        if not isinstance(prix, Decimal):
            raise TypeError("Le prix doit être un Decimal, jamais un float")
        if prix <= 0:
            raise ValueError("Le prix doit être strictement positif")
        self._prix = arrondir(prix)

    @property
    def stock(self) -> int:
        return self._stock

    @property
    def cooperative(self) -> Cooperative | None:
        return self._cooperative

    def est_disponible(self, quantite: int = 1) -> bool:
        return self._stock >= quantite

    def verifier_disponibilite(self, quantite: int) -> None:
        """Lève StockInsuffisant si le stock ne couvre pas la demande."""
        verifier_quantite(quantite)
        if not self.est_disponible(quantite):
            raise StockInsuffisant(self._sku, quantite, self._stock)

    def reserver(self, quantite: int) -> None:
        """Retire la quantité du stock, si elle est disponible."""
        self.verifier_disponibilite(quantite)
        self._stock -= quantite

    def liberer(self, quantite: int) -> None:
        """Remet en stock une quantité précédemment réservée."""
        verifier_quantite(quantite)
        self._stock += quantite

    def reapprovisionner(self, quantite: int) -> None:
        """Ajoute de nouvelles unités au stock."""
        verifier_quantite(quantite)
        self._stock += quantite

    def __eq__(self, autre: object) -> bool:
        if not isinstance(autre, Produit):
            return NotImplemented
        return self._sku == autre._sku

    def __hash__(self) -> int:
        return hash(self._sku)

    def __repr__(self) -> str:
        return (
            f"Produit(sku={self._sku!r}, nom={self._nom!r}, "
            f"prix=Decimal({str(self._prix)!r}), stock={self._stock})"
        )
