"""L'arbre des catégories : un Composite.

Catalogue › Terroir › Argan › Huiles : chaque catégorie a des
sous-catégories et des produits, et les opérations se propagent
récursivement aux enfants.
"""

from collections import deque
from decimal import Decimal

from soukconnect.produit import Produit

SEPARATEUR = " › "


class Categorie:
    """Un nœud de l'arbre des catégories."""

    def __init__(self, nom: str) -> None:
        if not nom.strip():
            raise ValueError("Le nom de la catégorie est obligatoire")
        self.nom = nom.strip()
        self._parent: Categorie | None = None
        self._enfants: list[Categorie] = []
        self._produits: list[Produit] = []

    def ajouter_sous_categorie(self, nom: str) -> "Categorie":
        if any(enfant.nom == nom.strip() for enfant in self._enfants):
            raise ValueError(f"« {nom.strip()} » existe déjà sous « {self.nom} »")
        enfant = Categorie(nom)
        enfant._parent = self
        self._enfants.append(enfant)
        return enfant

    def ajouter_produit(self, produit: Produit) -> None:
        self._produits.append(produit)

    @property
    def parent(self) -> "Categorie | None":
        return self._parent

    @property
    def enfants(self) -> tuple["Categorie", ...]:
        return tuple(self._enfants)

    @property
    def produits(self) -> tuple[Produit, ...]:
        return tuple(self._produits)

    def nombre_produits(self) -> int:
        """Produits de la catégorie et de ses sous-catégories, O(n)."""
        return len(self._produits) + sum(enfant.nombre_produits() for enfant in self._enfants)

    def profondeur(self) -> int:
        """Distance à la racine (racine = 0)."""
        if self._parent is None:
            return 0
        return 1 + self._parent.profondeur()

    def chemin(self) -> str:
        """Fil d'Ariane, ex. « Catalogue › Terroir › Argan › Huiles »."""
        if self._parent is None:
            return self.nom
        return self._parent.chemin() + SEPARATEUR + self.nom

    def valeur_stock(self) -> Decimal:
        """Valeur du stock de la catégorie et de ses sous-catégories."""
        propre = sum((p.valeur_stock() for p in self._produits), Decimal("0"))
        return propre + sum((enfant.valeur_stock() for enfant in self._enfants), Decimal("0"))

    def tous_les_produits(self) -> list[Produit]:
        """Parcours en profondeur préfixe : le nœud, puis ses enfants."""
        produits = list(self._produits)
        for enfant in self._enfants:
            produits.extend(enfant.tous_les_produits())
        return produits

    def trouver(self, nom: str) -> "Categorie | None":
        """Recherche en profondeur par nom, None si absente."""
        if self.nom == nom:
            return self
        for enfant in self._enfants:
            trouvee = enfant.trouver(nom)
            if trouvee is not None:
                return trouvee
        return None

    def hauteur(self) -> int:
        """0 pour une feuille, sinon 1 + plus grande hauteur des enfants."""
        if not self._enfants:
            return 0
        return 1 + max(enfant.hauteur() for enfant in self._enfants)

    def parcours_largeur(self) -> list[str]:
        """Noms des catégories, niveau par niveau, avec une file."""
        noms: list[str] = []
        file: deque[Categorie] = deque([self])
        while file:
            categorie = file.popleft()
            noms.append(categorie.nom)
            file.extend(categorie._enfants)
        return noms

    def afficher(self, niveau: int = 0) -> str:
        """Arbre indenté de deux espaces par niveau."""
        lignes = [f"{'  ' * niveau}{self.nom} ({self.nombre_produits()})"]
        for enfant in self._enfants:
            lignes.append(enfant.afficher(niveau + 1))
        return "\n".join(lignes)
