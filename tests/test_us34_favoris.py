"""US-34 : liste de favoris (tests d'acceptation)."""

from decimal import Decimal

import pytest

from soukconnect.favoris import TAILLE_MAXIMALE, ListeFavoris, ListeFavorisPleine
from soukconnect.produit import ProduitEnStock


def test_ordre_et_retrait(huile: ProduitEnStock, tajine: ProduitEnStock) -> None:
    favoris = ListeFavoris()
    assert favoris.ajouter(huile)
    assert favoris.ajouter(tajine)
    assert favoris.produits() == [huile, tajine]
    favoris.retirer(huile)
    assert huile not in favoris
    assert tajine in favoris


def test_doublon_une_seule_fois(huile: ProduitEnStock) -> None:
    favoris = ListeFavoris()
    favoris.ajouter(huile)
    assert not favoris.ajouter(huile)
    assert len(favoris) == 1


def test_taille_maximale() -> None:
    favoris = ListeFavoris()
    for i in range(TAILLE_MAXIMALE):
        favoris.ajouter(ProduitEnStock(f"PRD-{i:03d}", f"Produit {i}", Decimal("10"), 1))
    with pytest.raises(ListeFavorisPleine):
        favoris.ajouter(ProduitEnStock("PRD-999", "Produit en trop", Decimal("10"), 1))
