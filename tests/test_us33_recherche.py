"""US-33 : recherche par mots-clés (tests d'acceptation)."""

from decimal import Decimal

import pytest

from soukconnect.produit import ProduitEnStock
from soukconnect.recherche import IndexTexte


@pytest.fixture
def index() -> IndexTexte:
    index = IndexTexte()
    for sku, nom in [
        ("ARG-250", "Huile d'argan cosmétique"),
        ("ARG-260", "Huile d'argan alimentaire"),
        ("POT-12", "Tajine de Safi émaillé"),
        ("THE-01", "Théière en cuivre"),
    ]:
        index.indexer(ProduitEnStock(sku, nom, Decimal("100"), 10))
    return index


def skus(index: IndexTexte, requete: str) -> list[str]:
    return [p.sku for p in index.rechercher(requete)]


def test_un_mot(index: IndexTexte) -> None:
    assert skus(index, "argan") == ["ARG-260", "ARG-250"]


def test_plusieurs_mots_intersection(index: IndexTexte) -> None:
    assert skus(index, "argan alimentaire") == ["ARG-260"]


def test_sans_accents_ni_majuscules(index: IndexTexte) -> None:
    assert skus(index, "THEIERE") == ["THE-01"]
    assert skus(index, "emaille") == ["POT-12"]


def test_aucun_resultat(index: IndexTexte) -> None:
    assert skus(index, "babouches") == []
    assert skus(index, "de la") == []
