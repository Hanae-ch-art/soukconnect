"""Tests du panier, factorisés avec les fixtures de conftest.py."""

from decimal import Decimal

import pytest

from soukconnect.client import Client
from soukconnect.exceptions import QuantiteInvalide, StockInsuffisant
from soukconnect.panier import Panier
from soukconnect.produit import ProduitEnStock


def test_panier_neuf_vide(youssef: Client) -> None:
    panier = Panier(youssef)
    assert panier.est_vide()
    assert panier.nombre_articles() == 0
    assert panier.sous_total() == Decimal("0")


def test_ajouter(youssef: Client, huile: ProduitEnStock) -> None:
    panier = Panier(youssef)
    panier.ajouter(huile, 2)
    assert panier.nombre_articles() == 2
    assert panier.sous_total() == Decimal("299.80")


def test_ajouter_cumule(youssef: Client, huile: ProduitEnStock) -> None:
    panier = Panier(youssef)
    panier.ajouter(huile, 1)
    panier.ajouter(huile, 2)
    assert len(panier.lignes) == 1
    assert panier.quantite_de(huile) == 3


def test_ajouter_depasse_le_stock(youssef: Client) -> None:
    panier = Panier(youssef)
    produit = ProduitEnStock("ARG-250", "Huile d'argan 250 ml", Decimal("149.90"), 3)
    panier.ajouter(produit, 2)
    with pytest.raises(StockInsuffisant):
        panier.ajouter(produit, 2)
    assert panier.quantite_de(produit) == 2


def test_ajouter_quantite_zero(youssef: Client, huile: ProduitEnStock) -> None:
    panier = Panier(youssef)
    with pytest.raises(QuantiteInvalide):
        panier.ajouter(huile, 0)


def test_panier_ne_reserve_pas(youssef: Client, huile: ProduitEnStock) -> None:
    panier = Panier(youssef)
    panier.ajouter(huile, 4)
    assert huile.stock == 20


def test_retirer_partie_puis_tout(youssef: Client, huile: ProduitEnStock) -> None:
    panier = Panier(youssef)
    panier.ajouter(huile, 3)
    panier.retirer(huile, 1)
    assert panier.quantite_de(huile) == 2
    panier.retirer(huile)
    assert panier.est_vide()


def test_retirer_absent(youssef: Client, huile: ProduitEnStock) -> None:
    panier = Panier(youssef)
    with pytest.raises(KeyError):
        panier.retirer(huile)


def test_changer_quantite(youssef: Client, tajine: ProduitEnStock) -> None:
    panier = Panier(youssef)
    panier.ajouter(tajine, 1)
    panier.changer_quantite(tajine, 4)
    assert panier.quantite_de(tajine) == 4
    with pytest.raises(StockInsuffisant):
        panier.changer_quantite(tajine, 6)


def test_sous_total_multi_lignes(panier_rempli: Panier) -> None:
    assert panier_rempli.sous_total() == Decimal("519.80")
